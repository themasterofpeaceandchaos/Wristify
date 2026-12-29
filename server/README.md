# Wristify backend

Small PHP + SQLite API for the GitHub Pages storefront, hosted on the existing VPS Apache (port 80).

| What | Where |
|---|---|
| App files | `api.php`, `seed.json` → `/var/www/html/wristify/` on the VPS |
| SQLite database | `/var/www/wristify-data/wristify.db` (owned by `www-data`) |
| Uploaded product images | `/var/www/html/wristify/media/` |
| Public HTTPS URL | `https://87-106-179-44.sslip.io:8443/wristify/` — Apache SSL vhost on port 8443, Let's Encrypt cert via acme.sh (cron auto-renew) |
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
- The API is served over HTTPS directly by Apache on port 8443 (`/etc/apache2/sites-available/wristify-ssl.conf`, certs in `/etc/ssl/wristify/`). The hostname `87-106-179-44.sslip.io` is just the server IP in a hostname, so the URL is fixed forever.
- Cert renewal: acme.sh cron (`~/.acme.sh/acme.sh --cron`), webroot `/var/www/html`. `--install-cert` reloadcmd copies the new cert + reloads Apache.
- (Old serveo ssh tunnel systemd unit `wristify-tunnel` is disabled and no longer used.)
