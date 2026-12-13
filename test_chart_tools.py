from pathlib import Path

import pandas as pd
import pytest

import chart_tools
from chart_tools import create_chart


@pytest.fixture(autouse=True)
def temporary_chart_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(chart_tools, "CHART_DIR", tmp_path)


@pytest.fixture
def dataframe():
    return pd.DataFrame({
        "month": ["January", "February", "March", "April"],
        "sales": [100, 200, 300, None],
    })


def test_chart_creates_png(dataframe):
    result = create_chart(dataframe, "month", "sales")
    path = Path(result["path"])

    assert path.exists()
    assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert result["chart_type"] == "line"
    assert result["plotted_values"] == 3
    assert result["missing_y"] == 1
    assert result["total_rows"] == 4


def test_missing_column(dataframe):
    with pytest.raises(ValueError, match="не найден"):
        create_chart(dataframe, "month", "profit")


def test_nonnumeric_y(dataframe):
    dataframe["description"] = ["a", "b", "c", "d"]

    with pytest.raises(ValueError, match="числовым"):
        create_chart(dataframe, "month", "description")


def test_duplicate_x_requires_aggregation():
    dataframe = pd.DataFrame({
        "month": ["January", "January"],
        "sales": [100, 200],
    })

    with pytest.raises(ValueError, match="повторяются"):
        create_chart(dataframe, "month", "sales")


def test_all_missing_y():
    dataframe = pd.DataFrame({
        "month": ["January", "February"],
        "sales": pd.Series([None, None], dtype="float64"),
    })

    with pytest.raises(ValueError, match="Нет числовых"):
        create_chart(dataframe, "month", "sales")


def test_missing_x_is_excluded():
    dataframe = pd.DataFrame({
        "month": ["January", None, "March"],
        "sales": [100, 200, 300],
    })

    result = create_chart(dataframe, "month", "sales")

    assert result["excluded_missing_x"] == 1
    assert result["plotted_values"] == 2
    assert result["minimum"] == 100.0
    assert result["maximum"] == 300.0


def test_each_chart_has_unique_path(dataframe):
    first = create_chart(dataframe, "month", "sales")
    second = create_chart(dataframe, "month", "sales")

    assert first["path"] != second["path"]
    assert Path(first["path"]).exists()
    assert Path(second["path"]).exists()
def test_bar_chart_creates_png(dataframe):
    result = create_chart(
        dataframe,
        x="month",
        y="sales",
        chart_type="bar",
    )

    path = Path(result["path"])

    assert path.exists()
    assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert result["chart_type"] == "bar"
    assert result["plotted_values"] == 3
    assert result["missing_y"] == 1


def test_histogram_excludes_missing_values(dataframe):
    result = create_chart(
        dataframe,
        x="sales",
        chart_type="histogram",
    )

    path = Path(result["path"])

    assert path.exists()
    assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert result["chart_type"] == "histogram"
    assert result["y"] is None
    assert result["total_rows"] == 4
    assert result["plotted_values"] == 3
    assert result["excluded_missing_x"] == 1
    assert result["minimum"] == 100.0
    assert result["maximum"] == 300.0


def test_histogram_rejects_text_column(dataframe):
    with pytest.raises(ValueError, match="числовым"):
        create_chart(
            dataframe,
            x="month",
            chart_type="histogram",
        )


def test_histogram_rejects_y_argument(dataframe):
    with pytest.raises(ValueError, match="только X"):
        create_chart(
            dataframe,
            x="sales",
            y="month",
            chart_type="histogram",
        )


def test_unsupported_chart_type(dataframe):
    with pytest.raises(ValueError, match="Допустимые типы"):
        create_chart(
            dataframe,
            x="month",
            y="sales",
            chart_type="pie",
        )


def test_histogram_rejects_all_missing_values():
    dataframe = pd.DataFrame({
        "sales": pd.Series([None, None], dtype="float64"),
    })

    with pytest.raises(ValueError, match="Нет числовых"):
        create_chart(
            dataframe,
            x="sales",
            chart_type="histogram",
        )