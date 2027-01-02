"""Node `ask_info`: asks for the plate, or extracts it. TODO: placeholder until built in the notebook."""

from langchain_core.messages import AIMessage

from assistant_sinistre_auto.bot.state import State


def ask_info(state: State) -> dict:
    return {"step": "ask_info", "messages": [AIMessage("[ask_info TODO]")]}
