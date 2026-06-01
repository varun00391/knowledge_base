from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chat, file_content, files, health, projects, query
from app.core.config.settings import settings
from app.core.logging.setup import setup_logging, get_logger
from app.db.connection import close_mongodb_connection, connect_to_mongodb, get_database
from app.db.indexes import ensure_indexes
from app.services.storage_service import StorageService

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Starting %s", settings.app_name)
    await connect_to_mongodb()
    await ensure_indexes(get_database())
    StorageService().ensure_bucket()
    yield
    await close_mongodb_connection()
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(projects.router)
app.include_router(files.router)
app.include_router(file_content.router)
app.include_router(query.router)
app.include_router(chat.router)
