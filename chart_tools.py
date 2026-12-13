from pathlib import Path
from uuid import uuid4

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


CHART_DIR = (
    Path(__file__).resolve().parent
    / "outputs"
    / "charts"
)


def create_chart(dataframe, x, y=None, chart_type="line"):
    """Создаёт линейный, столбчатый график или гистограмму."""
    if chart_type not in ("line", "bar", "histogram"):
        raise ValueError(
            "Допустимые типы: line, bar, histogram"
        )

    if not isinstance(x, str) or not x.strip():
        raise ValueError("Название столбца X должно быть строкой")

    if x not in dataframe.columns:
        raise ValueError(f"Столбец '{x}' не найден")

    if chart_type == "histogram":
        if y is not None:
            raise ValueError(
                "Для гистограммы нужен только X, а Y должен быть None"
            )

        if not pd.api.types.is_numeric_dtype(dataframe[x]):
            raise ValueError(
                f"Столбец '{x}' должен быть числовым"
            )

        valid_values = dataframe[x].dropna()

        if valid_values.empty:
            raise ValueError("Нет числовых значений для графика")

        plot_data = None
        excluded_missing_x = int(dataframe[x].isna().sum())
        missing_y = 0

        title = f"Distribution of {x}"
        y_label = "Frequency"
        order = "Numeric intervals"

        note = (
            "The histogram groups observed X values into intervals. "
            "Bar heights show observation counts. "
            "Missing X values are excluded."
        )

    else:
        if not isinstance(y, str) or not y.strip():
            raise ValueError(
                "Название столбца Y должно быть строкой"
            )

        if y not in dataframe.columns:
            raise ValueError(f"Столбец '{y}' не найден")

        if x == y:
            raise ValueError(
                "Выбери разные столбцы для X и Y"
            )

        if not pd.api.types.is_numeric_dtype(dataframe[y]):
            raise ValueError(
                f"Столбец '{y}' должен быть числовым"
            )

        plot_data = dataframe.loc[
            dataframe[x].notna(),
            [x, y],
        ].copy()

        if plot_data.empty:
            raise ValueError("Нет значений для оси X")

        if plot_data[x].duplicated().any():
            raise ValueError(
                "Значения X повторяются. "
                "Сначала нужно выбрать способ агрегирования."
            )

        valid_values = plot_data[y].dropna()

        if valid_values.empty:
            raise ValueError("Нет числовых значений для графика")

        excluded_missing_x = int(dataframe[x].isna().sum())
        missing_y = int(plot_data[y].isna().sum())

        title = f"{y} by {x}"
        y_label = y
        order = "Original CSV row order"

        note = (
            "Missing Y values are marked Missing and are not zero. "
            "X positions follow CSV row order with equal spacing."
        )

    if valid_values.isin(
        [float("inf"), float("-inf")]
    ).any():
        raise ValueError(
            "График не поддерживает бесконечные значения"
        )

    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / f"{chart_type}_{uuid4().hex}.png"

    figure, axis = plt.subplots(figsize=(9, 5))

    try:
        if chart_type == "histogram":
            axis.hist(
                valid_values.to_numpy(dtype=float),
                bins="auto",
                color="#2563EB",
                edgecolor="white",
            )

        else:
            labels = plot_data[x].astype(str).tolist()
            positions = list(range(len(plot_data)))
            numeric_y = plot_data[y].to_numpy(
                dtype=float,
                na_value=float("nan"),
            )

            if chart_type == "line":
                axis.plot(
                    positions,
                    numeric_y,
                    marker="o",
                    color="#2563EB",
                )

            else:
                observed_positions = [
                    position
                    for position, value in enumerate(numeric_y)
                    if not pd.isna(value)
                ]

                observed_values = [
                    value
                    for value in numeric_y
                    if not pd.isna(value)
                ]

                axis.bar(
                    observed_positions,
                    observed_values,
                    color="#2563EB",
                )

                axis.set_ylim(
                    bottom=min(0.0, float(valid_values.min())),
                    top=max(0.0, float(valid_values.max())) + 1,
                )

            axis.set_xticks(positions)
            axis.set_xticklabels(
                labels,
                rotation=45,
                ha="right",
            )

            for position, is_missing in enumerate(
                plot_data[y].isna()
            ):
                if is_missing:
                    axis.text(
                        position,
                        0.03,
                        "Missing",
                        transform=axis.get_xaxis_transform(),
                        ha="center",
                        color="#B91C1C",
                    )

        axis.set_title(title)
        axis.set_xlabel(x)
        axis.set_ylabel(y_label)
        axis.grid(axis="y", alpha=0.3)
        axis.set_axisbelow(True)

        figure.tight_layout()
        figure.savefig(path, dpi=150)

    finally:
        plt.close(figure)

    return {
        "chart_type": chart_type,
        "path": str(path),
        "x": x,
        "y": y,
        "total_rows": len(dataframe),
        "plotted_values": int(valid_values.count()),
        "missing_y": missing_y,
        "excluded_missing_x": excluded_missing_x,
        "order": order,
        "minimum": float(valid_values.min()),
        "maximum": float(valid_values.max()),
        "note": note,
    }


def main():
    from csv_tools import load_dataset

    project_dir = Path(__file__).resolve().parent

    dataframe = load_dataset(
        project_dir / "data" / "test_sales.csv"
    )

    examples = [
        {
            "x": "month",
            "y": "sales",
            "chart_type": "line",
        },
        {
            "x": "month",
            "y": "sales",
            "chart_type": "bar",
        },
        {
            "x": "sales",
            "chart_type": "histogram",
        },
    ]

    for arguments in examples:
        result = create_chart(dataframe, **arguments)

        print("\nТип:", result["chart_type"])
        print("Файл:", result["path"])
        print("Использовано значений:", result["plotted_values"])
        print("Пропусков Y:", result["missing_y"])
        print("Исключено пропусков X:", result["excluded_missing_x"])


if __name__ == "__main__":
    main()