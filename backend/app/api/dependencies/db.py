from collections.abc import AsyncGenerator

from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.connection import get_database


async def get_db() -> AsyncGenerator[AsyncIOMotorDatabase, None]:
    yield get_database()
