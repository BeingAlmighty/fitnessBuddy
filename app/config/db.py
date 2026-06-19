import asyncpg
from app.config.settings import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

_db_pool = None

async def init_db_pool():
    global _db_pool
    settings = get_settings()
    try:
        _db_pool = await asyncpg.create_pool(
            dsn=settings.database_url,
            min_size=1,
            max_size=10,
        )
        logger.info("asyncpg connection pool initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize asyncpg pool: {str(e)}")
        raise

async def close_db_pool():
    global _db_pool
    if _db_pool:
        await _db_pool.close()
        logger.info("asyncpg connection pool closed")

def get_db() -> asyncpg.Pool:
    """
    Dependency function for FastAPI routes to get the DB pool.
    Raises an error if the pool hasn't been initialized yet.
    """
    global _db_pool
    if _db_pool is None:
        raise RuntimeError("Database pool is not initialized")
    return _db_pool