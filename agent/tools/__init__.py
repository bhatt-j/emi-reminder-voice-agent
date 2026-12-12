from livekit.agents import llm

from agent.tools.already_paid import mark_already_paid
from agent.tools.callback import schedule_callback
from agent.tools.end_call import make_end_call_tool
from agent.tools.handoff import handoff_to_human
from agent.tools.payment_promise import record_payment_promise
from agent.tools.state import CallState
from agent.tools.wrong_person import mark_wrong_person

# Tools that record the call's outcome; exactly one is used per call.
OUTCOME_TOOLS = [
    record_payment_promise,
    mark_already_paid,
    handoff_to_human,
    schedule_callback,
    mark_wrong_person,
]


def build_tools() -> list[llm.Tool | llm.Toolset]:
    """All tools for one call: the outcome tools plus a fresh end_call tool."""
    return [*OUTCOME_TOOLS, make_end_call_tool()]


__all__ = [
    "OUTCOME_TOOLS",
    "CallState",
    "build_tools",
    "handoff_to_human",
    "mark_already_paid",
    "mark_wrong_person",
    "record_payment_promise",
    "schedule_callback",
]
