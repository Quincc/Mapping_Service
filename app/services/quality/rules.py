"""
Декларативная схема обязательности и ожидаемых типов полей.
"""

from typing import Literal, TypedDict

FieldType = Literal["string", "int", "float", "date"]


class FieldRule(TypedDict):
    required: bool
    type: FieldType


# целевой шаблон
REQUIRED_SCHEMA: dict[str, FieldRule] = {
    "name": {"required": True, "type": "string"},
    "email": {"required": True, "type": "string"},
    "birthdate": {"required": True, "type": "date"},
    "amount": {"required": False, "type": "float"},
}
