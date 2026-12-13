from datetime import date

import pytest
from pydantic import ValidationError

from agent.models import Borrower, CallOutcome, CallStatus, HandoffReason

BORROWER = dict(
    loan_id="L1", name="Ravi Kumar", phone="+910000000000", branch="Guntur",
    rm_name="Suresh", rm_phone="+910000000001", emi_amount="25000", due_date="2026-12-15",
)


def test_borrower_converts_text_from_sheet():
    b = Borrower(**BORROWER)
    assert b.emi_amount == 25000
    assert b.due_date == date(2026, 12, 15)
    assert b.language == "te"


def test_borrower_rejects_zero_emi():
    with pytest.raises(ValidationError):
        Borrower(**{**BORROWER, "emi_amount": "0"})


def test_promise_needs_a_date():
    with pytest.raises(ValidationError, match="promised_date"):
        CallOutcome(loan_id="L1", status=CallStatus.PROMISED_TO_PAY)


def test_handoff_needs_a_reason():
    with pytest.raises(ValidationError, match="handoff_reason"):
        CallOutcome(loan_id="L1", status=CallStatus.ESCALATED)


def test_valid_handoff():
    o = CallOutcome(
        loan_id="L1", status=CallStatus.ESCALATED, handoff_reason=HandoffReason.DISPUTE
    )
    assert o.handoff_reason == "DISPUTE"
