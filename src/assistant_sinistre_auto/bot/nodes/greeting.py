"""Node `greeting` (LLM): greets, classifies the intent, writes one transition sentence."""

from typing import Literal

from langchain_core.messages import AIMessage, SystemMessage
from langgraph.graph import END
from pydantic import BaseModel

from assistant_sinistre_auto.bot.state import State
from assistant_sinistre_auto.llm import get_llm


class GreetingOut(BaseModel):
    intent: Literal["faq", "accident", "unclear"]
    reply: str  # one transition sentence, or a welcome question if unclear


PROMPT = """You are the phone assistant of Atlas assurance, a Moroccan car insurer.
Your ONLY job: greet the caller, classify their intent, and write ONE short transition sentence.
Other assistants handle everything after you, so:
- NEVER answer questions, explain terms or give advice.
- NEVER ask for any information (plate, name, phone, location, policy number...).

Intents:
- accident: they report or just had a car accident / sinistre
- faq: a general question about insurance, coverage, procedures
- unclear: anything else, or just a greeting

`reply`: one sentence, in the caller's language (French, Arabic or Darija):
- faq → acknowledge only. Ex: "Bien sûr, je vais répondre à votre question."
- accident → empathy + say you'll go through it together.
  Ex: "Je suis désolé pour cet accident, on va voir ça ensemble."
- unclear → welcome + ask how you can help. Ex: "Bonjour, comment puis-je vous aider ?"

Bad replies (never do this):
- "La franchise est la partie des frais qui reste à votre charge..."  (answers the question)
- "Quel est le numéro de plaque ?"  (asks for information)
"""


def greeting(state: State) -> dict:
    out = (
        get_llm()
        .with_structured_output(GreetingOut)
        .invoke([SystemMessage(PROMPT), *state["messages"]])
    )
    return {
        "intent": out.intent,
        "step": "greeting",  # if unclear we END here; faq/ask_info overwrite it in the same turn
        "messages": [AIMessage(out.reply)],
    }


def route_greeting(state: State) -> str:
    """faq and accident continue in the same turn; unclear waits for the user."""
    return {"faq": "faq", "accident": "ask_info"}.get(state["intent"], END)
