## 📁 app/parsers

Модуль `parsers` отвечает только за чтение входных файлов в DataFrame.
Оркестрация ETL находится в `app/services/pipeline.py`, preview — в
`app/services/preview.py`.

---

### 🔬 Состав

* `readers.py` — содержит универсальную функцию `parse_file`, которая определяет формат файла (CSV, JSON, Excel) и возвращает `pandas.DataFrame`.
* `exceptions.py` — пользовательские исключения, связанные с обработкой файлов.
* `tests/parsers/test_readers.py` — модульные тесты readers.

---

### 🔧 pipeline.py

Основной вход в пайплайн:

```python
async def run_full_pipeline(project_id: str, file_path: str):
```

Этапы:

* Чтение и парсинг файла через `parse_file()`
* Проверка качества данных
* Отправка данных через API (если возможно)

---

### ✏️ preview\.py

Получает имена колонок последнего загруженного файла для UI маппинга.

---

### 🔍 readers.py

Поддерживает различные форматы:

* `.csv` — `pd.read_csv`
* `.json` — JSON‑массив, одиночный объект или JSON Lines
* `.xlsx` — `pd.read_excel`

Функция:

```python
def parse_file(path: Path) -> pd.DataFrame
```

---

### 📊 test\_readers.py

Покрывает тестами корректность разбора файлов:

* CSV: наличие колонок, правильный тип результата
* JSON: корректность значений

---

### ⚠️ Исключения

`UnsupportedFormat`, `ParseError` и `EmptyFile`.

---

### 🔄 Взаимодействие

Вызов происходит из `app/services/upload/tasks.py` через
`app/services/pipeline.run_full_pipeline()`.

---

### 📅 TODO / улучшения

* [ ] Добавить логгирование типов ошибок парсинга
* [ ] Поддержка дополнительных форматов (Parquet, XML)
* [ ] Локализация сообщений об ошибках
