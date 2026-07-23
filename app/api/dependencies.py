"""
Зависимости FastAPI для доступа к БД и авторизации проекта.
"""

from secrets import compare_digest
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal, get_db
from app.models.project import Project
from app.repositories.projects import get_project


class ProjectNotFound(LookupError):
    """Raised when a background operation references an unknown project."""


async def authenticate_project(
    db: AsyncSession,
    project_id: str,
    api_key: str,
) -> Project:
    project = await get_project(db, project_id)
    if project is None or not compare_digest(project.api_key, api_key):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="invalid credentials",
        )
    return project


async def get_current_project(
    x_project_id: Annotated[str, Header(alias="X-PROJECT-ID")],
    x_api_key: Annotated[str, Header(alias="X-API-KEY")],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Project:
    """
    Проверка заголовков авторизации.

    • 403, если проект не найден или ключ не совпал.
    • Возвращает объект `Project`, чтобы эндпоинты не делали лишний select.
    """
    return await authenticate_project(db, x_project_id, x_api_key)


async def get_ui_project(
    project_id: Annotated[str, Query(description="UUID проекта")],
    api_key: Annotated[str, Query(description="API-ключ проекта")],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Project:
    """Authenticate browser requests carrying credentials in the query."""
    return await authenticate_project(db, project_id, api_key)


async def get_project_api_key(project_id: str) -> str:
    """Return the API key used by the background pipeline."""
    async with AsyncSessionLocal() as db:
        project = await get_project(db, project_id)
    if project is None:
        raise ProjectNotFound(f"project {project_id} not found")
    return project.api_key
