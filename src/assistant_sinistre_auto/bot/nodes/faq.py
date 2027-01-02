"""Node `faq` (LLM): answers from the FAQ document. TODO: placeholder until built in the notebook."""

from langchain_core.messages import AIMessage

from assistant_sinistre_auto.bot.state import State


def faq(state: State) -> dict:
    return {"step": "faq", "messages": [AIMessage("[faq TODO]")]}
