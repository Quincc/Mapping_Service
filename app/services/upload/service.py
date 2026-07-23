"""
Физическое сохранение загружаемых файлов.

Поддерживаются **два источника**:

1. **multipart-форма** (UI, cURL)     → `store_local_file`
2. **объект в S3-совместимом хранилище** → `store_s3_object`

Сохраняем файлы в `<UPLOAD_DIR>/<project_id>/` под уникальным именем
(`UUID + оригинальное_расширение`) и сразу публикуем событие
`file_received`, чтобы пайплайн или мониторинг могли отреагировать.
"""

import asyncio
import shutil
import uuid
from pathlib import Path

import aiofiles
import boto3
import botocore
from fastapi import UploadFile

from app.core.config import settings
from app.core.paths import project_directory
from app.parsers.readers import READERS

from .events import publish_event

# допустимые расширения (напр. ".csv,.xlsx,.json")
ALLOWED = settings.allowed_extensions.intersection(READERS)


def _project_directory(project_id: str) -> Path:
    return project_directory(settings.UPLOAD_DIR, project_id)


# ---------- multipart ----------
async def store_local_file(project_id: str, file: UploadFile) -> Path:
    """
    Сохраняет файл, пришедший multipart-формой, и возвращает абсолютный
    путь до него.

    Args:
        project_id: UUID проекта (каталог внутри UPLOAD_DIR)
        file:       объект UploadFile от FastAPI

    Raises:
        ValueError: если тип файла не из разрешённого списка.

    Side-effects:
        • создает директории (parents=True)
        • логирует событие 'file_received'
    """
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED:
        raise ValueError("unsupported_file_type")

    dest_dir = _project_directory(project_id)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{uuid.uuid4()}{ext}"

    try:
        async with aiofiles.open(dest, "wb") as out:
            while chunk := await file.read(1024 * 1024):
                await out.write(chunk)
    except Exception:
        dest.unlink(missing_ok=True)
        raise

    await publish_event("file_received", {"project_id": project_id, "path": str(dest)})
    return dest


# ---------- S3 ----------
def _s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT,
        region_name=settings.S3_REGION,
        aws_access_key_id=settings.S3_KEY,
        aws_secret_access_key=settings.S3_SECRET,
    )


def _download_s3_object(bucket: str, key: str, destination: Path) -> None:
    obj = _s3_client().get_object(Bucket=bucket, Key=key)
    with destination.open("wb") as output:
        shutil.copyfileobj(obj["Body"], output)


async def store_s3_object(project_id: str, bucket: str, key: str) -> Path:
    """
    Копирует объект из S3 и кладёт в локальный UPLOAD_DIR.

    Args:
        project_id: UUID проекта
        bucket:     имя S3-бакета
        key:        ключ объекта (path/to/file.csv)

    Raises:
        RuntimeError: если возникла ошибка S3-клиента.

    Returns:
        Путь до сохранённого файла.
    """
    ext = Path(key).suffix.lower()
    if ext not in ALLOWED:
        raise ValueError("unsupported_file_type")

    dest_dir = _project_directory(project_id)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{uuid.uuid4()}{ext}"

    try:
        await asyncio.to_thread(_download_s3_object, bucket, key, dest)
    except (botocore.exceptions.BotoCoreError, botocore.exceptions.ClientError) as exc:
        dest.unlink(missing_ok=True)
        raise RuntimeError(f"S3 error: {exc}") from exc
    except Exception:
        dest.unlink(missing_ok=True)
        raise

    await publish_event("file_received", {"project_id": project_id, "path": str(dest)})
    return dest
