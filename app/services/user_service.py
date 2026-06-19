import asyncpg
from typing import Optional
from uuid import uuid4
from datetime import datetime, timezone
from app.models.user import UserCreate, UserUpdate, UserInDB
from app.utils.constants import USERS_TABLE, CLERK_ID_FIELD
from app.utils.errors import NotFoundError, ConflictError
from app.utils.logger import get_logger

logger = get_logger(__name__)

def utc_now():
    return datetime.now(timezone.utc)

class UserService:
    def __init__(self, db: asyncpg.Pool):
        self.db = db

    async def create_user(self, clerk_id: str, user_data: UserCreate) -> UserInDB:
        user_id = str(uuid4())
        created_at = utc_now()
        
        query = f"""
            INSERT INTO {USERS_TABLE} (id, clerk_id, name, age, weight, height, goal, level, sport, created_at)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            RETURNING *;
        """
        try:
            row = await self.db.fetchrow(
                query, 
                user_id, clerk_id, user_data.name, user_data.age, 
                user_data.weight, user_data.height, user_data.goal, 
                user_data.level, user_data.sport, created_at
            )
            logger.info(f"User created: {clerk_id}")
            return UserInDB(**dict(row))
        except asyncpg.UniqueViolationError:
            logger.warning(f"Duplicate user creation attempt: {clerk_id}")
            raise ConflictError("User already exists")
        except Exception as e:
            logger.error(f"Error creating user {clerk_id}: {str(e)}")
            raise

    async def auto_create_user(self, clerk_id: str) -> UserInDB:
        existing = await self.get_user_optional(clerk_id)
        if existing:
            return existing

        user_id = str(uuid4())
        created_at = utc_now()
        
        query = f"""
            INSERT INTO {USERS_TABLE} (id, clerk_id, name, created_at)
            VALUES ($1, $2, $3, $4)
            RETURNING *;
        """
        try:
            row = await self.db.fetchrow(query, user_id, clerk_id, "User", created_at)
            logger.info(f"Auto-created user: {clerk_id}")
            return UserInDB(**dict(row))
        except asyncpg.UniqueViolationError:
            logger.info(f"Race condition handled for {clerk_id}, fetching existing user")
            existing = await self.get_user_optional(clerk_id)
            if existing:
                return existing
            raise
        except Exception as e:
            logger.error(f"Error auto-creating user {clerk_id}: {str(e)}")
            raise

    async def get_user_by_clerk_id(self, clerk_id: str) -> UserInDB:
        user = await self.get_user_optional(clerk_id)
        if not user:
            logger.info(f"User not found, auto-creating: {clerk_id}")
            return await self.auto_create_user(clerk_id)
        return user

    async def get_user_optional(self, clerk_id: str) -> Optional[UserInDB]:
        query = f"SELECT * FROM {USERS_TABLE} WHERE {CLERK_ID_FIELD} = $1 LIMIT 1;"
        try:
            row = await self.db.fetchrow(query, clerk_id)
            if not row:
                return None
            return UserInDB(**dict(row))
        except Exception as e:
            logger.error(f"Error fetching user {clerk_id}: {str(e)}")
            raise

    async def update_user(self, clerk_id: str, update_data: UserUpdate):
        existing = await self.get_user_optional(clerk_id)
        if not existing:
            logger.warning(f"Update failed, user not found: {clerk_id}")
            raise NotFoundError("User not found")

        update_payload = update_data.model_dump(exclude_unset=True)
        if not update_payload:
            return existing

        update_payload["updated_at"] = utc_now()

        set_clauses = []
        values = []
        
        for i, (key, value) in enumerate(update_payload.items(), start=2):
            set_clauses.append(f"{key} = ${i}")
            values.append(value)
            
        set_query = ", ".join(set_clauses)
        query = f"""
            UPDATE {USERS_TABLE} 
            SET {set_query}
            WHERE {CLERK_ID_FIELD} = $1
            RETURNING *;
        """
        try:
            row = await self.db.fetchrow(query, clerk_id, *values)
            if not row:
                raise Exception("Update failed")
            logger.info(f"User updated: {clerk_id}")
            return UserInDB(**dict(row))
        except Exception as e:
            logger.error(f"Error updating user {clerk_id}: {str(e)}")
            raise

    async def delete_user(self, clerk_id: str) -> None:
        existing = await self.get_user_optional(clerk_id)
        if not existing:
            logger.warning(f"Delete failed, user not found: {clerk_id}")
            raise NotFoundError("User not found")

        query = f"DELETE FROM {USERS_TABLE} WHERE {CLERK_ID_FIELD} = $1;"
        try:
            await self.db.execute(query, clerk_id)
            logger.info(f"User deleted: {clerk_id}")
        except Exception as e:
            logger.error(f"Error deleting user {clerk_id}: {str(e)}")
            raise