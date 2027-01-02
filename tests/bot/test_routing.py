"""Routing tests: pure Python, no LLM, no Redis."""

import pytest
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END

from assistant_sinistre_auto.bot import graph as graph_module
from assistant_sinistre_auto.bot.graph import ENTRY_NODES, build_graph, route_entry
from assistant_sinistre_auto.bot.nodes.greeting import route_greeting


def test_route_entry_defaults_to_greeting() -> None:
    assert route_entry({}) == "greeting"


@pytest.mark.parametrize("step", ENTRY_NODES)
def test_route_entry_follows_step(step: str) -> None:
    assert route_entry({"step": step}) == step


@pytest.mark.parametrize(
    ("intent", "expected"),
    [("faq", "faq"), ("accident", "ask_info"), ("unclear", END)],
)
def test_route_greeting(intent: str, expected: str) -> None:
    assert route_greeting({"intent": intent}) == expected


def test_graph_compiles() -> None:
    build_graph(InMemorySaver())


def test_second_turn_skips_greeting(monkeypatch: pytest.MonkeyPatch) -> None:
    """Turn 1 sets step=ask_info; turn 2 must go straight to ask_info."""
    calls: list[str] = []

    def fake_greeting(state: dict) -> dict:
        calls.append("greeting")
        return {"intent": "accident", "step": "greeting"}

    monkeypatch.setattr(graph_module, "greeting", fake_greeting)
    app = build_graph(InMemorySaver())
    cfg = {"configurable": {"thread_id": "t1"}}

    app.invoke({"messages": [HumanMessage("j'ai eu un accident")]}, cfg)
    out = app.invoke({"messages": [HumanMessage("12345-A-6")]}, cfg)

    assert calls == ["greeting"]
    assert out["step"] == "ask_info"
