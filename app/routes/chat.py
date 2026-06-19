from fastapi import APIRouter, Depends, status, Request
import asyncpg
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel

from app.config.db import get_db
from app.dependencies.auth import get_current_user_id
from app.services.chat_service import ChatService
from app.utils.logger import get_logger

logger = get_logger(__name__)

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/chat", tags=["chat"])

def get_chat_service(db: asyncpg.Pool = Depends(get_db)) -> ChatService:
    return ChatService(db)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

@router.post("/", response_model=ChatResponse)
@limiter.limit("20/minute")
async def chat_with_agent(
    request: Request,
    payload: ChatRequest,
    clerk_id: str = Depends(get_current_user_id),
    service: ChatService = Depends(get_chat_service)
):
    logger.debug("Chat request received", extra={"clerk_id": clerk_id})
    response_text = await service.process_message(clerk_id, payload.message)
    return ChatResponse(response=response_text)

@router.get("/history")
async def get_chat_history(
    clerk_id: str = Depends(get_current_user_id),
    service: ChatService = Depends(get_chat_service)
):
    logger.debug("Chat history requested", extra={"clerk_id": clerk_id})
    return await service.get_chat_history(clerk_id)
