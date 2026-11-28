import json

import pandas as pd
import pytest

import agent_tools
from agent_tools import execute_tool


@pytest.fixture
def dataframe():
    return pd.DataFrame({
        "month": ["January", "February", "March", "April"],
        "sales": [100, 200, 300, None],
    })


@pytest.fixture(autouse=True)
def temporary_log(tmp_path, monkeypatch):
    log_path = tmp_path / "tool_calls.jsonl"
    monkeypatch.setattr(agent_tools, "LOG_PATH", log_path)
    return log_path


def test_inspection_tool(dataframe):
    result = execute_tool("inspect_dataset", "{}", dataframe)

    assert result["status"] == "success"
    assert result["data"]["row_count"] == 4
    assert result["data"]["missing_values"]["sales"] == 1


def test_statistics_tool(dataframe):
    result = execute_tool(
        "calculate_statistics",
        '{"column": "sales"}',
        dataframe,
    )

    assert result["status"] == "success"
    assert result["data"]["mean"] == 200.0
    assert result["data"]["median"] == 200.0
    assert result["data"]["count"] == 3
    assert result["data"]["missing"] == 1


@pytest.mark.parametrize(
    "arguments",
    [
        '{"column": "profit"}',
        '{"column": "month"}',
        '{"column": 123}',
        '{"column": "sales", "extra": true}',
    ],
)
def test_invalid_statistics_arguments(dataframe, arguments):
    result = execute_tool(
        "calculate_statistics",
        arguments,
        dataframe,
    )

    assert result["status"] == "error"
    assert result["error"]


def test_unknown_tool(dataframe):
    result = execute_tool("unknown_tool", "{}", dataframe)

    assert result["status"] == "error"
    assert "Неизвестный инструмент" in result["error"]


def test_log_records_success_and_error(dataframe, temporary_log):
    execute_tool("inspect_dataset", "{}", dataframe)
    execute_tool("calculate_statistics", "invalid JSON", dataframe)

    records = [
        json.loads(line)
        for line in temporary_log.read_text(
            encoding="utf-8"
        ).splitlines()
    ]

    assert len(records) == 2

    assert records[0]["tool"] == "inspect_dataset"
    assert records[0]["arguments"] == {}
    assert records[0]["result"]["status"] == "success"

    assert records[1]["tool"] == "calculate_statistics"
    assert records[1]["result"]["status"] == "error"

    assert all(record["timestamp"] for record in records)