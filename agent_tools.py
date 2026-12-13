import json
from datetime import datetime, timezone
from pathlib import Path

from chart_tools import create_chart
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
    {
        "type": "function",
        "function": {
            "name": "create_chart",
            "description": (
                "Create a line chart from two columns in the active CSV. "
                "Use this tool when the user requests a line chart. "
                "X values must be unique. Y must be numeric. "
                "Rows follow CSV order with equally spaced X positions. "
                "Missing Y values remain gaps. "
                "Return the saved PNG path and data-quality information."
            ),
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {
                        "type": "string",
                        "description": (
                            "Exact column name for the X axis."
                        ),
                    },
                    "y": {
                        "type": "string",
                        "description": (
                            "Exact numeric column name for the Y axis."
                        ),
                    },
                },
                "required": ["x", "y"],
                "additionalProperties": False,
            },
        },
    },
]


def execute_tool(name, arguments_json, dataframe):
    """Проверяет аргументы, выполняет инструмент и пишет журнал."""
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

        elif name == "create_chart":
            if set(arguments) != {"x", "y"}:
                raise ValueError(
                    "Нужны только два аргумента: x и y"
                )

            for field in ("x", "y"):
                if (
                    not isinstance(arguments[field], str)
                    or not arguments[field].strip()
                ):
                    raise ValueError(
                        f"{field} должен быть непустой строкой"
                    )

            data = create_chart(
                dataframe,
                x=arguments["x"],
                y=arguments["y"],
            )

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

    except OSError:
        result = {
            "status": "error",
            "error": (
                "Не удалось выполнить файловую операцию инструмента. "
                "Проверь права доступа и свободное место на диске."
            ),
        }

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": name,
        "arguments": arguments,
        "result": result,
    }

    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

        with LOG_PATH.open("a", encoding="utf-8") as file:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    except OSError:
        warning = (
            "Не удалось сохранить запись в журнал. "
            "Результат инструмента доступен, "
            "но этот вызов не записан."
        )
        result["logging_warning"] = warning
        print("Предупреждение:", warning)

    return result