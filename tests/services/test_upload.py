from io import BytesIO

import pytest
from fastapi import UploadFile

from app.core.config import settings
from app.services.upload.service import store_local_file


@pytest.mark.asyncio
async def test_store_local_file(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "UPLOAD_DIR", tmp_path)

    async def ignore_event(event, payload):
        return None

    monkeypatch.setattr("app.services.upload.service.publish_event", ignore_event)
    upload = UploadFile(filename="source.csv", file=BytesIO(b"name\nAlice\n"))

    path = await store_local_file("project-1", upload)

    assert path.parent == tmp_path / "project-1"
    assert path.suffix == ".csv"
    assert path.read_bytes() == b"name\nAlice\n"


@pytest.mark.asyncio
async def test_store_local_file_rejects_unsupported_extension(tmp_path):
    upload = UploadFile(filename="source.exe", file=BytesIO(b"payload"))

    with pytest.raises(ValueError, match="unsupported_file_type"):
        await store_local_file("project-1", upload)


@pytest.mark.asyncio
async def test_store_local_file_rejects_path_traversal():
    upload = UploadFile(filename="source.csv", file=BytesIO(b"name\nAlice\n"))

    with pytest.raises(ValueError, match="invalid_project_id"):
        await store_local_file("../other", upload)
