from fastapi import Header, HTTPException, status
from typing import Optional
from app.middleware.clerk_auth import verify_clerk_token, extract_clerk_id
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def get_current_user_id(
    authorization: str | None = Header(None),
) -> str:
    if not authorization:
        logger.info("Missing authorization header")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    scheme, _, token = authorization.partition(" ")
    scheme = scheme.lower()

    if scheme != "bearer" or not token:
        logger.warning("Invalid authorization header format")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = verify_clerk_token(token)
        clerk_id = extract_clerk_id(payload)
    except ValueError as e:
        logger.warning(f"Token verification failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    logger.debug(f"Authenticated user: {clerk_id}")
    return clerk_id