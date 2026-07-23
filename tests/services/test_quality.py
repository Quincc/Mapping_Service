"""Юнит‑тесты движка проверки."""

import pandas as pd

from app.services.quality.checker import check_dataframe


def test_missing_required():
    df = pd.DataFrame({"email": ["a@x"], "name": ["A"]})
    qc = check_dataframe(df)
    assert any(i.type == "missing_field" and i.column == "birthdate" for i in qc.issues)


def test_optional_null_is_allowed():
    df = pd.DataFrame(
        {
            "name": ["A"],
            "email": ["a@example.test"],
            "birthdate": ["2025-01-01"],
            "amount": [None],
        }
    )

    assert check_dataframe(df).issues == []


def test_invalid_types_report_row_positions():
    df = pd.DataFrame(
        {
            "name": [123],
            "email": ["a@example.test"],
            "birthdate": ["not-a-date"],
        },
        index=["external-id"],
    )

    issues = check_dataframe(df).issues

    assert {(issue.row, issue.column, issue.type) for issue in issues} == {
        (0, "name", "type_mismatch"),
        (0, "birthdate", "type_mismatch"),
    }
