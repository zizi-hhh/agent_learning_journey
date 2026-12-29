import pytest

from chat import estimate_cost, trim_messages


def make_dialog(n):
    """造一个 system + n 轮对话的假历史，不用真的调 API。"""
    msgs = [{"role": "system", "content": "system"}]
    for i in range(1, n + 1):
        msgs.append({"role": "user", "content": f"问题{i}"})
        msgs.append({"role": "assistant", "content": f"回答{i}"})
    return msgs


def test_short_conversation_keeps_everything():
    """没超过上限时，一条都不丢。"""
    msgs = make_dialog(2)
    assert trim_messages(msgs, max_turns=6) == msgs


def test_oldest_turns_are_dropped():
    """8 轮超过上限 6：丢掉最早 2 轮，保留 system 和最近 6 轮。"""
    msgs = make_dialog(8)
    kept = trim_messages(msgs, max_turns=6)

    assert len(kept) == 1 + 6 * 2
    assert kept[0]["role"] == "system"
    assert kept[1] == {"role": "user", "content": "问题3"}
    assert kept[-1] == {"role": "assistant", "content": "回答8"}


def test_pending_question_is_never_dropped():
    """刚输入、还没等到回答的那句提问，必须保留在最后。"""
    msgs = make_dialog(8) + [{"role": "user", "content": "问题9"}]
    kept = trim_messages(msgs, max_turns=6)

    assert kept[-1] == {"role": "user", "content": "问题9"}
    assert kept[1] == {"role": "user", "content": "问题4"}


def test_estimate_cost():
    """100 万输入 + 100 万输出 ≈ 0.3 + 1.2 = 1.5 美元。"""
    usd, cny = estimate_cost(1_000_000, 1_000_000)
    assert usd == pytest.approx(1.50)
    assert cny == pytest.approx(1.50 * 7.1)