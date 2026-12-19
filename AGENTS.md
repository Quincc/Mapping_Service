# AGENTS.md

## Окружение и запуск

Python 3.12 и uv. Для проверки внешней отправки используйте тестовый HTTP endpoint, для S3 — тестовое хранилище.

```bash
uv sync --dev
```

Команды запуска

```bash
uv run uvicorn app.main:app --reload
```

## Где начать

[`app/main.py`](app/main.py), [`app/api/routers`](app/api/routers), [`app/parsers`](app/parsers). Полная карта в [ARCHITECTURE.md](ARCHITECTURE.md). Сценарии взаимодействия описаны в [DESIGN.md](DESIGN.md).

## Правила изменений

- Сохраняйте изоляцию файлов по проектам и контракты между парсером, маппингом, отчётом и отправкой.
- Если изменился запуск, внешний контракт или поток данных, обновите соответствующие разделы [README](README.md) или [архитектуры](ARCHITECTURE.md).

## Проверки

```bash
uv run pytest -q
uv run ruff check app tests
uv run ruff format --check app tests
```
