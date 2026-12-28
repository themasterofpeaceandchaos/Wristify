<?php
/**
 * Wristify storefront API — single-file PHP + SQLite backend.
 *
 *   GET  api.php?r=catalog                          → { products, settings }      (public)
 *   POST api.php?r=order                            → place a demo order          (public)
 *   POST api.php?r=admin/login    { password }      → { token }
 *   GET  api.php?r=admin/data     (X-Token)         → { products, settings, orders }
 *   POST api.php?r=admin/product  (X-Token)         → create / update a product
 *   POST api.php?r=admin/product/delete (X-Token)   → { ok }
 *   POST api.php?r=admin/settings (X-Token)         → save settings object
 *   POST api.php?r=admin/order    (X-Token)         → update order status
 *   POST api.php?r=admin/password (X-Token)         → change admin password
 *   POST api.php?r=admin/upload   (X-Token, multipart file) → { url }
 *
 * Auth: X-Token: <token> header (or ?token=). Tokens live 12 h.
 */
error_reporting(E_ALL);
ini_set('display_errors', '0');

header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Headers: Content-Type, X-Token, Authorization');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Content-Type: application/json; charset=utf-8');
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') { http_response_code(204); exit; }

define('DATA_DIR', '/var/www/wristify-data');
define('DB_FILE', DATA_DIR . '/wristify.db');
define('MEDIA_DIR', '/var/www/html/wristify/media');
define('MEDIA_PATH', 'media/');           // relative to /wristify/
define('SEED_FILE', __DIR__ . '/seed.json');
define('TOKEN_TTL', 43200);

function out($data, $code = 200) {
    http_response_code($code);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}
function fail($msg, $code = 400) { out(['ok' => false, 'error' => $msg], $code); }
function body() {
    $raw = file_get_contents('php://input');
    $j = json_decode($raw, true);
    return is_array($j) ? $j : [];
}

function db() {
    static $pdo = null;
    if ($pdo) return $pdo;
    if (!is_dir(DATA_DIR)) @mkdir(DATA_DIR, 0775, true);
    $pdo = new PDO('sqlite:' . DB_FILE, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    $pdo->sqliteCreateFunction('noop', function ($x) { return $x; });
    $pdo->exec('PRAGMA journal_mode=WAL');
    $pdo->exec("CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY, handle TEXT DEFAULT '', title TEXT NOT NULL, detail TEXT DEFAULT '',
        price INTEGER NOT NULL DEFAULT 0, compare INTEGER DEFAULT 0, cat TEXT DEFAULT 'solo',
        meta TEXT DEFAULT '', image TEXT DEFAULT '', badge TEXT DEFAULT '', offer TEXT DEFAULT '',
        position INTEGER DEFAULT 0, active INTEGER DEFAULT 1, updated_at TEXT DEFAULT ''
    )");
    $pdo->exec("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)");
    $pdo->exec("CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY, code TEXT, status TEXT DEFAULT 'new', customer TEXT, items TEXT,
        subtotal INTEGER DEFAULT 0, discount INTEGER DEFAULT 0, shipping INTEGER DEFAULT 0,
        total INTEGER DEFAULT 0, created_at TEXT DEFAULT ''
    )");
    $pdo->exec("CREATE TABLE IF NOT EXISTS tokens (token TEXT PRIMARY KEY, expires INTEGER)");
    return $pdo;
}

function get_settings(PDO $pdo) {
    $res = [];
    foreach ($pdo->query('SELECT key, value FROM settings') as $row) $res[$row['key']] = $row['value'];
    return $res;
}
function put_setting(PDO $pdo, $k, $v) {
    $st = $pdo->prepare('INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value');
    $st->execute([$k, (string)$v]);
}

function seed_if_empty(PDO $pdo) {
    $n = (int)$pdo->query('SELECT COUNT(*) FROM products')->fetchColumn();
    $s = get_settings($pdo);
    if ($n === 0 && is_file(SEED_FILE)) {
        $seed = json_decode(file_get_contents(SEED_FILE), true);
        $st = $pdo->prepare('INSERT INTO products (id, handle, title, detail, price, compare, cat, meta, image, badge, offer, position, active, updated_at)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)');
        $now = gmdate('c');
        foreach (($seed['products'] ?? []) as $p) {
            $st->execute([
                (int)$p['id'], $p['handle'] ?? '', $p['title'], $p['detail'] ?? '',
                (int)$p['price'], (int)$p['compare'], $p['cat'] ?? 'solo', $p['meta'] ?? '',
                $p['image'] ?? '', $p['badge'] ?? '', $p['offer'] ?? '',
                (int)($p['position'] ?? $p['id']), $now,
            ]);
        }
        foreach (($seed['settings'] ?? []) as $k => $v) {
            if (!array_key_exists($k, $s)) put_setting($pdo, $k, is_bool($v) ? ($v ? '1' : '0') : $v);
        }
        if (empty($s['admin_password_hash'])) {
            $plain = $seed['admin_password'] ?? 'wristify2026';
            put_setting($pdo, 'admin_password_hash', password_hash($plain, PASSWORD_DEFAULT));
        }
    }
}

function pub_settings(PDO $pdo) {
    $s = get_settings($pdo);
    unset($s['admin_password_hash']);
    return $s;
}

function products_public(PDO $pdo) {
    $res = [];
    foreach ($pdo->query('SELECT id, handle, title, detail, price, compare, cat, meta, image, badge, offer, position, active FROM products WHERE active = 1 ORDER BY position, id') as $r) {
        $r['id'] = (int)$r['id']; $r['price'] = (int)$r['price']; $r['compare'] = (int)$r['compare'];
        $r['position'] = (int)$r['position']; $r['active'] = (int)$r['active'];
        $res[] = $r;
    }
    return $res;
}
function products_all(PDO $pdo) {
    $res = [];
    foreach ($pdo->query('SELECT * FROM products ORDER BY position, id') as $r) {
        $r['id'] = (int)$r['id']; $r['price'] = (int)$r['price']; $r['compare'] = (int)$r['compare'];
        $r['position'] = (int)$r['position']; $r['active'] = (int)$r['active'];
        $res[] = $r;
    }
    return $res;
}

function hdr($name) {
    $key = 'HTTP_' . strtoupper(str_replace('-', '_', $name));
    if (!empty($_SERVER[$key])) return $_SERVER[$key];
    if (function_exists('getallheaders')) {
        foreach (getallheaders() as $k => $v) if (strcasecmp($k, $name) === 0) return $v;
    }
    return '';
}

function require_auth(PDO $pdo) {
    $tok = hdr('X-Token');
    if ($tok === '' && !empty($_GET['token'])) $tok = $_GET['token'];
    if ($tok === '') fail('not signed in', 401);
    $st = $pdo->prepare('SELECT expires FROM tokens WHERE token = ?');
    $st->execute([$tok]);
    $exp = $st->fetchColumn();
    if (!$exp || (int)$exp < time()) fail('session expired', 401);
}

function slugify($s) {
    $s = strtolower(trim($s));
    $s = preg_replace('/[^a-z0-9]+/', '-', $s);
    return trim($s, '-');
}

$pdo = db();
seed_if_empty($pdo);
$r = $_GET['r'] ?? 'catalog';

try {
switch ($r) {

case 'catalog':
    out(['ok' => true, 'products' => products_public($pdo), 'settings' => pub_settings($pdo)]);

case 'order': {
    $in = body();
    $items = $in['items'] ?? [];
    if (!is_array($items) || !count($items)) fail('cart is empty');
    $ids = [];
    foreach ($items as $it) $ids[] = (int)$it['id'];
    $in_q = implode(',', array_fill(0, count($ids), '?'));
    $st = $pdo->prepare("SELECT id, title, price, cat FROM products WHERE id IN ($in_q)");
    $st->execute($ids);
    $byId = [];
    foreach ($st as $row) $byId[(int)$row['id']] = $row;

    $s = get_settings($pdo);
    $sub = 0; $couples = 0; $lines = [];
    foreach ($items as $it) {
        $id = (int)$it['id']; $qty = max(1, (int)($it['qty'] ?? 1));
        if (!isset($byId[$id])) continue;
        $p = $byId[$id];
        $sub += (int)$p['price'] * $qty;
        if ($p['cat'] === 'couples') $couples += (int)$p['price'] * $qty;
        $lines[] = ['id' => $id, 'title' => $p['title'], 'qty' => $qty, 'price' => (int)$p['price']];
    }
    if (!$sub) fail('no valid items');
    $rate = (float)($s['promo_rate'] ?? 0.2);
    $disc = (int)round($couples * $rate);
    $free = (int)($s['free_shipping'] ?? 5000) * 100;
    $fee = (int)($s['shipping_fee'] ?? 250) * 100;
    $ship = ($sub >= $free) ? 0 : $fee;
    $total = max(0, $sub - $disc + $ship);
    $prefix = $s['cart_order_prefix'] ?? 'WR-2026-';
    $code = $prefix . sprintf('%04d', random_int(1, 9998));
    $cust = $in['customer'] ?? [];
    $st = $pdo->prepare('INSERT INTO orders (code, status, customer, items, subtotal, discount, shipping, total, created_at) VALUES (?, "new", ?, ?, ?, ?, ?, ?, ?)');
    $st->execute([$code, json_encode($cust, JSON_UNESCAPED_UNICODE), json_encode($lines, JSON_UNESCAPED_UNICODE), $sub, $disc, $ship, $total, gmdate('c')]);
    out(['ok' => true, 'code' => $code, 'totals' => ['subtotal' => $sub, 'discount' => $disc, 'shipping' => $ship, 'total' => $total]]);
}

case 'admin/login': {
    $in = body();
    $s = get_settings($pdo);
    if (empty($s['admin_password_hash']) || !password_verify((string)($in['password'] ?? ''), $s['admin_password_hash'])) {
        usleep(300000);
        fail('wrong password', 401);
    }
    $tok = bin2hex(random_bytes(16));
    $st = $pdo->prepare('INSERT INTO tokens (token, expires) VALUES (?, ?)');
    $st->execute([$tok, time() + TOKEN_TTL]);
    $pdo->exec('DELETE FROM tokens WHERE expires < ' . time());
    out(['ok' => true, 'token' => $tok, 'expires' => time() + TOKEN_TTL]);
}

case 'admin/data': {
    require_auth($pdo);
    $orders = [];
    foreach ($pdo->query('SELECT * FROM orders ORDER BY id DESC LIMIT 100') as $o) {
        $o['customer'] = json_decode($o['customer'] ?: '{}', true);
        $o['items'] = json_decode($o['items'] ?: '[]', true);
        $orders[] = $o;
    }
    out(['ok' => true, 'products' => products_all($pdo), 'settings' => pub_settings($pdo), 'orders' => $orders]);
}

case 'admin/product': {
    require_auth($pdo);
    $in = body();
    $id = (int)($in['id'] ?? 0);
    $title = trim((string)($in['title'] ?? ''));
    if ($title === '') fail('title is required');
    $handle = trim((string)($in['handle'] ?? ''));
    if ($handle === '') $handle = slugify($title);
    $fields = [
        'handle' => $handle, 'title' => $title, 'detail' => trim((string)($in['detail'] ?? '')),
        'price' => (int)($in['price'] ?? 0), 'compare' => (int)($in['compare'] ?? 0),
        'cat' => in_array($in['cat'] ?? 'solo', ['solo', 'couples', 'friends'], true) ? $in['cat'] : 'solo',
        'meta' => trim((string)($in['meta'] ?? '')), 'image' => trim((string)($in['image'] ?? '')),
        'badge' => trim((string)($in['badge'] ?? '')), 'offer' => trim((string)($in['offer'] ?? '')),
        'position' => (int)($in['position'] ?? 0), 'active' => !empty($in['active']) ? 1 : 0,
        'updated_at' => gmdate('c'),
    ];
    if ($id > 0) {
        $set = implode(', ', array_map(function ($k) { return "$k = ?"; }, array_keys($fields)));
        $st = $pdo->prepare("UPDATE products SET $set WHERE id = ?");
        $st->execute(array_merge(array_values($fields), [$id]));
    } else {
        $cols = implode(', ', array_keys($fields));
        $qs = implode(', ', array_fill(0, count($fields), '?'));
        $st = $pdo->prepare("INSERT INTO products ($cols) VALUES ($qs)");
        $st->execute(array_values($fields));
        $id = (int)$pdo->lastInsertId();
    }
    out(['ok' => true, 'id' => $id]);
}

case 'admin/product/delete': {
    require_auth($pdo);
    $in = body();
    $id = (int)($in['id'] ?? 0);
    if ($id <= 0) fail('bad id');
    $pdo->prepare('DELETE FROM products WHERE id = ?')->execute([$id]);
    out(['ok' => true]);
}

case 'admin/settings': {
    require_auth($pdo);
    $in = body();
    $settings = $in['settings'] ?? null;
    if (!is_array($settings)) fail('settings missing');
    foreach ($settings as $k => $v) {
        if (!preg_match('/^[a-z0-9_]{1,40}$/', $k)) continue;
        if ($k === 'admin_password_hash') continue;
        if (is_bool($v)) $v = $v ? '1' : '0';
        put_setting($pdo, $k, is_scalar($v) ? (string)$v : json_encode($v));
    }
    out(['ok' => true, 'settings' => pub_settings($pdo)]);
}

case 'admin/order': {
    require_auth($pdo);
    $in = body();
    $id = (int)($in['id'] ?? 0);
    $status = (string)($in['status'] ?? '');
    if ($id <= 0 || !in_array($status, ['new', 'done', 'cancel'], true)) fail('bad order update');
    $pdo->prepare('UPDATE orders SET status = ? WHERE id = ?')->execute([$status, $id]);
    out(['ok' => true]);
}

case 'admin/password': {
    require_auth($pdo);
    $in = body();
    $cur = (string)($in['current'] ?? '');
    $new = (string)($in['password'] ?? '');
    $s = get_settings($pdo);
    if (strlen($new) < 6) fail('new password must be at least 6 characters');
    if (!password_verify($cur, $s['admin_password_hash'] ?? '')) fail('current password is wrong', 403);
    put_setting($pdo, 'admin_password_hash', password_hash($new, PASSWORD_DEFAULT));
    $pdo->exec('DELETE FROM tokens');
    out(['ok' => true]);
}

case 'admin/upload': {
    require_auth($pdo);
    if (empty($_FILES['file']) || !is_uploaded_file($_FILES['file']['tmp_name'])) fail('no file');
    $f = $_FILES['file'];
    if ($f['size'] > 5 * 1024 * 1024) fail('file too large (5 MB max)');
    $info = @getimagesize($f['tmp_name']);
    if (!$info) fail('not an image');
    $ext = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp', 'image/gif' => 'gif'][$info['mime']] ?? 'jpg';
    if (!is_dir(MEDIA_DIR)) @mkdir(MEDIA_DIR, 0775, true);
    $name = 'p-' . date('Ymd-His') . '-' . bin2hex(random_bytes(3)) . '.' . $ext;
    if (!move_uploaded_file($f['tmp_name'], MEDIA_DIR . '/' . $name)) fail('could not store file', 500);
    @chmod(MEDIA_DIR . '/' . $name, 0644);
    out(['ok' => true, 'url' => MEDIA_PATH . $name]);
}

default:
    fail('unknown route', 404);
}
} catch (Throwable $e) {
    fail('server error: ' . $e->getMessage(), 500);
}
