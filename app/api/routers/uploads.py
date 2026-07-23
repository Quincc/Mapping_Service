"""
Эндпоинты загрузки файла.

* `POST /upload/local` — форма multipart (из UI) или cURL
* В ответе 201 + путь сохранённого файла
"""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile, status

from app.api.dependencies import get_current_project
from app.models.project import Project
from app.schemas.upload import UploadResponse
from app.services.upload.service import store_local_file, store_s3_object
from app.services.upload.tasks import launch_pipeline

router = APIRouter(prefix="/upload", tags=["upload"])


# локальный upload
@router.post("/local", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_local(
    bg: BackgroundTasks,
    project: Annotated[Project, Depends(get_current_project)],
    file: Annotated[UploadFile, File()],
) -> UploadResponse:
    """
    Сохраняем файл в локальную ФС и отстреливаем фоновую задачу.

    • Авторизация идёт через заголовки (`get_current_project`).
    • Событие `file_received` пишем синхронно, чтобы гарантировать
      наличие записи, даже если фон не запустится.
    """
    try:
        saved_path = await store_local_file(project.id, file)
    except ValueError as exc:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "unsupported_file_type",
        ) from exc

    bg.add_task(launch_pipeline, project.id, str(saved_path))  # ⬅ парсинг/валидация
    return UploadResponse(path=str(saved_path))


# S3
@router.post(
    "/s3/{bucket}/{key:path}",
    response_model=UploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_s3(
    bg: BackgroundTasks,
    bucket: str,
    key: str,
    project: Annotated[Project, Depends(get_current_project)],
) -> UploadResponse:
    try:
        saved_path = await store_s3_object(project.id, bucket, key)
    except ValueError as exc:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "unsupported_file_type",
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "s3_download_failed") from exc
    bg.add_task(launch_pipeline, project.id, str(saved_path))
    return UploadResponse(path=str(saved_path))
