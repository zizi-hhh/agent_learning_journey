import json

import pytest

from structured_answer import ask_structured, parse_answer

GOOD = json.dumps(
    {
        "title": "Python 列表是什么",
        "summary": "列表是 Python 里有序、可修改的序列，可以装多种类型的数据。",
        "points": ["用方括号创建，元素用逗号分隔", "支持下标访问和切片", "可以增加、删除、修改元素"],
    },
    ensure_ascii=False,
)


class FakeMessage:
    def __init__(self, content):
        self.content = content


class FakeChoice:
    def __init__(self, content):
        self.message = FakeMessage(content)


class FakeResponse:
    def __init__(self, content):
        self.choices = [FakeChoice(content)]


class FakeCompletions:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return FakeResponse(self.replies.pop(0))


class FakeClient:
    def __init__(self, replies):
        self.chat = type("Chat", (), {})()
        self.chat.completions = FakeCompletions(replies)


def test_valid_answer_passes():
    data, error = parse_answer(GOOD)
    assert error is None
    assert data["title"] == "Python 列表是什么"
    assert len(data["points"]) == 3


def test_invalid_json_is_rejected():
    data, error = parse_answer("好的，这是回答：{title: 列表}")
    assert data is None
    assert error == "输出不是合法的 JSON"


@pytest.mark.parametrize(
    "bad",
    [
        '{"title": "x", "summary": "y", "points": ["只有", "两个"]}',
        '{"title": "x", "summary": "y", "points": ["1", "2", "3", "4"]}',
        '{"title": "", "summary": "y", "points": ["1", "2", "3"]}',
        '{"title": "x", "summary": "y"}',
    ],
)
def test_wrong_schema_is_rejected(bad):
    data, error = parse_answer(bad)
    assert data is None
    assert error  # 必须给出具体的不合格原因


def test_retry_until_format_is_valid():
    fake = FakeClient(
        [
            "这不是 JSON",
            '{"title": "x", "summary": "y", "points": ["1", "2"]}',
            GOOD,
        ]
    )
    data, attempts = ask_structured(fake, "什么是列表？")

    assert attempts == 3
    assert data["title"] == "Python 列表是什么"
    assert len(fake.chat.completions.calls) == 3

    first_call = fake.chat.completions.calls[0]
    assert first_call["response_format"] == {"type": "json_object"}
    assert first_call["extra_body"] == {"thinking": {"type": "disabled"}}

    second_call = fake.chat.completions.calls[1]
    assert "不合格" in second_call["messages"][-1]["content"]


def test_gives_up_after_max_attempts():
    fake = FakeClient(["坏", "还是坏", "依然坏"])
    with pytest.raises(RuntimeError):
        ask_structured(fake, "什么是列表？", max_attempts=3)
    assert len(fake.chat.completions.calls) == 3