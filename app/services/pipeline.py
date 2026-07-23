"""
Сквозной асинхронный ETL-конвейер:

    1. parse_file      – raw → DataFrame
    2. apply_mapping   – DataFrame → нормализованные колонки
    3. check_dataframe – контроль качества → issues / report.csv
    4. send_dataframe  – POST в внешний сервис (с ретраями)

Ошибки на любом шаге логируются и «пробрасываются» наружу,
чтобы фоновая задача `launch_pipeline` могла опубликовать
`file_failed` и поднять алёрт.
"""

from pathlib import Path

import pandas as pd
import structlog

from app.api.dependencies import get_project_api_key
from app.parsers.readers import parse_file
from app.schemas.sender import SendResult
from app.services.mapping.engine import apply_mapping
from app.services.mapping.storage import load_config
from app.services.quality.checker import check_dataframe
from app.services.quality.storage import save_report
from app.services.sender.service import send_dataframe, send_dataframe_local

log = structlog.get_logger()


async def run_full_pipeline(project_id: str, file_path: str) -> SendResult:
    """
    Выполняет все шаги для одного файла.

    Возвращает объект SendResult (ok / attempts / status_code).
    """
    path = Path(file_path)
    log.info("pipeline.start", project_id=project_id, file=file_path)

    # 1) Парсинг
    df: pd.DataFrame = parse_file(path)
    log.info("pipeline.parsed", rows=len(df))

    # 2) Маппинг
    try:
        cfg = load_config(project_id)
        df = apply_mapping(df, cfg)
        log.info("pipeline.mapped", cols=list(df.columns))
    except FileNotFoundError:
        log.warning("mapping_not_found", project_id=project_id)

    # 3) Контроль качества
    qc = check_dataframe(df)
    report_path = save_report(project_id, qc)
    if qc.issues:
        log.warning(
            "pipeline.quality_issues",
            count=len(qc.issues),
            report=str(report_path),
        )
    else:
        log.info("pipeline.quality_ok", report=str(report_path))

    # 4) Отправка наружу
    api_key = await get_project_api_key(project_id)  # достаём ваш ключ проекта
    send_res = await send_dataframe(df, project_id, api_key)
    await send_dataframe_local(df, project_id)
    if send_res.ok:
        log.info("pipeline.sent", status=send_res.status_code, attempts=send_res.attempts)
    else:
        log.error("pipeline.send_failed", status=send_res.status_code, attempts=send_res.attempts)

    log.info("pipeline.done", project_id=project_id, file=file_path)
    return send_res
