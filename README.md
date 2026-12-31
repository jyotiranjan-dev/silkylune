# Silkylune

Make someone's moment unforgettable.

Silkylune is a mobile-first web application for creating personalized digital greetings and sharing them through short, opaque URLs (`https://silkylune.com/{code}`).

Built with **Python 3 standard library + SQLite + server-rendered HTML/CSS + lightweight vanilla JS** (zero external runtime dependencies).

## Quick start

```powershell
# Optional: copy .env.example to .env and customize settings
Copy-Item .env.example .env

# Run the server (creates SQLite DB and applies migrations automatically)
python run.py
```

Open `http://127.0.0.1:8000` in your browser.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Routes

| Route | Purpose |
| --- | --- |
| `/` | Homepage with hero, 3-step guide, curated themes, occasions, and example reveal |
| `/create` | 4-step greeting creator with live preview (also works without JS) |
| `/preview` | Temporary non-indexed preview (`?demo=1` for homepage example) |
| `/{code}` | Private-by-link recipient reveal experience (`noindex`, `no-referrer`) |
| `/gallery` | Approved template gallery with style filters |
| `/manage` | Permanent greeting deletion using `code` + one-time private deletion key |
| `/report` | Abuse report submission |
| `/admin` | Protected moderation dashboard (locked until admin env vars are configured) |
| `/about`, `/help`, `/privacy`, `/terms` | Information & policy pages |
| `/api/health`, `/api/templates`, `/api/greetings`, `/api/greetings/{code}`, `/api/reports` | JSON API |

## Animated themes (26 distinct styles)

Every theme has its own bespoke animated scene, SVG emblem, frame layout, verified WCAG AA+ contrast, and motion style:

- **Cosmic:** Midnight Galaxy, Aurora Borealis, Cinematic Night, Lunar Dream, Winter Snowfall, Sapphire Starlight, Bioluminescent Tide
- **Festive:** Paper Lanterns, Golden Celebration, Emerald Velvet, Champagne Sparkle, Crimson Gala, Starburst Fireworks
- **Warm:** Romantic Glow, Floral Dreams, Cherry Blossom *(light)*, Sunset Horizon, Lotus Pond, Amber Hearth, Terracotta Sun *(light)*
- **Minimal:** Minimal Elegance, Soft Pastel *(light)*, Ivory Calligraphy *(light)*, Matcha Mist *(light)*, Rose Quartz *(light)*, Slate Monograph

## Admin setup

`/admin` stays locked until `SILKYLUNE_ADMIN_USERNAME` and `SILKYLUNE_ADMIN_PASSWORD_HASH` (recommended) or `SILKYLUNE_ADMIN_PASSWORD` are set. Generate a PBKDF2 hash with:

```powershell
python -c "from silkylune.security import hash_password; print(hash_password('your-strong-password'))"
```

## Security & privacy highlights

- Opaque CSPRNG base62 short codes (minimum 8 characters) with unique SQLite constraint and collision retry.
- Separate high-entropy deletion tokens stored only as SHA-256 hashes and verified with `hmac.compare_digest`.
- Deleting a greeting scrubs `recipient_name`, `sender_name`, `message`, `personal_note`, `final_quote`, and `delete_token_hash`.
- All user content is validated server-side and escaped as plain text (zero `innerHTML` with user data).
- Recipient, preview, share, manage, report, and admin responses send `X-Robots-Tag: noindex, nofollow, noarchive` and `Referrer-Policy: no-referrer`.
- Sliding-window rate limiting on creation, lookups, deletions, reporting, and admin sign-in.
- Ambient audio (Web Audio API chime) is opt-in, off by default, and never autoplays.
- Respects `prefers-reduced-motion` and works gracefully when JavaScript or audio is unavailable.

## Hosting online (production)

Silkylune ships ready to deploy with **zero external dependencies**, gzip compression, HSTS/Secure cookie support, graceful `SIGTERM` shutdown, `/health` probes, and a persistent SQLite database.

### Required production environment variables

| Variable | Value |
| --- | --- |
| `SILKYLUNE_ENV` | `production` |
| `SILKYLUNE_BASE_URL` | Your public domain, e.g. `https://silkylune.com` (no trailing slash) |
| `SILKYLUNE_DB_PATH` | Path on persistent storage, e.g. `/data/silkylune.db` |
| `SILKYLUNE_SECRET_KEY` | Long random hex string (`python -c "import secrets; print(secrets.token_hex(32))"`) |
| `SILKYLUNE_ADMIN_USERNAME` | Admin login username |
| `SILKYLUNE_ADMIN_PASSWORD_HASH` | Output of `python -c "from silkylune.security import hash_password; print(hash_password('...'))"` |
| `SILKYLUNE_COOKIE_SECURE` | `true` (enables Secure cookies + HSTS header) |
| `SILKYLUNE_TRUST_PROXY_HEADERS` | `true` (reads real client IP behind reverse proxies) |

### Option 1 — Render (recommended one-click)
Push this folder to a Git repo, connect it to Render, and it will auto-detect [render.yaml](render.yaml) (Docker + 1 GB persistent disk at `/data` + `/health` probe). Set `SILKYLUNE_BASE_URL` and `SILKYLUNE_ADMIN_PASSWORD_HASH` in the Render dashboard.

### Option 2 — Docker (Railway / Fly.io / VPS)
```bash
docker build -t silkylune .
docker run -d --name silkylune \
  -p 8000:8000 \
  -v silkylune-data:/data \
  -e SILKYLUNE_BASE_URL=https://silkylune.com \
  -e SILKYLUNE_SECRET_KEY=<random-64-hex> \
  -e SILKYLUNE_ADMIN_USERNAME=admin \
  -e SILKYLUNE_ADMIN_PASSWORD_HASH=<pbkdf2-hash> \
  silkylune
```
Put HTTPS in front of port `8000` (e.g., Caddy, Nginx + Certbot, or Cloudflare).

### Important production note
Always mount a persistent volume for `SILKYLUNE_DB_PATH` — ephemeral filesystems lose saved greetings on restart.

## Notes on MVP scope

- **Launch occasion:** New Year is active; other occasions appear as "Coming soon" in the creator and homepage.
- **QR codes:** Left out of the initial MVP so no private greeting URLs are ever sent to external QR services.
