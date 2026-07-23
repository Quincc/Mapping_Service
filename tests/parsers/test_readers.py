"""
Мини-тесты на функции parse_file().

✔ проверяем, что CSV, XLSX и JSON читаются
✖ unsupported формат бросает исключение
"""

from pathlib import Path

import orjson
import pandas as pd
import pytest

from app.parsers.exceptions import EmptyFile, UnsupportedFormat
from app.parsers.readers import parse_file, read_columns


def _make_tmp(path: Path, df: pd.DataFrame):
    if path.suffix == ".csv":
        df.to_csv(path, index=False)
    elif path.suffix == ".xlsx":
        df.to_excel(path, index=False)
    else:
        df.to_json(path, orient="records", lines=True)


@pytest.mark.parametrize("ext", [".csv", ".xlsx", ".json"])
def test_supported(ext, tmp_path: Path):
    df_in = pd.DataFrame({"a": [1, 2]})
    file = tmp_path / f"sample{ext}"
    _make_tmp(file, df_in)

    df_out = parse_file(file)
    pd.testing.assert_frame_equal(df_in, df_out)


def test_unsupported(tmp_path: Path):
    file = tmp_path / "sample.txt"
    file.write_text("noop")
    with pytest.raises(UnsupportedFormat):
        parse_file(file)


def test_json_object_is_single_row(tmp_path: Path):
    file = tmp_path / "sample.json"
    file.write_bytes(orjson.dumps({"a": 1, "b": "value"}))

    result = parse_file(file)

    assert result.to_dict(orient="records") == [{"a": 1, "b": "value"}]


def test_empty_file(tmp_path: Path):
    file = tmp_path / "sample.csv"
    file.touch()

    with pytest.raises(EmptyFile):
        parse_file(file)


@pytest.mark.parametrize("ext", [".csv", ".xlsx", ".json"])
def test_read_columns(ext, tmp_path: Path):
    file = tmp_path / f"sample{ext}"
    _make_tmp(file, pd.DataFrame({"first": [1], "second": [2]}))

    assert read_columns(file) == ["first", "second"]
