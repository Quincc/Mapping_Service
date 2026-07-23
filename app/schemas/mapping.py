"""
Pydantic-схемы для REST-эндпойнтов модуля «Mapping».

* MappingRule   — одна строка таблицы (source → target + transform, type)
* MappingConfig — целый JSON-файл проекта
"""

from typing import Literal

from pydantic import BaseModel, Field, model_validator
from slugify import slugify

TransformName = Literal["trim", "title", "lower", "upper", "datefmt"]


class MappingRule(BaseModel):
    source: str = Field(min_length=1, examples=["customer_name"])
    target: str = Field(min_length=1, examples=["name"])
    type: Literal["string", "int", "float", "date"] = "string"
    transform: TransformName | None = None
    date_format: str | None = None


class MappingConfig(BaseModel):
    project_id: str
    rules: list[MappingRule]

    @model_validator(mode="after")
    def targets_must_be_unique(self) -> "MappingConfig":
        targets = [slugify(rule.target, separator="_") for rule in self.rules]
        if len(targets) != len(set(targets)):
            raise ValueError("target column names must be unique after normalization")
        return self
