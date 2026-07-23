import pytest

from app.schemas.sender import SendResult
from app.services.upload.tasks import launch_pipeline


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("ok", "expected_event"),
    [(True, "file_processed"), (False, "file_failed")],
)
async def test_launch_pipeline_emits_result_event(monkeypatch, ok, expected_event):
    async def pipeline(project_id, file_path):
        return SendResult(
            status_code=201 if ok else 503,
            ok=ok,
            attempts=1,
            response="result",
        )

    events = []

    async def capture_event(event, payload):
        events.append((event, payload))

    monkeypatch.setattr("app.services.upload.tasks.run_full_pipeline", pipeline)
    monkeypatch.setattr("app.services.upload.tasks.publish_event", capture_event)

    await launch_pipeline("project-1", "source.csv")

    assert events == [
        (
            expected_event,
            {
                "project_id": "project-1",
                "file": "source.csv",
                "status_code": 201 if ok else 503,
            },
        )
    ]
