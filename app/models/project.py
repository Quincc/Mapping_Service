"""SQLAlchemy model for a mapping project."""

import secrets
import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Project(Base):
    """
    Таблица проектов маппинга.

    * `id`         – UUID в строковом виде (PK)
    * `name`       – уникальное человекочитаемое имя
    * `description`– опциональный текст
    * `api_key`    – токен, который кладётся в заголовок при отправке
    * `created_at` – время создания (UTC, TZ-aware)
    """

    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    api_key: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default=lambda: secrets.token_hex(16),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
