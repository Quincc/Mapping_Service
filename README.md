# Mapping Service

[Архитектура](ARCHITECTURE.md) · [Интерфейс](DESIGN.md) · [Работа с проектом](AGENTS.md)

**Mapping Service** — это мини‑ETL‑платформа, которая принимает произвольные файлы (CSV/XLSX/JSON), нормализует их по настроенному маппингу, проверяет качество данных и отправляет результат во внешний REST API.

<div align="center">
<b>RAW file ➜ Parser ➜ Mapping ➜ Quality ➜ Sender ➜ External API</b>
</div>

---

## ✨ Ключевые возможности

| Шаг            | Модуль    | Что делает                                                                                                 |
| -------------- | --------- | ---------------------------------------------------------------------------------------------------------- |
| **Загрузка**   | `upload`  | Принимает файл (формой или из S3), сохраняет в `uploads/<project_id>/`, публикует событие `file_received`. |
| **Парсинг**    | `parser`  | Определяет формат, читает в `pandas.DataFrame`.                                                            |
| **Маппинг**    | `mapping` | Применяет JSON‑конфиг: переименование, типизация, трансформации строк.                                     |
| **Качество**   | `quality` | Проверки (пропуски, типы, диапазоны). Формирует `reports/<project_id>/quality_report.csv`.                 |
| **Отправка**   | `sender`  | Конвертирует DataFrame в JSON и отправляет во внешний API с retry для временных ошибок.                    |
| **Управление** | `project` | CRUD проектов, выдача API‑ключей, авторизация на всех защищённых эндпойнтах.                               |

---

## 🗂️ Структура репозитория

```
Mapping_Service/
├── .vscode/            # Material Icon Theme associations
├── app/
│   ├── api/
│   │   ├── dependencies.py  # auth и FastAPI dependencies
│   │   └── routers/         # HTTP-маршруты
│   ├── clients/        # клиенты внешних сервисов
│   ├── core/           # config, constants, безопасные пути
│   ├── db/             # SQLAlchemy base, engine и sessions
│   ├── models/         # ORM-модели
│   ├── parsers/        # CSV/XLSX/JSON readers
│   ├── repositories/   # доступ к данным
│   ├── schemas/        # Pydantic DTO
│   ├── services/       # бизнес-логика и ETL pipeline
│   └── templates/      # UI (HTMX + Pico.css)
├── tests/
│   ├── api/
│   ├── parsers/
│   └── services/
├── uploads/            # сохраняемые файлы (git‑ignored)
├── reports/            # quality‑отчёты (git‑ignored)
├── pyproject.toml      # зависимости и настройки инструментов
├── uv.lock             # воспроизводимый lock-файл
└── README.md           # этот файл
```

---

## 🚀 Быстрый старт

```bash
# 1. Создаём окружение и ставим runtime + dev зависимости
uv sync --dev

# 2. Экспортируем переменные окружения (минимум)
export SENDER_ENDPOINT=https://example.com/api/v1/upload

# 3. Запускаем
uv run uvicorn app.main:app --reload
```

Откройте [http://127.0.0.1:8000/upload](http://127.0.0.1:8000/upload) — UI для загрузки.
Swagger доступен на `/docs`.

### Переменные окружения

| Var                                  | По умолчанию       | Описание                     |
| ------------------------------------ | ------------------ | ---------------------------- |
| `UPLOAD_DIR`                         | `./uploads`        | Каталог для RAW‑файлов       |
| `CONFIG_DIR`                         | `./config`         | JSON‑конфиги маппинга        |
| `REPORT_DIR`                         | `./reports`        | CSV‑отчёты качества          |
| `SAVE_DIR`                           | `./saves`          | Нормализованные JSON‑данные  |
| `SENDER_ENDPOINT`                    |  —                 | URL внешнего API             |
| `ALLOWED_EXT`                        | `.csv,.xlsx,.json` | Список расширений            |
| `DB_PATH`                            | `mapping.db`       | SQLite‑файл проектов         |
| S3 vars (`S3_ENDPOINT`, `S3_KEY`, …) |  —                 | Для `upload.store_s3_object` |

---

## 📑 Основные API‑эндпойнты

| Метод  | URL               | Описание                                    |
| ------ | ----------------- | ------------------------------------------- |
| `POST` | `/projects/`      | Создать проект и один раз вернуть `api_key` |
| `GET`  | `/upload`         | Страница загрузки с query‑авторизацией      |
| `POST` | `/upload/local`   | Загрузить файл через multipart              |
| `POST` | `/upload/s3/*`    | Скачать объект из S3 в проект               |
| `GET`  | `/mapping/`       | Получить конфигурацию маппинга              |
| `PUT`  | `/mapping/`       | Создать или обновить конфигурацию           |
| `POST` | `/send/manual`    | Переотправить последний файл проекта        |
| `GET`  | `/quality/report` | Скачать CSV‑отчёт качества                  |

> Все защищённые API‑маршруты требуют заголовков `X-PROJECT-ID` и
> `X-API-KEY`. Read‑ответы проектов не содержат API‑ключ.

---

## 🧪 Тестирование

```bash
uv sync --dev
uv run pytest -q
uv run ruff check app tests
uv run ruff format --check app tests
uv run python -m compileall -q app tests
```

Парсер принимает JSON‑массивы, одиночные JSON‑объекты и JSON Lines.
Тесты используют временные каталоги и отдельную SQLite‑БД.

---

## 🛠️ Технологии

* **FastAPI** (+ Uvicorn) — REST & UI
* **pandas** — работа с табличными данными
* **SQLAlchemy 2.x (async)** — хранение проектов (SQLite)
* **httpx** — HTTP‑запросы с retry для transport‑ошибок и ответов 5xx
* **structlog** — структурированное логирование
* **HTMX + Pico.css** — минимальный фронт без сборщика
* **uv** — Python, зависимости, lock-файл и запуск команд

### Иконки каталогов

Workspace рекомендует расширение `PKief.material-icon-theme`, активирует его и
задаёт ассоциации для всех архитектурных каталогов в `.vscode/settings.json`.

---

## © 2026 — Mapping Service
