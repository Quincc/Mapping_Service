"""
Сохранение / загрузка JSON-конфига маппинга.

Файлы лежат в директории `config/<project_id>.json`.
"""

from pathlib import Path

import orjson

from app.core.config import settings
from app.core.paths import project_file
from app.schemas.mapping import MappingConfig


def cfg_path(project_id: str) -> Path:
    return project_file(settings.CONFIG_DIR, project_id, ".json")


def save_config(cfg: MappingConfig) -> None:
    """Сериализация схемы в JSON (pretty-print для удобства git-diff)."""
    settings.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    cfg_path(cfg.project_id).write_bytes(
        orjson.dumps(cfg.model_dump(mode="json"), option=orjson.OPT_INDENT_2)
    )


def load_config(project_id: str) -> MappingConfig:
    """Загрузка схемы; FileNotFoundError, если ещё не создали."""
    return MappingConfig.model_validate(orjson.loads(cfg_path(project_id).read_bytes()))
