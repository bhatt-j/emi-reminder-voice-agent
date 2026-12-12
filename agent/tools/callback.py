"""Tool: the borrower is busy and asks to be called later."""

from livekit.agents import RunContext, function_tool

from agent.models import CallOutcome, CallStatus
from agent.tools.state import CallState, save_outcome


@function_tool
async def schedule_callback(ctx: RunContext[CallState], preferred_time: str) -> str:
    """Record that the borrower is busy and wants a call back later.
    Ask when suits them before calling this. Do not use it if they give a payment date.

    Args:
        preferred_time: When they want the call, in English, as they said it,
            e.g. "today after 6 pm" or "tomorrow morning".
    """
    state = ctx.userdata
    await save_outcome(
        state,
        CallOutcome(
            loan_id=state.borrower.loan_id,
            status=CallStatus.CALLBACK,
            notes=f"Call back: {preferred_time}",
        ),
    )
    return (
        f"Saved: call back {preferred_time}. Confirm the time with the borrower, thank them, "
        "and close the call politely."
    )
