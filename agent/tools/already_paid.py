"""Tool: the borrower says they have already paid."""

from livekit.agents import RunContext, function_tool

from agent.models import CallOutcome, CallStatus
from agent.tools.state import CallState, save_outcome


@function_tool
async def mark_already_paid(ctx: RunContext[CallState], notes: str) -> str:
    """Record that the borrower says they have already paid this EMI.
    First ask how and when they paid (for example UPI, cheque or at the branch, and the date).

    Args:
        notes: One short sentence in English with how and when they say they paid,
            e.g. "Paid by UPI on 10 Dec".
    """
    state = ctx.userdata
    await save_outcome(
        state,
        CallOutcome(
            loan_id=state.borrower.loan_id,
            status=CallStatus.ALREADY_PAID,
            notes=notes,
        ),
    )
    return (
        "Saved. Thank the borrower, tell them the branch will check the payment and "
        "contact them only if something is missing, then close the call politely."
    )
