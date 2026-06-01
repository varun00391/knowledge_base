from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ChatSourceSchema(BaseModel):
    filename: str
    page: int | None = None
    section: str | None = None
    chunk_id: str | None = None
    display: str | None = None


class ChatMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    sources: list[ChatSourceSchema] = Field(default_factory=list)
    timestamp: datetime


class ChatHistoryResponse(BaseModel):
    project_id: str
    messages: list[ChatMessageResponse]
