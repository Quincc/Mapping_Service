"""
HTTP‑клиент на основе **httpx.AsyncClient** с ограниченными
экспоненциальными retry для transport‑ошибок и ответов 5xx.

Зачем отдельный файл?
* Чётко отделяем логику сетевого взаимодействия от бизнес‑кода.
* У нас единая точка, где настроены таймауты, заголовки и retry‑политика.
"""

import asyncio
from typing import Any

import httpx

from app.core.constants import DEFAULT_RETRIES

TIMEOUT = httpx.Timeout(10.0, connect=5.0)


def _is_retryable(exc: httpx.HTTPError) -> bool:
    return isinstance(exc, httpx.TransportError) or (
        isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code >= 500
    )


async def post_json(
    url: str,
    json_: Any,
    headers: dict[str, str],
    max_attempts: int = DEFAULT_RETRIES,
) -> httpx.Response:
    """POST JSON and retry transport errors and 5xx responses."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")

    async with httpx.AsyncClient(http2=True, timeout=TIMEOUT) as client:
        for attempt in range(1, max_attempts + 1):
            try:
                response = await client.post(url, json=json_, headers=headers)
                response.raise_for_status()
                response.extensions["attempts"] = attempt
                return response
            except (httpx.TransportError, httpx.HTTPStatusError) as exc:
                exc.attempts = attempt
                if attempt == max_attempts or not _is_retryable(exc):
                    raise
                await asyncio.sleep(2 ** (attempt - 1))

    raise RuntimeError("unreachable")
