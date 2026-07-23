"""
Функции чтения разных форматов в **pandas.DataFrame**.

Поддерживаем три формата, перечисленные в ALLOWED_EXT:

    .csv   → read_csv
    .xlsx  → read_excel (первый лист)
    .json  → JSON-массив, одиночный объект или JSON Lines

Если нужно добавить новый тип (паркет, avro) — дописываем функцию
`_read_parquet()` и регистрируем пары `".parquet": _read_parquet`
в READERS.
"""

from pathlib import Path

import orjson
import pandas as pd

from app.core.config import settings

from .exceptions import EmptyFile, ParseError, UnsupportedFormat


def _ensure_not_empty(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty and not len(df.columns):
        raise EmptyFile("file contains no tabular data")
    return df


def read_csv(path: Path) -> pd.DataFrame:
    try:
        return _ensure_not_empty(pd.read_csv(path))
    except pd.errors.EmptyDataError as exc:
        raise EmptyFile("CSV file is empty") from exc
    except EmptyFile:
        raise
    except Exception as exc:
        raise ParseError(f"CSV error: {exc}") from exc


def read_xlsx(path: Path) -> pd.DataFrame:
    try:
        return _ensure_not_empty(pd.read_excel(path, engine="openpyxl"))
    except EmptyFile:
        raise
    except Exception as exc:
        raise ParseError(f"XLSX error: {exc}") from exc


def _json_to_dataframe(data: object) -> pd.DataFrame:
    if isinstance(data, list):
        return pd.DataFrame(data)
    if isinstance(data, dict):
        try:
            return pd.DataFrame(data)
        except ValueError:
            return pd.DataFrame([data])
    raise ValueError("top-level JSON value must be an object or array")


def read_json(path: Path) -> pd.DataFrame:
    try:
        content = path.read_bytes()
        if not content.strip():
            raise EmptyFile("JSON file is empty")

        try:
            data = orjson.loads(content)
        except orjson.JSONDecodeError:
            data = [orjson.loads(line) for line in content.splitlines() if line.strip()]

        return _ensure_not_empty(_json_to_dataframe(data))
    except EmptyFile:
        raise
    except Exception as exc:
        raise ParseError(f"JSON error: {exc}") from exc


READERS = {
    ".csv": read_csv,
    ".xlsx": read_xlsx,
    ".json": read_json,
}


def _reader_for(path: Path):
    extension = path.suffix.lower()
    if extension not in settings.allowed_extensions or extension not in READERS:
        raise UnsupportedFormat(extension)
    return extension, READERS[extension]


def parse_file(path: Path) -> pd.DataFrame:
    """
    Определяет reader по расширению и возвращает DataFrame.

    Args:
        path: абсолютный/относительный путь к файлу

    Raises:
        UnsupportedFormatError: если формат неизвестен
        EmptyFileError: если файл открылся, но данных нет
    """
    _, reader = _reader_for(path)
    return reader(path)


def read_columns(path: Path) -> list[str]:
    """Read only tabular headers where the file format supports it."""
    extension, _ = _reader_for(path)
    try:
        if extension == ".csv":
            return pd.read_csv(path, nrows=0).columns.tolist()
        if extension == ".xlsx":
            return pd.read_excel(path, engine="openpyxl", nrows=0).columns.tolist()
    except pd.errors.EmptyDataError as exc:
        raise EmptyFile(f"{extension} file is empty") from exc
    except Exception as exc:
        raise ParseError(f"{extension} header error: {exc}") from exc
    return read_json(path).columns.tolist()
