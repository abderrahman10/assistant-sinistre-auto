"""Graph wiring only: no business logic here.

Each turn (one user message) runs from START until END. Nodes that end with a
question to the user go to END and set `step`; on the next turn, `route_entry`
sends the new message to that node. Edges that need no new user message chain
in the same turn.

Adding a node: import it, `add_node`, add its name to ENTRY_NODES, wire its edges.
"""

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from assistant_sinistre_auto.bot.nodes.ask_info import ask_info
from assistant_sinistre_auto.bot.nodes.faq import faq
from assistant_sinistre_auto.bot.nodes.greeting import greeting, route_greeting
from assistant_sinistre_auto.bot.state import State

# Nodes a new user message can land on (every node that may END a turn).
ENTRY_NODES = ["greeting", "faq", "ask_info"]


def route_entry(state: State) -> str:
    """Send the new user message to the node saved by the previous turn."""
    return state.get("step", "greeting")  # first message of a call → greeting


def build_graph(checkpointer: BaseCheckpointSaver | None = None) -> CompiledStateGraph:
    """Build and compile the bot. Pass Redis in the app, InMemorySaver in tests."""
    g = StateGraph(State)
    g.add_node("greeting", greeting)
    g.add_node("faq", faq)
    g.add_node("ask_info", ask_info)

    g.add_conditional_edges(START, route_entry, ENTRY_NODES)
    g.add_conditional_edges("greeting", route_greeting, ["faq", "ask_info", END])
    g.add_edge("faq", END)
    g.add_edge("ask_info", END)

    return g.compile(checkpointer=checkpointer)
