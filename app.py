import copy
import hashlib
import json
import os
from html import escape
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
st.set_page_config(page_title="CSV Assistant", page_icon="📊", layout="wide")

# Only dataset-related state is cleared when the file changes.
# The theme has its own key and survives uploads and chat resets.
heading, theme_switch = st.columns([4, 1], vertical_alignment="center")
with theme_switch:
    night = st.toggle("🌙 Ночная тема", key="night_theme")

palette = (
    dict(bg="#181b1e", panel="#22262a", surface="#2c3137", text="#f2f4ed",
         muted="#a8b0a8", border="#3c4445", accent="#b5e46b", soft="#303b27", on_accent="#19230c")
    if night else
    dict(bg="#f5f3fc", panel="#ffffff", surface="#f6f3ff", text="#252139",
         muted="#78718d", border="#e5def5", accent="#805bce", soft="#eee7ff", on_accent="#ffffff")
)

css = """
<style>
.stApp, [data-testid="stHeader"] {background: var(--bg); color: var(--text);}
.block-container {max-width: 1440px; padding-top: 5.5rem; padding-bottom: 2rem;}
h1,h2,h3,h4,h5,h6,p,label,li,[data-testid="stMarkdownContainer"] {color: var(--text);}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {color: var(--muted);}
.brand {display:flex; gap:12px; align-items:center; padding:4px 0 18px;}
.brand-mark {background:var(--accent); color:var(--on-accent); padding:8px 11px;
    border-radius:12px; font-size:23px; font-weight:700;}
.brand-title {font-size:23px; font-weight:700; letter-spacing:-.6px;}
.brand-sub {font-size:12px; color:var(--muted); margin-top:2px;}
.st-key-data_panel, .st-key-chat_panel {background:var(--panel); border:1px solid var(--border);
    border-radius:20px; padding:20px;}
[data-testid="stMetric"] {background:var(--soft); padding:12px; border-radius:12px;}
[data-testid="stMetricValue"] {color:var(--text); font-size:25px;}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {color:var(--muted); font-size:12px;}
[data-testid="stFileUploaderDropzone"] {background:var(--surface); border:1px dashed var(--border); border-radius:12px;}
[data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploaderFile"] * {color:var(--text);}
[data-testid="stChatMessage"] {background:var(--surface); border-radius:14px; padding:16px;
    border:1px solid var(--border); margin-bottom:12px;}
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li {line-height:1.65;}
[data-testid="stChatInput"] {background:var(--surface); border:1px solid var(--border); border-radius:13px;}
[data-testid="stChatInput"] textarea {background:var(--surface); color:var(--text); caret-color:var(--accent);}
[data-testid="stChatInput"] textarea::placeholder {color:var(--muted);}
[data-testid="stChatInputSubmitButton"] {color:var(--accent);}
.stButton > button, .stDownloadButton > button {
    background:var(--surface); color:var(--text); border:1px solid var(--border); border-radius:10px;}
.stButton > button p, .stDownloadButton > button p {color:var(--text);}
.stButton > button:hover, .stDownloadButton > button:hover {border-color:var(--accent); background:var(--soft);}
[data-baseweb="select"] > div {background:var(--surface); border-color:var(--border); color:var(--text);}
[data-baseweb="select"] input {color:var(--text);}
[data-baseweb="popover"] *, [data-baseweb="menu"] {background:var(--panel); color:var(--text);}
[data-testid="stExpander"] {border-color:var(--border); border-radius:12px; background:var(--panel);}
[data-testid="stExpander"] summary {color:var(--muted);}
[data-testid="stToggle"] p {color:var(--text);}
[data-testid="stToggle"] input:checked + div {background:var(--accent);}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:var(--border);}
.empty {padding:30px 14px; text-align:center;}
.empty-symbol {color:var(--accent); font-size:42px; margin-bottom:10px;}
.empty-title {color:var(--text); font-size:20px; font-weight:600;}
.empty-copy {color:var(--muted); font-size:14px; line-height:1.7; max-width:380px; margin:10px auto;}
.file-pill {border:1px solid var(--border); border-radius:12px; padding:12px 14px;
    color:var(--text); background:var(--surface); margin-bottom:14px; overflow-wrap:anywhere;}
.file-pill span {color:var(--accent); float:right;}
hr {border-color:var(--border);}
@media(max-width:700px) {.block-container {padding:5.5rem 1rem 2rem;} .brand-title {font-size:19px;}
    .st-key-data_panel,.st-key-chat_panel {padding:14px;} }
</style>
"""
variables = ":root {" + "".join(f"--{key.replace('_', '-')}: {value};" for key,value in palette.items()) + "}"
st.markdown(css.replace("<style>", "<style>" + variables), unsafe_allow_html=True)
with heading:
    st.markdown(
        '<div class="brand"><div class="brand-mark">▥</div><div>'
        '<div class="brand-title">CSV Assistant</div>'
        '<div class="brand-sub">Таблицы. Графики. Понятные ответы.</div></div></div>',
        unsafe_allow_html=True,
    )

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
            and str(chart_path) not in charts
        ):
            charts.append(str(chart_path))
    return charts


api_key = os.getenv("OPENAI_API_KEY", "").strip()
model = os.getenv("MODEL_NAME", "gpt-4.1-mini").strip()
configured = bool(api_key and model)
left, right = st.columns([1, 1.15], gap="large")

with left:
    with st.container(key="data_panel"):
        st.markdown("#### Твоя таблица")
        uploaded_file = st.file_uploader(
            "Загрузить CSV", type=["csv"], key="csv_upload", max_upload_size=5,
            help="UTF-8, разделитель — запятая. До 5 МБ и 50 000 строк.",
            label_visibility="collapsed",
        )
        st.caption("CSV · UTF-8 · до 5 МБ")

        dataframe = None
        if uploaded_file is None:
            clear_dataset_state()
        else:
            file_bytes = uploaded_file.getvalue()
            if Path(uploaded_file.name).suffix.lower() != ".csv":
                clear_dataset_state()
                st.error("Нужен файл с расширением .csv")
            elif len(file_bytes) > MAX_FILE_BYTES:
                clear_dataset_state()
                st.error("Размер файла превышает 5 МБ")
            else:
                dataset_id = hashlib.sha256(file_bytes).hexdigest()
                if st.session_state.get("dataset_id") != dataset_id:
                    clear_dataset_state()
                    try:
                        with TemporaryDirectory() as directory:
                            temporary_path = Path(directory) / "uploaded.csv"
                            temporary_path.write_bytes(file_bytes)
                            loaded = load_dataset(temporary_path)
                    except (OSError, ValueError, pd.errors.ParserError) as error:
                        st.error(f"Не удалось загрузить таблицу: {error}")
                    else:
                        st.session_state.dataset_id = dataset_id
                        st.session_state.dataframe = loaded
                        st.session_state.history = []
                        st.session_state.conversation = []
                dataframe = st.session_state.get("dataframe")

        if dataframe is None:
            st.markdown(
                '<div class="empty"><div class="empty-symbol">▦</div>'
                '<div class="empty-title">Начнём с таблицы</div>'
                '<div class="empty-copy">Загрузи CSV. Здесь появятся данные, '
                'показатели качества и созданные графики.</div></div>',
                unsafe_allow_html=True,
            )
            sample_path = PROJECT_DIR / "data" / "test_sales.csv"
            if sample_path.is_file():
                st.download_button("Скачать пример CSV", sample_path.read_bytes(),
                                   file_name="test_sales.csv", mime="text/csv", width="stretch")
        else:
            st.markdown(
                f'<div class="file-pill">▤ &nbsp; {escape(uploaded_file.name)}'
                '<span>✓ Загружен</span></div>', unsafe_allow_html=True,
            )
            rows, columns, missing = st.columns(3)
            rows.metric("Строки", len(dataframe))
            columns.metric("Столбцы", len(dataframe.columns))
            missing.metric("Пропуски", int(dataframe.isna().sum().sum()))
            st.markdown("##### Данные")
            # A Styler keeps table cells legible in either theme.
            styled = dataframe.head(20).style.set_properties(**{
                "background-color": palette["panel"], "color": palette["text"],
            })
            st.dataframe(styled, hide_index=True, width="stretch", height=230)
            with st.expander("Пропуски по столбцам"):
                missing_table = dataframe.isna().sum().rename("Пропуски").rename_axis("Столбец").reset_index()
                st.dataframe(missing_table.style.set_properties(**{
                    "background-color": palette["panel"], "color": palette["text"],
                }), hide_index=True, width="stretch")

            saved_charts = []
            for entry in st.session_state.conversation:
                for chart in entry.get("charts", []):
                    if chart not in saved_charts:
                        saved_charts.append(chart)
            if saved_charts:
                st.markdown("##### Графики")
                for index, chart in enumerate(reversed(saved_charts)):
                    path = Path(chart)
                    try:
                        if not path.is_file():
                            st.warning("Файл ранее созданного графика недоступен.")
                            continue
                        with st.container(border=True):
                            st.image(str(path), width="stretch")
                            st.download_button("Скачать PNG ↓", path.read_bytes(),
                                               file_name=path.name, mime="image/png",
                                               key=f"chart_download_{index}")
                    except OSError:
                        st.warning("Не удалось открыть файл графика.")
            else:
                st.caption("Графики появятся здесь по твоему запросу.")

with right:
    with st.container(key="chat_panel"):
        title, reset = st.columns([3, 1])
        title.markdown("#### Разговор с данными")
        if reset.button("Сбросить", disabled=dataframe is None):
            st.session_state.history = []
            st.session_state.conversation = []
            st.rerun()
        quick_question = None
        if dataframe is not None:
            numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
            with st.expander("Быстрые запросы"):
                if st.button("Обзор таблицы", disabled=not configured, width="stretch"):
                    quick_question = "Какие столбцы есть в таблице и где есть пропуски?"
                if numeric_columns:
                    selected = st.selectbox("Числовой столбец", numeric_columns)
                    quoted = json.dumps(selected, ensure_ascii=False)
                    a, b = st.columns(2)
                    if a.button("Среднее и медиана", disabled=not configured, width="stretch"):
                        quick_question = f"Посчитай среднее и медиану столбца {quoted} и объясни результат."
                    if b.button("Гистограмма", disabled=not configured, width="stretch"):
                        quick_question = f"Построй гистограмму столбца {quoted} и объясни оси и пропуски."

        with st.container(height=460, border=False):
            if not st.session_state.get("conversation"):
                st.markdown(
                    '<div class="empty"><div class="empty-symbol">✧</div>'
                    '<div class="empty-title">Что говорят твои данные?</div>'
                    '<div class="empty-copy">Спроси о среднем, найди пропуски '
                    'или попроси построить график. Я объясню результат шаг за шагом.</div></div>',
                    unsafe_allow_html=True,
                )
            for entry in st.session_state.get("conversation", []):
                with st.chat_message(entry["role"]):
                    st.markdown(entry["content"])
                    if entry.get("charts"):
                        st.caption("← Созданные графики находятся в панели данных.")

        typed_question = st.chat_input(
            "Спроси о данных…", max_chars=4000,
            disabled=dataframe is None or not configured,
        )
        st.caption("Учебный вопрос можно пропустить или сразу задать новый.")
        if not configured:
            st.warning("Укажи OPENAI_API_KEY и MODEL_NAME в локальном .env.")
        question = typed_question or quick_question
        if question and dataframe is not None:
            working_history = copy.deepcopy(st.session_state.history)
            previous_length = len(working_history)
            try:
                with st.spinner("Готовлю ответ…"):
                    with OpenAI(api_key=api_key, timeout=60.0, max_retries=0) as client:
                        answer = ask_agent(client, model, dataframe, question, messages=working_history)
                    charts = get_created_charts(working_history[previous_length:])
            except OpenAIError as error:
                st.error(f"Ошибка API: {type(error).__name__}. Проверь подключение и настройки доступа.")
            except (OSError, ValueError, TypeError, KeyError) as error:
                st.error(f"Не удалось обработать запрос: {error}")
            else:
                st.session_state.history = working_history
                st.session_state.conversation.extend([
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": answer, "charts": charts},
                ])
                st.rerun()

with st.expander("Как пользоваться"):
    st.write("Загрузи CSV, затем задай вопрос в чате. На учебный вопрос отвечай следующим сообщением. "
             "При смене содержимого CSV разговор начинается заново. Переключение темы сохраняет данные и переписку.")
st.caption("Erzhan Aknur · CSS 4007 · C Level")
