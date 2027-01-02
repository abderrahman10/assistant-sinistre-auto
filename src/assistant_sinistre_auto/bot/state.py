"""Graph state. Every node returns only the keys it changes."""

from typing import Annotated, Literal, TypedDict

from langgraph.graph.message import add_messages


class State(TypedDict, total=False):
    messages: Annotated[list, add_messages]

    # Node that handles the NEXT user message. Every node sets it; the START
    # router reads it. Each turn runs until END, so LangGraph itself does not
    # remember a position between turns (see graph.route_entry).
    step: str

    intent: Literal["faq", "accident", "unclear"]
    plate: str
    policy_status: Literal["active", "inactive", "not_found"]
    injured: bool
    wants_constateur: bool
    phone: str
    location: str
    retries: int  # failed plate lookups; 2 tries, then hand off to a human
