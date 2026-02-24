import os
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://catalog:catalog@localhost:5432/catalog")

# lazily created to avoid import-time side effects during tests
engine: Optional[object] = None
AsyncSessionLocal = None


def _ensure_engine() -> None:
    global engine, AsyncSessionLocal
    if engine is None:
        # tune pool for higher concurrency during load tests
        pool_size = int(os.getenv("DB_POOL_SIZE", "20"))
        max_overflow = int(os.getenv("DB_MAX_OVERFLOW", "10"))
        pool_timeout = int(os.getenv("DB_POOL_TIMEOUT", "30"))

        engine = create_async_engine(
            DATABASE_URL,
            echo=False,
            future=True,
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_timeout=pool_timeout,
        )
        AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    _ensure_engine()
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    _ensure_engine()
    try:
        import services.catalog.db_models as db_models
    except ModuleNotFoundError:
        # fallback when code is copied flat into /app inside container
        import importlib.util
        db_models_path = os.path.join(os.getcwd(), "db_models.py")
        spec = importlib.util.spec_from_file_location("services.catalog.db_models", db_models_path)
        db_models = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(db_models)

    async with engine.begin() as conn:
        await conn.run_sync(db_models.Base.metadata.create_all)
