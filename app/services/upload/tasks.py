"""
Фоновая задача, которая запускает полный ETL-пайплайн.

Смысл слоя:
* роутер знает только о `launch_pipeline`
* здесь можно ловить исключения, публиковать события,
  собирать метрики — не трогая логику самого ETL.
"""

from app.services.pipeline import run_full_pipeline

from .events import publish_event


async def launch_pipeline(project_id: str, file_path: str) -> None:
    """
    Запускаем ETL и публикуем событие о результате.

    NB: Не ретраим здесь — ретрай лучше делать в самом
        `run_full_pipeline` на отдельных шагах.
    """
    try:
        result = await run_full_pipeline(project_id, file_path)
        event = "file_processed" if result.ok else "file_failed"
        await publish_event(
            event,
            {
                "project_id": project_id,
                "file": file_path,
                "status_code": result.status_code,
            },
        )
    except Exception as exc:
        # логируем, чтобы можно было алёртить
        await publish_event(
            "file_failed",
            {"project_id": project_id, "file": file_path, "error": str(exc)},
        )
        raise
