import copy
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from chart_tools import CHART_DIR
from csv_agent import ask_agent
from csv_tools import load_dataset


PROJECT_DIR = Path(__file__).resolve().parent
MAX_FILE_BYTES = 5 * 1024 * 1024

load_dotenv(PROJECT_DIR / ".env")

st.set_page_config(
    page_title="CSV Data Analyst Assistant",
    page_icon="📊",
    layout="wide",
)

st.title("CSV Data Analyst Assistant")
st.write(
    "Загрузи таблицу и задай вопрос. "
    "Помощник объяснит статистику, построит графики "
    "и поможет проверить понимание."
)
st.caption("Erzhan Aknur · CSS 4007 · C Level")


def clear_dataset_state():
    """Удаляет таблицу и разговор из текущего сеанса."""
    for key in ("dataset_id", "dataframe", "history", "conversation"):
        st.session_state.pop(key, None)


def get_created_charts(messages):
    """Получает пути графиков из реальных результатов инструментов."""
    charts = []
    chart_directory = CHART_DIR.resolve()

    for message in messages:
        if message.get("role") != "tool":
            continue

        result = json.loads(message["content"])

        if result.get("status") != "success":
            continue

        data = result.get("data", {})

        if data.get("chart_type") not in ("line", "bar", "histogram"):
            continue

        chart_path = Path(data["path"]).resolve()

        if (
            chart_path.is_relative_to(chart_directory)
            and chart_path.suffix.lower() == ".png"
            and chart_path.is_file()
        ):
            path_text = str(chart_path)

            if path_text not in charts:
                charts.append(path_text)

    return charts


uploaded_file = st.file_uploader(
    "Выбери CSV-файл в кодировке UTF-8, до 5 МБ",
    type=["csv"],
)

if uploaded_file is None:
    clear_dataset_state()
    st.info("Для начала загрузи CSV. Можно выбрать data/test_sales.csv.")
    st.stop()

file_bytes = uploaded_file.getvalue()

if Path(uploaded_file.name).suffix.lower() != ".csv":
    clear_dataset_state()
    st.error("Нужен файл с расширением .csv")
    st.stop()

if len(file_bytes) > MAX_FILE_BYTES:
    clear_dataset_state()
    st.error("Размер файла превышает 5 МБ")
    st.stop()

dataset_id = hashlib.sha256(file_bytes).hexdigest()

if st.session_state.get("dataset_id") != dataset_id:
    clear_dataset_state()

    try:
        with TemporaryDirectory() as directory:
            temporary_path = Path(directory) / "uploaded.csv"
            temporary_path.write_bytes(file_bytes)
            dataframe = load_dataset(temporary_path)

    except (OSError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Не удалось загрузить таблицу: {error}")
        st.stop()

    st.session_state.dataset_id = dataset_id
    st.session_state.dataframe = dataframe
    st.session_state.history = []
    st.session_state.conversation = []

dataframe = st.session_state.dataframe

st.success(
    f"Загружено: {uploaded_file.name}. "
    f"Строк: {len(dataframe)}, "
    f"столбцов: {len(dataframe.columns)}."
)

with st.expander("Предварительный просмотр таблицы"):
    st.dataframe(
        dataframe.head(20),
        use_container_width=True,
    )

with st.expander("Примеры вопросов"):
    st.write(
        "• Какие столбцы есть в таблице и где есть пропуски?\n\n"
        "• Посчитай среднее sales и объясни.\n\n"
        "• Построй столбчатый график sales по month.\n\n"
        "• Построй гистограмму sales."
    )

st.caption(
    "На учебный вопрос отвечай следующим сообщением в чате. "
    "При смене содержимого CSV разговор начинается заново."
)

if st.button("Очистить разговор"):
    st.session_state.history = []
    st.session_state.conversation = []
    st.rerun()

for entry in st.session_state.conversation:
    with st.chat_message(entry["role"]):
        st.markdown(entry["content"])

        for chart_path in entry.get("charts", []):
            if Path(chart_path).is_file():
                st.image(chart_path)
            else:
                st.warning("Файл ранее созданного графика недоступен.")

api_key = os.getenv("OPENAI_API_KEY", "").strip()
model = os.getenv("MODEL_NAME", "gpt-4.1-mini").strip()

if not api_key or not model:
    st.warning("Укажи OPENAI_API_KEY и MODEL_NAME в локальном .env.")

question = st.chat_input(
    "Задай вопрос или ответь на учебное задание",
    max_chars=4000,
    disabled=not api_key or not model,
)

if question:
    working_history = copy.deepcopy(st.session_state.history)
    previous_length = len(working_history)

    try:
        with st.spinner("Помощник обрабатывает запрос…"):
            with OpenAI(
                api_key=api_key,
                timeout=60.0,
                max_retries=0,
            ) as client:
                answer = ask_agent(
                    client,
                    model,
                    dataframe,
                    question,
                    messages=working_history,
                )

            charts = get_created_charts(
                working_history[previous_length:]
            )

    except OpenAIError as error:
        st.error(
            f"Ошибка API: {type(error).__name__}. "
            "Проверь подключение и настройки доступа."
        )

    except (OSError, ValueError, TypeError, KeyError) as error:
        st.error(f"Не удалось обработать запрос: {error}")

    else:
        st.session_state.history = working_history

        st.session_state.conversation.extend([
            {
                "role": "user",
                "content": question,
            },
            {
                "role": "assistant",
                "content": answer,
                "charts": charts,
            },
        ])

        st.rerun()