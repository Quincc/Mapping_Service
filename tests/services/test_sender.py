"""
Юнит‑тест: проверяем, что send_dataframe правильно интерпретирует
успешный ответ сервера и ретрай при ошибке.
"""

import httpx
import orjson
import pandas as pd
import pytest

from app.core.config import settings
from app.services.sender.service import send_dataframe, send_dataframe_local


@pytest.mark.asyncio
async def test_send_mock(monkeypatch):
    async def fake_post_json(url, json_, headers):
        return httpx.Response(201, text="ok")

    monkeypatch.setattr("app.services.sender.service.post_json", fake_post_json)

    df = pd.DataFrame([{"x": 1}])
    res = await send_dataframe(df, "demo", "secret")
    assert res.ok and res.status_code == 201


@pytest.mark.asyncio
async def test_send_http_error_preserves_status_and_attempts(monkeypatch):
    async def fake_post_json(url, json_, headers):
        request = httpx.Request("POST", url)
        response = httpx.Response(503, request=request)
        error = httpx.HTTPStatusError("service unavailable", request=request, response=response)
        error.attempts = 3
        raise error

    monkeypatch.setattr("app.services.sender.service.post_json", fake_post_json)

    result = await send_dataframe(pd.DataFrame([{"x": 1}]), "demo", "secret")

    assert not result.ok
    assert result.status_code == 503
    assert result.attempts == 3


@pytest.mark.asyncio
async def test_save_dataframe_uses_project_specific_path(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "SAVE_DIR", tmp_path)

    path = await send_dataframe_local(pd.DataFrame([{"x": "значение"}]), "project-1")

    assert path == tmp_path / "project-1.json"
    assert orjson.loads(path.read_bytes()) == [{"x": "значение"}]
