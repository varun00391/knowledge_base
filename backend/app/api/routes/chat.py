from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.api.dependencies.db import get_db
from app.schemas.chat import ChatHistoryResponse, ChatMessageResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/api/v1/projects", tags=["chat"])


@router.get("/{project_id}/chat/messages", response_model=ChatHistoryResponse)
async def list_chat_messages(
    project_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> ChatHistoryResponse:
    service = ChatService(db)
    messages = await service.list_messages(project_id)
    return ChatHistoryResponse(
        project_id=project_id,
        messages=[
            ChatMessageResponse(
                id=m["message_id"],
                role=m["role"],
                content=m["content"],
                sources=m.get("sources", []),
                timestamp=m["created_at"],
            )
            for m in messages
        ],
    )
