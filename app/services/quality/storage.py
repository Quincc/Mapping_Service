"""Сохранение отчёта о качестве в CSV."""

from pathlib import Path

import pandas as pd

from app.core.config import settings
from app.core.paths import project_directory
from app.schemas.quality import QCReport


def save_report(project_id: str, report: QCReport) -> Path:
    out_dir = project_directory(settings.REPORT_DIR, project_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "quality_report.csv"

    df = pd.DataFrame(
        [issue.model_dump() for issue in report.issues],
        columns=["row", "column", "type", "detail"],
    )
    df.to_csv(path, index=False)
    return path
