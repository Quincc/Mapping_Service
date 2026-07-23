"""
REST-эндпойнты модуля «Mapping» отвечают за получение и сохранение конфигурации маппинга данных.

GET  /mapping/  — вернуть текущий JSON-конфиг
PUT  /mapping/  — сохранить конфиг из UI-формы (плоский JSON от HTMX)

Авторизация по заголовкам X-PROJECT-ID и X-API-KEY.
Конфиги хранятся в файле config/<project_id>.json
"""

import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError

from app.api.dependencies import get_current_project
from app.models.project import Project
from app.schemas.mapping import MappingConfig
from app.services.mapping.storage import cfg_path, load_config, save_config

router = APIRouter(prefix="/mapping", tags=["mapping"])
RULE_FIELD_PATTERN = re.compile(r"rules\[(\d+)\]\[(\w+)\]")


def _rules_from_payload(raw: dict[str, object]) -> list[object]:
    structured_rules = raw.get("rules")
    if isinstance(structured_rules, list):
        return structured_rules

    rules_by_index: dict[int, dict[str, object]] = {}
    for key, value in raw.items():
        match = RULE_FIELD_PATTERN.fullmatch(key)
        if match is None:
            continue
        index = int(match.group(1))
        field = match.group(2)
        rules_by_index.setdefault(index, {})[field] = value or None
    return [rules_by_index[index] for index in sorted(rules_by_index)]


@router.get("/", response_model=MappingConfig, summary="Получить текущий конфиг маппинга")
async def get_cfg(
    project: Annotated[Project, Depends(get_current_project)],
) -> MappingConfig:
    """
    Возвращает JSON-конфиг маппинга для проекта.
    Если конфиг не найден, возвращает 404 mapping_not_found.
    """
    if not cfg_path(project.id).exists():
        raise HTTPException(status_code=404, detail="mapping_not_found")
    return load_config(project.id)


@router.put(
    "/",
    response_model=MappingConfig,
    status_code=status.HTTP_201_CREATED,
    summary="Создать или обновить конфиг маппинга",
)
async def put_cfg(
    request: Request,
    project: Annotated[Project, Depends(get_current_project)],
) -> MappingConfig:
    """
    Принимает «плоский» JSON из HTMX-формы (ключи вида rules[i][field]),
    преобразует их в список правил, валидирует через Pydantic и сохраняет конфиг.
    """
    raw = await request.json()
    if not isinstance(raw, dict):
        raise HTTPException(status_code=422, detail="mapping_payload_must_be_an_object")

    # Проверка project_id
    if raw.get("project_id") != project.id:
        raise HTTPException(status_code=400, detail="project_id_mismatch")

    try:
        cfg = MappingConfig.model_validate(
            {"project_id": project.id, "rules": _rules_from_payload(raw)}
        )
    except ValueError as exc:
        errors = exc.errors() if hasattr(exc, "errors") else [{"msg": str(exc)}]
        raise RequestValidationError(errors) from exc
    save_config(cfg)
    return cfg
