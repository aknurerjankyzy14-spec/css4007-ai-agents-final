import json
from datetime import datetime, timezone
from pathlib import Path

from csv_tools import inspect_dataset, calculate_statistics

LOG_PATH = (
        Path(__file__).resolve().parent
        / "outputs"
        / "tool_calls.jsonl"
)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "inspect_dataset",
            "description": (
                "Inspect the active CSV dataset. "
                "Return row and column counts, column names, "
                "data types, and missing-value counts. "
                "Use this tool to check available columns "
                "and data quality."
            ),
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_statistics",
            "description": (
                "Calculate descriptive statistics for one numeric "
                "column in the active CSV dataset. "
                "Return total rows, valid count, missing count, "
                "mean, median, minimum, maximum, and sum. "
                "Missing values are excluded from calculations."
            ),
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": (
                            "The exact name of the numeric column "
                            "to analyse, for example sales."
                        ),
                    },
                },
                "required": ["column"],
                "additionalProperties": False,
            },
        },
    },
]
def execute_tool(name, arguments_json, dataframe):
    """Проверяет аргументы и выполняет выбранный инструмент."""
    arguments = None

    try:
        if not isinstance(arguments_json, str):
            raise ValueError("Аргументы должны быть строкой JSON")

        arguments = json.loads(arguments_json)

        if not isinstance(arguments, dict):
            raise ValueError("Аргументы должны быть объектом JSON")

        if name == "inspect_dataset":
            if arguments:
                raise ValueError(
                    "inspect_dataset не принимает аргументы"
                )

            data = inspect_dataset(dataframe)

        elif name == "calculate_statistics":
            if set(arguments) != {"column"}:
                raise ValueError(
                    "Нужен только один аргумент: column"
                )

            column = arguments["column"]

            if not isinstance(column, str) or not column.strip():
                raise ValueError(
                    "column должен быть непустой строкой"
                )

            data = calculate_statistics(dataframe, column)

        else:
            raise ValueError(f"Неизвестный инструмент: {name}")

        result = {
            "status": "success",
            "data": data,
        }

    except (ValueError, TypeError, KeyError) as error:
        result = {
            "status": "error",
            "error": str(error),
        }

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": name,
        "arguments": arguments,
        "result": result,
    }

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with LOG_PATH.open("a", encoding="utf-8") as file:
        file.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )

    return result