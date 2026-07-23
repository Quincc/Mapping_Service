"""
Тестируем apply_mapping поверх `MappingConfig`.
"""

import pandas as pd
import pytest
from pydantic import ValidationError

from app.schemas.mapping import MappingConfig, MappingRule
from app.services.mapping.engine import apply_mapping


def test_apply_mapping():
    src = pd.DataFrame({"customer_name": [" ivan ivanov "]})
    cfg = MappingConfig(
        project_id="demo",
        rules=[MappingRule(source="customer_name", target="name", transform="trim", type="string")],
    )
    out = apply_mapping(src, cfg)
    assert out.iloc[0]["name"] == "ivan ivanov"


def test_missing_source_produces_nullable_column():
    src = pd.DataFrame({"known": [1, 2]})
    cfg = MappingConfig(
        project_id="demo",
        rules=[MappingRule(source="missing", target="result")],
    )

    out = apply_mapping(src, cfg)

    assert out.columns.tolist() == ["result"]
    assert out["result"].isna().all()


def test_normalized_targets_must_be_unique():
    with pytest.raises(ValidationError, match="target column names must be unique"):
        MappingConfig(
            project_id="demo",
            rules=[
                MappingRule(source="first", target="Full Name"),
                MappingRule(source="second", target="full_name"),
            ],
        )


def test_datefmt_transform_uses_configured_format():
    src = pd.DataFrame({"created": ["2025-06-07"]})
    cfg = MappingConfig(
        project_id="demo",
        rules=[
            MappingRule(
                source="created",
                target="created_at",
                transform="datefmt",
                date_format="%d.%m.%Y",
            )
        ],
    )

    out = apply_mapping(src, cfg)

    assert out.iloc[0]["created_at"] == "07.06.2025"
