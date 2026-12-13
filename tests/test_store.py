from datetime import date

import pytest

from agent.models import CallOutcome, CallStatus
from agent.store import OUTCOME_COLUMNS


def test_reads_borrower_and_keeps_phone_plus(store):
    b = store.get_borrower("LAP-GNT-0003")
    assert b.name == "Venkatesh Naidu"
    assert b.rm_name == "Ravi Teja"
    assert b.phone.startswith("+91")


def test_unknown_loan_raises(store):
    with pytest.raises(KeyError):
        store.get_borrower("NOPE")


def test_writes_header_once_then_rows(store):
    for d in (date(2026, 12, 18), date(2026, 12, 20)):
        store.write_outcome(
            CallOutcome(loan_id="LAP-HYD-0001", status=CallStatus.PROMISED_TO_PAY, promised_date=d)
        )
    lines = store.outcomes_csv.read_text().splitlines()
    assert lines[0] == ",".join(OUTCOME_COLUMNS)
    assert len(lines) == 3
    assert "2026-12-20" in lines[2]
