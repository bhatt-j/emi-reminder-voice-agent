"""Tool: end the call, using LiveKit's built-in EndCallTool."""

import logging

from livekit.agents import llm
from livekit.agents.beta import EndCallTool

from agent.tools.state import CallState

logger = logging.getLogger("emi-agent")


async def warn_if_no_outcome(ev: llm.Toolset.ToolCalledEvent) -> None:
    """Every call should record an outcome before it ends; flag it if not."""
    state: CallState = ev.ctx.userdata
    if state.outcome is None:
        logger.warning("Call for %s ended with no outcome recorded", state.borrower.loan_id)


def make_end_call_tool() -> EndCallTool:
    """A new instance per call: the tool keeps state about the call it is ending."""
    return EndCallTool(
        extra_description=(
            "Call this only after the outcome has been recorded with one of the other tools."
        ),
        end_instructions="Say a short, warm goodbye in Telugu. Do not add anything else.",
        delete_room=True,  # disconnects the borrower too
        ignore_on_enter=True,  # cannot end the call during the greeting
        on_tool_called=warn_if_no_outcome,
    )
