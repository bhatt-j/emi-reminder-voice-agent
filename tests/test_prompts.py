import pytest

from agent.prompts import build_instructions, format_rupees, greeting_instruction
from agent.prompts.persona import AGENT_NAME, COMPANY
from tests.conftest import TODAY


@pytest.mark.parametrize(
    "amount, text",
    [(500, "500"), (18500, "18,500"), (125000, "1,25,000"), (10000000, "1,00,00,000")],
)
def test_format_rupees_indian_grouping(amount, text):
    assert format_rupees(amount) == text


def test_instructions_for_overdue_borrower(store):
    text = build_instructions(store.get_borrower("LAP-GNT-0003"), TODAY)
    assert text.startswith(f"You are {AGENT_NAME}, calling from {COMPANY}")
    assert "Venkatesh Naidu" in text
    assert "17 days" in text
    assert "Rs 65,000" in text
    assert "2026-12-12" in text  # today's date, for "next Friday"-style answers


def test_instructions_for_borrower_not_yet_due(store):
    text = build_instructions(store.get_borrower("LAP-HYD-0001"), TODAY)
    assert "not yet due" in text


def test_instructions_name_every_tool(store):
    text = build_instructions(store.get_borrower("LAP-HYD-0001"), TODAY)
    for tool in [
        "record_payment_promise", "mark_already_paid", "handoff_to_human",
        "schedule_callback", "mark_wrong_person", "end_call",
    ]:
        assert tool in text


def test_greeting_names_borrower_and_rm_but_not_loan(store):
    text = greeting_instruction(store.get_borrower("LAP-HYD-0001"))
    assert "Ramesh Reddy" in text
    assert "Srinivas Rao" in text
    assert "42,500" not in text
