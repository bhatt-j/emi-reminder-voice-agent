"""Tool: someone other than the borrower answered."""

from livekit.agents import RunContext, function_tool

from agent.models import CallOutcome, CallStatus
from agent.tools.state import CallState, save_outcome


@function_tool
async def mark_wrong_person(ctx: RunContext[CallState], notes: str = "") -> str:
    """Record that the person on the call is not the borrower, or the number is wrong.
    Never tell this person anything about the loan, the EMI or any amount.

    Args:
        notes: One short sentence in English, e.g. "Wife answered, borrower not at home"
            or "Wrong number".
    """
    state = ctx.userdata
    await save_outcome(
        state,
        CallOutcome(
            loan_id=state.borrower.loan_id,
            status=CallStatus.WRONG_PERSON,
            notes=notes,
        ),
    )
    return (
        "Saved. Apologise for the trouble and close the call politely. Say nothing about "
        "the loan, the EMI or why you called."
    )
