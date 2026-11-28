"""Quick Atlas connectivity check — prints status only, never the password."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import get_settings
from app.db import close_mongo_connection, connect_to_mongo, get_database
from app.services.artwork_service import ensure_seed_data, list_artworks


async def main() -> None:
    """Connects to Mongo, seeds if empty, and prints a short health summary."""
    settings = get_settings()

    if settings.use_memory:
        print("FAIL: MONGODB_URI is empty — Atlas credentials were not loaded.")
        print("Make sure atlas-credentials.env exists in art_exhibition_server/.")
        raise SystemExit(1)

    host_hint = settings.mongodb_uri.split("@")[-1].split("/")[0]
    print(f"Connecting to Atlas host: {host_hint}")
    print(f"Database name: {settings.mongodb_db}")

    await connect_to_mongo()
    await ensure_seed_data()

    db = get_database()
    assert db is not None
    count = await db["artworks"].count_documents({})
    sample = await list_artworks(page=1, per_page=1)

    print("OK: ping succeeded")
    print(f"OK: artworks in DB = {count}")
    if sample.items:
        print(f"OK: sample piece = {sample.items[0].title}")
    print("Storage mode: mongo")

    await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(main())
