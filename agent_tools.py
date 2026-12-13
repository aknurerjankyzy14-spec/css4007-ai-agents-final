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
                "data types, and missing-value counts."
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
                "Missing values are excluded."
            ),
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": (
                            "Exact numeric column name, for example sales."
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
                "Create a line chart, bar chart, or histogram "
                "from the active CSV dataset. "
                "For line and bar charts, X must be unique "
                "and Y must be numeric. "
                "For a histogram, X must be numeric and Y must be null. "
                "Return the saved PNG path, observation counts, "
                "missing-value information, and plotting notes."
            ),
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "chart_type": {
                        "type": "string",
                        "enum": ["line", "bar", "histogram"],
                        "description": "The requested chart type.",
                    },
                    "x": {
                        "type": "string",
                        "description": "Exact column name for X.",
                    },
                    "y": {
                        "type": ["string", "null"],
                        "description": (
                            "Exact numeric column name for Y "
                            "in line or bar charts. "
                            "Use null for a histogram."
                        ),
                    },
                },
                "required": ["chart_type", "x", "y"],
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
            allowed_fields = {"x", "y", "chart_type"}

            if "x" not in arguments:
                raise ValueError("Нужен аргумент x")

            if set(arguments) - allowed_fields:
                raise ValueError(
                    "Допустимые аргументы: x, y, chart_type"
                )

            x = arguments["x"]
            y = arguments.get("y")
            chart_type = arguments.get("chart_type", "line")

            if not isinstance(x, str) or not x.strip():
                raise ValueError(
                    "x должен быть непустой строкой"
                )

            if chart_type not in ("line", "bar", "histogram"):
                raise ValueError(
                    "Допустимые типы: line, bar, histogram"
                )

            if chart_type == "histogram":
                if y is not None:
                    raise ValueError(
                        "Для гистограммы y должен быть null"
                    )

            elif not isinstance(y, str) or not y.strip():
                raise ValueError(
                    "Для line и bar нужен непустой столбец y"
                )

            data = create_chart(
                dataframe,
                x=x,
                y=y,
                chart_type=chart_type,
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