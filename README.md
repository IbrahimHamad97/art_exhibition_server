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

## Deploy notes (later)

Suggested free/cheap path: **Render** (API) + **MongoDB Atlas** (DB) + **Vercel** (Next.js client). Skip Amazon S3 until you add real image uploads.
