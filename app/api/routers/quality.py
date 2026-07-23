"""
FastAPI‑роуты для модуля quality.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse

from app.api.dependencies import get_current_project
from app.core.config import settings
from app.core.paths import project_directory
from app.models.project import Project

router = APIRouter(prefix="/quality", tags=["quality"])


@router.get("/report")
async def download_report(
    project: Annotated[Project, Depends(get_current_project)],
) -> FileResponse:
    path = project_directory(settings.REPORT_DIR, project.id) / "quality_report.csv"
    if not path.exists():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "report_not_found")
    return FileResponse(path, filename="quality_report.csv", media_type="text/csv")
