"""Tool: hand the borrower over to their relationship manager (RM)."""

import logging
from typing import Literal

from livekit.agents import RunContext, function_tool

from agent.models import CallOutcome, CallStatus, HandoffReason
from agent.tools.state import CallState, save_outcome

logger = logging.getLogger("emi-agent")


@function_tool
async def handoff_to_human(
    ctx: RunContext[CallState],
    # Literal (not the enum) puts the allowed values inline in the schema the LLM sees.
    reason: Literal["DISPUTE", "FINANCIAL_HARDSHIP", "REQUESTED_HUMAN", "OTHER"],
    notes: str,
) -> str:
    """Hand the call over to the borrower's relationship manager. Call this straight away if
    the borrower disputes the amount, a charge or the due date (DISPUTE); mentions money
    trouble such as business loss, job loss, illness or a death, or asks for more time or a
    restructured loan (FINANCIAL_HARDSHIP); asks for a person or their RM (REQUESTED_HUMAN);
    or is upset or raises anything else you cannot handle (OTHER).

    Args:
        reason: Why the call needs a person.
        notes: One or two short sentences in English with what the borrower said,
            so the RM does not have to ask again.
    """
    state = ctx.userdata
    borrower = state.borrower
    await save_outcome(
        state,
        CallOutcome(
            loan_id=borrower.loan_id,
            status=CallStatus.ESCALATED,
            handoff_reason=HandoffReason(reason),
            notes=notes,
        ),
    )
    # Demo: the handover is the ESCALATED row plus this alert. In production this is where
    # the call would be transferred to the RM's phone, or the RM notified.
    logger.warning(
        "HANDOFF %s -> RM %s (%s): %s | %s",
        borrower.loan_id, borrower.rm_name, borrower.rm_phone, reason, notes,
    )
    return (
        f"Saved and {borrower.rm_name} has been informed. Tell the borrower, kindly, that you "
        f"understand, and that {borrower.rm_name} will call them back today to help. Do not "
        "discuss the amount or promise anything. Then close the call politely."
    )
