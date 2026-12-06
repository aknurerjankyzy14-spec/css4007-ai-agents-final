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


def create_chart(dataframe, x, y):
    """Создаёт линейный график в порядке строк таблицы."""
    for column in (x, y):
        if not isinstance(column, str) or not column.strip():
            raise ValueError("Название столбца должно быть строкой")

        if column not in dataframe.columns:
            raise ValueError(f"Столбец '{column}' не найден")

    if x == y:
        raise ValueError("Выбери разные столбцы для X и Y")

    if not pd.api.types.is_numeric_dtype(dataframe[y]):
        raise ValueError(f"Столбец '{y}' должен быть числовым")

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

    if valid_values.isin([float("inf"), float("-inf")]).any():
        raise ValueError("График не поддерживает бесконечные значения")

    labels = plot_data[x].astype(str).tolist()
    positions = list(range(len(plot_data)))

    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / f"line_{uuid4().hex}.png"

    figure, axis = plt.subplots(figsize=(9, 5))

    try:
        axis.plot(
            positions,
            plot_data[y].to_numpy(dtype=float, na_value=float("nan")),
            marker="o",
            color="#2563EB",
        )

        axis.set_xticks(positions)
        axis.set_xticklabels(labels, rotation=45, ha="right")

        missing_mask = plot_data[y].isna()

        for position, is_missing in enumerate(missing_mask):
            if is_missing:
                axis.text(
                    position,
                    0.03,
                    "Missing",
                    transform=axis.get_xaxis_transform(),
                    ha="center",
                    color="#B91C1C",
                )

        axis.set_title(f"{y} by {x}")
        axis.set_xlabel(x)
        axis.set_ylabel(y)
        axis.grid(axis="y", alpha=0.3)

        figure.tight_layout()
        figure.savefig(path, dpi=150)

    finally:
        plt.close(figure)

    return {
        "chart_type": "line",
        "path": str(path),
        "x": x,
        "y": y,
        "total_rows": len(dataframe),
        "plotted_values": int(valid_values.count()),
        "missing_y": int(plot_data[y].isna().sum()),
        "excluded_missing_x": int(dataframe[x].isna().sum()),
        "order": "Original CSV row order",
        "minimum": float(valid_values.min()),
        "maximum": float(valid_values.max()),
        "note": (
            "Missing Y values remain gaps and are marked Missing. "
            "X positions follow CSV row order with equal spacing."
        ),
    }


def main():
    from csv_tools import load_dataset

    project_dir = Path(__file__).resolve().parent

    dataframe = load_dataset(
        project_dir / "data" / "test_sales.csv"
    )

    result = create_chart(
        dataframe,
        x="month",
        y="sales",
    )

    print("График сохранён:")
    print(result["path"])
    print("Показано значений:", result["plotted_values"])
    print("Пропусков Y:", result["missing_y"])


if __name__ == "__main__":
    main()