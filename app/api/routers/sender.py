"""
Ручной запуск отправки из UI‑страницы маппинга.
Потребуется, если пользователь хочет переотправить данные
из последнего загруженного файла проекта.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_current_project
from app.models.project import Project
from app.schemas.sender import SendResult
from app.services.preview import get_dataframe_last
from app.services.sender.service import send_dataframe

router = APIRouter(prefix="/send", tags=["sender"])


@router.post("/manual", response_model=SendResult)
async def send_manual(
    project: Annotated[Project, Depends(get_current_project)],
) -> SendResult:
    df = get_dataframe_last(project.id)
    if df is None:
        raise HTTPException(404, "no_data")
    api_key = project.api_key
    result = await send_dataframe(df, project.id, api_key)
    return result
