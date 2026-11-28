from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import get_settings

_client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient | None:
    """Returns the shared Mongo client, or None when running in memory mode."""
    return _client


def get_database() -> AsyncIOMotorDatabase | None:
    """Returns the configured Mongo database, or None in memory mode."""
    settings = get_settings()
    if _client is None:
        return None
    return _client[settings.mongodb_db]


async def connect_to_mongo() -> None:
    """Opens the Mongo connection when MONGODB_URI is configured and pings Atlas."""
    global _client
    settings = get_settings()
    if settings.use_memory:
        _client = None
        return

    _client = AsyncIOMotorClient(settings.mongodb_uri)
    # Fail fast on bad credentials / network / Atlas IP allowlist issues.
    await _client.admin.command("ping")


async def close_mongo_connection() -> None:
    """Closes the Mongo client on app shutdown."""
    global _client
    if _client is not None:
        _client.close()
        _client = None
