from pathlib import Path

import pandas as pd
import pytest

from app.schemas.sender import SendResult
from app.services.pipeline import run_full_pipeline


@pytest.mark.asyncio
async def test_pipeline_returns_send_result(monkeypatch, tmp_path):
    source = tmp_path / "source.csv"
    pd.DataFrame(
        {
            "name": ["Alice"],
            "email": ["alice@example.test"],
            "birthdate": ["2025-01-01"],
        }
    ).to_csv(source, index=False)

    def no_mapping(project_id):
        raise FileNotFoundError

    async def get_api_key(project_id):
        return "secret"

    expected = SendResult(status_code=201, ok=True, attempts=1, response="ok")

    async def send(df, project_id, api_key):
        return expected

    async def save_local(df, project_id):
        return Path("unused.json")

    monkeypatch.setattr("app.services.pipeline.load_config", no_mapping)
    monkeypatch.setattr("app.services.pipeline.get_project_api_key", get_api_key)
    monkeypatch.setattr("app.services.pipeline.send_dataframe", send)
    monkeypatch.setattr("app.services.pipeline.send_dataframe_local", save_local)
    monkeypatch.setattr(
        "app.services.pipeline.save_report",
        lambda project_id, report: tmp_path / "quality_report.csv",
    )

    result = await run_full_pipeline("project-1", str(source))

    assert result == expected
