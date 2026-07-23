"""
Проверка качества DataFrame по декларативной схеме.

Проверяются обязательные колонки, nullable-значения и типы из
`rules.REQUIRED_SCHEMA`. Сохранение отчёта остаётся ответственностью
pipeline/storage слоя.
"""

from numbers import Integral, Real

import pandas as pd

from app.schemas.quality import Issue, QCReport

from .rules import REQUIRED_SCHEMA, FieldType


def _matches_type(value: object, expected: FieldType) -> bool:
    if expected == "string":
        return isinstance(value, str)
    if expected == "int":
        return isinstance(value, Integral) and not isinstance(value, bool)
    if expected == "float":
        return isinstance(value, Real) and not isinstance(value, bool)
    if expected == "date":
        return isinstance(value, str) and not pd.isna(pd.to_datetime(value, errors="coerce"))
    return False


def check_dataframe(df: pd.DataFrame) -> QCReport:
    """Apply the configured schema checks without mutating the frame."""

    issues: list[Issue] = []

    # 1) наличие обязательных колонок
    for col, rule in REQUIRED_SCHEMA.items():
        if rule["required"] and col not in df.columns:
            issues.append(
                Issue(row=None, column=col, type="missing_field", detail="required column absent")
            )

    # 2) построчные проверки
    for row_number, (_, row) in enumerate(df.iterrows()):
        for col, rule in REQUIRED_SCHEMA.items():
            if col not in row:
                continue

            val = row[col]
            if pd.isna(val) or val == "":
                if rule["required"]:
                    issues.append(
                        Issue(
                            row=row_number,
                            column=col,
                            type="null_value",
                            detail="empty",
                        )
                    )
                continue

            expected = rule["type"]
            if not _matches_type(val, expected):
                issues.append(
                    Issue(
                        row=row_number,
                        column=col,
                        type="type_mismatch",
                        detail=f"expected {expected}",
                    )
                )

    return QCReport(total_rows=len(df), issues=issues)
