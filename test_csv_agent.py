from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest

import agent_tools
from csv_agent import ask_agent, MAX_MODEL_CALLS


@pytest.fixture
def dataframe():
    return pd.DataFrame({
        "sales": [100, 200, 300, None],
    })


@pytest.fixture(autouse=True)
def temporary_log(tmp_path, monkeypatch):
    monkeypatch.setattr(
        agent_tools,
        "LOG_PATH",
        tmp_path / "tool_calls.jsonl",
    )


def make_response(text=None, column=None):
    tool_calls = []

    if column is not None:
        arguments = '{"column": "' + column + '"}'

        tool_data = {
            "id": "call_test",
            "type": "function",
            "function": {
                "name": "calculate_statistics",
                "arguments": arguments,
            },
        }

        tool_call = SimpleNamespace(
            id="call_test",
            function=SimpleNamespace(
                name="calculate_statistics",
                arguments=arguments,
            ),
            model_dump=lambda **kwargs: tool_data,
        )

        tool_calls.append(tool_call)

    message = SimpleNamespace(
        content=text,
        tool_calls=tool_calls,
    )

    return SimpleNamespace(
        choices=[SimpleNamespace(message=message)],
    )


def make_client(responses):
    client = Mock()
    client.chat.completions.create.side_effect = responses
    return client


def test_direct_answer_without_tools(dataframe):
    client = make_client([
        make_response(text="Медиана — центральное значение."),
    ])
    history = []

    answer = ask_agent(
        client,
        "test-model",
        dataframe,
        "Что такое медиана?",
        messages=history,
    )

    assert answer == "Медиана — центральное значение."
    assert client.chat.completions.create.call_count == 1
    assert not any(
        message["role"] == "tool"
        for message in history
    )


def test_tool_result_returns_to_model(dataframe):
    client = make_client([
        make_response(column="sales"),
        make_response(text="Среднее равно 200."),
    ])
    history = []

    answer = ask_agent(
        client,
        "test-model",
        dataframe,
        "Посчитай среднее sales.",
        messages=history,
    )

    tool_message = next(
        message
        for message in history
        if message["role"] == "tool"
    )

    import json

    result = json.loads(tool_message["content"])

    assert result["status"] == "success"
    assert result["data"]["mean"] == 200.0
    assert tool_message["tool_call_id"] == "call_test"
    assert client.chat.completions.create.call_count == 2
    assert answer == "Среднее равно 200."


def test_tool_error_returns_to_model(dataframe):
    client = make_client([
        make_response(column="profit"),
        make_response(text="Столбец profit отсутствует."),
    ])
    history = []

    answer = ask_agent(
        client,
        "test-model",
        dataframe,
        "Посчитай среднее profit.",
        messages=history,
    )

    import json

    tool_message = next(
        message
        for message in history
        if message["role"] == "tool"
    )
    result = json.loads(tool_message["content"])

    assert result["status"] == "error"
    assert "не найден" in result["error"]
    assert answer == "Столбец profit отсутствует."


def test_history_preserves_learning_dialogue(dataframe):
    explanation = "Использованы 3 значения. Почему делим на 3?"
    feedback = "Верно: одна ячейка пропущена."

    client = make_client([
        make_response(text=explanation),
        make_response(text=feedback),
    ])
    history = []

    ask_agent(
        client,
        "test-model",
        dataframe,
        "Объясни расчёт.",
        messages=history,
    )

    answer = ask_agent(
        client,
        "test-model",
        dataframe,
        "Потому что одна ячейка пустая.",
        messages=history,
    )

    assert [message["role"] for message in history] == [
        "system",
        "user",
        "assistant",
        "user",
        "assistant",
    ]
    assert history[2]["content"] == explanation
    assert history[3]["content"] == (
        "Потому что одна ячейка пустая."
    )
    assert answer == feedback

    sent_history = (
        client.chat.completions.create.call_args.kwargs["messages"]
    )
    assert sent_history is history


def test_last_model_call_disables_tools(dataframe):
    responses = [
        make_response(column="sales")
        for _ in range(MAX_MODEL_CALLS - 1)
    ]
    responses.append(
        make_response(text="Среднее равно 200.")
    )

    client = make_client(responses)

    answer = ask_agent(
        client,
        "test-model",
        dataframe,
        "Посчитай среднее sales.",
    )

    calls = client.chat.completions.create.call_args_list

    assert len(calls) == MAX_MODEL_CALLS
    assert calls[-1].kwargs["tool_choice"] == "none"
    assert answer == "Среднее равно 200."