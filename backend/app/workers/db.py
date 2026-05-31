from pymongo import MongoClient

from app.core.config.settings import settings

_sync_client: MongoClient | None = None


def get_sync_database():
    global _sync_client
    if _sync_client is None:
        _sync_client = MongoClient(settings.mongodb_url)
    return _sync_client[settings.mongodb_db_name]
