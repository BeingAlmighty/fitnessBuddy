from fastapi import APIRouter, Depends, status, Request
import asyncpg
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.config.db import get_db
from app.dependencies.auth import get_current_user_id
from app.services.user_service import UserService
from app.models.user import UserCreate, UserUpdate, UserResponse
from app.utils.logger import get_logger

logger = get_logger(__name__)

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/users", tags=["users"])

def get_user_service(db: asyncpg.Pool = Depends(get_db)) -> UserService:
    return UserService(db)


@router.post("/me", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
async def create_user_profile(
    request: Request,
    user_data: UserCreate,
    clerk_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_user_service),
):
    logger.debug("Create user request", extra={"clerk_id": clerk_id})
    return await service.create_user(clerk_id, user_data)


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    clerk_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_user_service),
):
    logger.debug("Get user request", extra={"clerk_id": clerk_id})
    return await service.get_user_by_clerk_id(clerk_id)


@router.patch("/me", response_model=UserResponse)
@limiter.limit("10/minute")
async def update_user(
    request: Request,
    update_data: UserUpdate,
    clerk_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_user_service),
):
    logger.debug("Update user request", extra={"clerk_id": clerk_id})
    return await service.update_user(clerk_id, update_data)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
@limiter.limit("3/minute")
async def delete_user(
    request: Request,
    clerk_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_user_service),
):
    logger.debug("Delete user request", extra={"clerk_id": clerk_id})
    await service.delete_user(clerk_id)