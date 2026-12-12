"""Tool: the borrower promises to pay by a date."""

from datetime import date

from livekit.agents import RunContext, ToolError, function_tool

from agent.models import CallOutcome, CallStatus
from agent.tools.state import CallState, save_outcome


@function_tool
async def record_payment_promise(
    ctx: RunContext[CallState], promised_date: str, notes: str = ""
) -> str:
    """Record the date by which the borrower promises to pay the EMI.
    Call this only after repeating the date back and the borrower confirming it.

    Args:
        promised_date: The promised payment date, in YYYY-MM-DD format.
        notes: One short sentence in English summarising what the borrower said.
    """
    state = ctx.userdata
    try:
        when = date.fromisoformat(promised_date)
    except ValueError:
        raise ToolError(f"'{promised_date}' is not a valid date; use YYYY-MM-DD.")
    if when < state.today:
        raise ToolError(
            f"{when} is in the past (today is {state.today}). Ask the borrower for a future date."
        )

    await save_outcome(
        state,
        CallOutcome(
            loan_id=state.borrower.loan_id,
            status=CallStatus.PROMISED_TO_PAY,
            promised_date=when,
            notes=notes,
        ),
    )
    return f"Saved: the borrower will pay by {when}. Thank them and close the call politely."
