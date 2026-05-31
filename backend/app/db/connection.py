from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config.settings import settings

_client: AsyncIOMotorClient | None = None


async def connect_to_mongodb() -> None:
    global _client
    _client = AsyncIOMotorClient(settings.mongodb_url)


async def close_mongodb_connection() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None


def get_database() -> AsyncIOMotorDatabase:
    if _client is None:
        raise RuntimeError("MongoDB client is not initialized")
    return _client[settings.mongodb_db_name]
