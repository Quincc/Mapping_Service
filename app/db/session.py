"""
Инициализация БД модуля «Управление проектами».

* Асинхронный движок (`AsyncEngine`) для единообразия со всем приложением.
* `init_models()` вызывается на старте приложения и создаёт таблицы,
  если их ещё нет (замена Alembic-миграциям в прототипе).
"""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings

from .base import Base

DATABASE_URL = f"sqlite+aiosqlite:///{settings.DB_PATH}"

engine: AsyncEngine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncIterator[AsyncSession]:
    """Provide one database session per request."""
    async with AsyncSessionLocal() as session:
        yield session


async def init_models() -> None:
    """
    Создать все таблицы (idempotent).

    Важно: импорт модели внутри функции
    чтобы избежать циклической зависимости при старте.
    """
    from app.models import project as _project  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
