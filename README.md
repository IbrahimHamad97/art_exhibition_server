# Art exhibition server

FastAPI backend for **Brho's store**. Serves the gallery catalog from seed/fake data until real artwork uploads exist.

## Stack

- Python + FastAPI
- MongoDB (optional for now) via Motor
- Pydantic models aligned with the Next.js `Artwork` type

## Quick start (no Mongo needed)

```bash
cd art_exhibition_server
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open:

- Health: [http://localhost:8000/health](http://localhost:8000/health)
- Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Artworks: [http://localhost:8000/artworks](http://localhost:8000/artworks)

With an empty `MONGODB_URI`, the API loads the built-in fake catalog from [`app/data/seed_artworks.py`](app/data/seed_artworks.py) into memory (same 25 pieces as the client mocks).

## Optional MongoDB

1. Copy `.env.example` → `.env`
2. Set `MONGODB_URI` to a local or Atlas connection string
3. Restart the API — if the `artworks` collection is empty, seed data is inserted automatically

## Main endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/health` | Liveness + storage mode (`memory` / `mongo`) |
| `GET` | `/artworks` | Filtered / paginated list |
| `GET` | `/artworks/{urlName}` | Single artwork detail |
| `GET` | `/commissions/status` | Open/closed slots for the commissions board |
| `POST` | `/commissions/requests` | Submit a commission request from the site form |

List query params: `q`, `products`, `categories`, `franchises`, `page`, `perPage`.

Commission board defaults (editable in `commission_service.py` until an admin UI exists): open, 5 slots, 2 taken.

## Deploy notes

Suggested free/cheap path: **Render** (API) + **MongoDB Atlas** (DB) + **Netlify** (Next.js client).

On Render, set at least:

- `MONGODB_URI` — Atlas connection string
- `MONGODB_DB` — `art_exhibition`
- `CORS_ORIGINS` — `http://localhost:3000,https://cinamonsgallery.netlify.app`

Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Python version is pinned to **3.12** via `runtime.txt` (avoid Render’s default 3.14 for now).

### Atlas Network Access (required for Render)

If deploy fails with `SSL: TLSV1_ALERT_INTERNAL_ERROR` / `ServerSelectionTimeoutError`, Atlas is almost always blocking Render’s IP.

1. Open MongoDB Atlas → **Network Access**
2. **Add IP Address**
3. For a simple free setup, choose **Allow Access from Anywhere** (`0.0.0.0/0`)
4. Wait ~1 minute, then redeploy / restart the Render service

Your home IP working locally does **not** automatically allow Render.

On Netlify, set `NEXT_PUBLIC_API_URL` to your Render service URL (no trailing slash).
