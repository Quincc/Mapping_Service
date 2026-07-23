"""
REST-роуты модуля проектов.

prefix = /projects
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_project
from app.db.session import get_db
from app.models.project import Project
from app.repositories.projects import create_project, delete_project, get_project, list_projects
from app.schemas.project import ProjectCreate, ProjectCreated, ProjectRead

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/", response_model=ProjectCreated, status_code=201)
async def create_(
    data: ProjectCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Project:
    """Создать новый проект."""
    try:
        return await create_project(db, data)
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="project_name_already_exists",
        ) from exc


@router.get("/", response_model=list[ProjectRead])
async def list_(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[Project]:
    """Список всех проектов (MVP без пагинации)."""
    return await list_projects(db)


@router.get("/{proj_id}", response_model=ProjectRead)
async def get_(
    proj_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Project:
    """Получить один проект по UUID (404, если нет)."""
    proj = await get_project(db, proj_id)
    if proj is None:
        raise HTTPException(404, "not found")
    return proj


@router.delete("/{proj_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_(
    proj_id: str,
    current_project: Annotated[Project, Depends(get_current_project)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """Удалить проект (только владелец)."""
    if current_project.id != proj_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "project_id_mismatch")
    await delete_project(db, proj_id)
