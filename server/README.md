# Wristify backend

Small PHP + SQLite API for the GitHub Pages storefront, hosted on the existing VPS Apache (port 80).

| What | Where |
|---|---|
| App files | `api.php`, `seed.json` → `/var/www/html/wristify/` on the VPS |
| SQLite database | `/var/www/wristify-data/wristify.db` (owned by `www-data`) |
| Uploaded product images | `/var/www/html/wristify/media/` |
| Public HTTPS URL | serveo ssh tunnel (systemd unit `wristify-tunnel`), URL in `/var/log/wristify-tunnel.log` |
| API base used by the site + admin | `assets/api.js` → `window.WF_API_BASE` |
| Admin dashboard | `admin/index.html` (served from GitHub Pages at `/Wristify/admin/`) |

## Routes

- `GET  api.php?r=catalog` — products (active only) + settings (public)
- `POST api.php?r=order` — place an order (stored in `orders`)
- `POST api.php?r=admin/login` `{password}` → token (12 h)
- `GET  api.php?r=admin/data` (X-Token) — all products, settings, orders
- `POST api.php?r=admin/product` (X-Token) — create / update
- `POST api.php?r=admin/product/delete` (X-Token)
- `POST api.php?r=admin/settings` (X-Token) — save settings object
- `POST api.php?r=admin/order` (X-Token) — status: `new` | `done` | `cancel`
- `POST api.php?r=admin/password` (X-Token) `{current,password}`
- `POST api.php?r=admin/upload` (X-Token, multipart `file`) → `media/...`

## Deploy / notes

- First run seeds products + settings from `seed.json` and the admin password from `seed.json.admin_password` (hashed into `settings.admin_password_hash`).
- If the serveo tunnel restarts its subdomain changes: read the new URL from `/var/log/wristify-tunnel.log` and update the single line in `assets/api.js` (site and admin both load it).
- `systemctl status wristify-tunnel` / `sudo journalctl -u wristify-tunnel` on the VPS.
