# API layer

Каталог `app/api` содержит HTTP‑границу приложения: общие FastAPI dependencies
и routers. Бизнес‑логика остаётся в `app/services`, доступ к БД — в
`app/repositories`.

---

## Структура

* `dependencies.py` — авторизация по API‑ключу и DB dependencies.
* `routers/projects.py` — CRUD проектов.
* `routers/uploads.py` — локальная и S3‑загрузка.
* `routers/mapping.py` — mapping config.
* `routers/quality.py` — отчёт качества.
* `routers/sender.py` — ручная отправка.

---

## Пример использования

```python
@router.post("/upload")
async def upload_file(
    project: Annotated[Project, Depends(get_current_project)],
):
    # project.id и project.api_key доступны
    ...
```

---

## Заметки

* Заголовки, ожидаемые от клиента:

  * `X-API-KEY`
  * `X-PROJECT-ID`
* Неверный ключ или неизвестный проект приводит к HTTP 403.

---

## Возможные улучшения

* Добавить OAuth/аутентификацию с ролями.
* Логгирование успехов/ошибок авторизации.

---
