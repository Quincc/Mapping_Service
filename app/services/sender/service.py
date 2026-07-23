"""
Функция верхнего уровня `send_dataframe`.
Принимает pandas.DataFrame + идентификаторы проекта,
преобразует в JSON и вызывает client.post_json().
"""

import asyncio
from pathlib import Path

import httpx
import orjson
import pandas as pd
import structlog

from app.clients.sender import post_json
from app.core.config import settings
from app.core.constants import DEFAULT_ENDPOINT, HDR_APIKEY, HDR_PROJECT
from app.core.paths import project_file
from app.schemas.sender import SendResult

log = structlog.get_logger()


async def send_dataframe(
    df: pd.DataFrame, project_id: str, api_key: str, url: str = DEFAULT_ENDPOINT
) -> SendResult:
    """Отправляет DataFrame как JSON‑массив.

    * **ok=True**  → сервер вернул 2xx;
    * **ok=False** → были network‑ошибки или 4xx/5xx после retry.
    """
    payload = orjson.loads(df.to_json(orient="records", date_format="iso"))
    headers = {HDR_PROJECT: project_id, HDR_APIKEY: api_key}

    try:
        resp = await post_json(url, payload, headers)
        attempts = int(resp.extensions.get("attempts", 1))
        return SendResult(
            status_code=resp.status_code, ok=True, attempts=attempts, response=resp.text[:200]
        )
    except httpx.HTTPError as exc:
        log.error("send_failed", error=str(exc))
        response = exc.response if isinstance(exc, httpx.HTTPStatusError) else None
        return SendResult(
            status_code=response.status_code if response is not None else 0,
            ok=False,
            attempts=getattr(exc, "attempts", 1),
            response=str(exc)[:200],
        )


async def send_dataframe_local(df: pd.DataFrame, project_id: str = "latest") -> Path:
    """Persist the normalized payload as a per-project processing artifact."""
    settings.SAVE_DIR.mkdir(parents=True, exist_ok=True)
    path = project_file(settings.SAVE_DIR, project_id, ".json")
    await asyncio.to_thread(
        df.to_json,
        path,
        orient="records",
        force_ascii=False,
        date_format="iso",
    )
    return path
