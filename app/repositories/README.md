## Project persistence

Модуль управления проектами в сервисе. Отвечает за регистрацию проектов, хранение метаданных, аутентификацию по `project_id` + `api_key`, и базовые CRUD-операции.

---

### 📌 Назначение

Каждый проект в системе — это изолированное пространство с уникальным API-ключом, в которое загружаются и обрабатываются данные. Модуль `project` реализует:

* регистрацию нового проекта;
* хранение и получение метаинформации (ID, имя, описание, дата создания, ключ);
* проверку доступа к приватным эндпоинтам (API-ключ);
* валидацию и обработку запросов, связанных с проектом.

---

### 🧰 Расположение по слоям

| Файл | Назначение |
| ---- | ---------- |
| `app/api/dependencies.py` | Авторизация и DB dependency |
| `app/api/routers/projects.py` | HTTP‑маршруты `/projects` |
| `app/db/` | SQLAlchemy base, engine и session factory |
| `app/models/project.py` | ORM‑модель проекта |
| `app/repositories/projects.py` | CRUD‑операции |
| `app/schemas/project.py` | Pydantic‑схемы API |
| `tests/api/test_projects.py` | API‑тесты |

---

### 🔐 Аутентификация

Почти все защищённые маршруты используют зависимость:

```python
project = Depends(get_current_project)
```

Она проверяет соответствие `project_id` и `api_key` из запроса данным в БД. Возвращает `Project` или возбуждает `HTTPException 403`.

---

### 🧪 Пример запроса

```bash
curl -X POST http://localhost:8000/projects/ \
     -H "Content-Type: application/json" \
     -d '{"name": "demo"}'
```

Ответ:

```json
{
  "id": "xxx-yyy",
  "name": "demo",
  "created_at": "...",
  "api_key": "abc123..."
}
```

API‑ключ возвращается при создании проекта. Последующие read‑ответы его не
содержат.

---

### 🗂️ Таблица БД `projects`

| Поле        | Тип      | Описание                         |
| ----------- | -------- | -------------------------------- |
| id          | UUID     | Уникальный идентификатор проекта |
| name        | string   | Название проекта (уникально)     |
| description | string?  | Опциональное описание            |
| api\_key    | string   | Уникальный API-ключ проекта      |
| created\_at | datetime | Дата и время создания            |
