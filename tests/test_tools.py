import asyncio
from types import SimpleNamespace

import pytest
from livekit.agents import ToolError

from agent.tools import (
    build_tools,
    handoff_to_human,
    mark_already_paid,
    mark_wrong_person,
    record_payment_promise,
    schedule_callback,
)
from agent.tools.end_call import warn_if_no_outcome
from tests.conftest import read_rows


def run(coro):
    return asyncio.run(coro)


def test_payment_promise_saved(make_ctx, store):
    ctx = make_ctx("LAP-HYD-0001")
    run(record_payment_promise(ctx, "2026-12-18", "After customer payment"))
    row = read_rows(store)[0]
    assert row[1:4] == ["LAP-HYD-0001", "PROMISED_TO_PAY", "2026-12-18"]
    assert ctx.userdata.outcome.status == "PROMISED_TO_PAY"


@pytest.mark.parametrize("bad_date", ["18th Dec", "2026-12-01"])
def test_payment_promise_rejects_bad_or_past_date(make_ctx, store, bad_date):
    with pytest.raises(ToolError):
        run(record_payment_promise(make_ctx(), bad_date))
    assert not store.outcomes_csv.exists()


def test_already_paid(make_ctx, store):
    run(mark_already_paid(make_ctx("LAP-VJA-0002"), "Paid by UPI on 10 Dec"))
    assert read_rows(store)[0][2] == "ALREADY_PAID"


@pytest.mark.parametrize("reason", ["DISPUTE", "FINANCIAL_HARDSHIP", "REQUESTED_HUMAN", "OTHER"])
def test_handoff_records_reason_and_names_rm(make_ctx, store, reason):
    reply = run(handoff_to_human(make_ctx("LAP-GNT-0003"), reason, "notes"))
    row = read_rows(store)[0]
    assert row[2] == "ESCALATED"
    assert row[4] == reason
    assert "Ravi Teja" in reply


def test_callback(make_ctx, store):
    run(schedule_callback(make_ctx(), "today after 6 pm"))
    row = read_rows(store)[0]
    assert row[2] == "CALLBACK"
    assert "today after 6 pm" in row[5]


def test_wrong_person_reply_says_nothing_about_loan(make_ctx, store):
    reply = run(mark_wrong_person(make_ctx(), "Wrong number"))
    assert read_rows(store)[0][2] == "WRONG_PERSON"
    assert "Say nothing about" in reply


def test_build_tools_gives_fresh_end_call_each_call():
    first, second = build_tools(), build_tools()
    assert len(first) == 6
    assert first[-1] is not second[-1]


def test_end_call_warns_when_no_outcome(make_ctx, caplog):
    run(warn_if_no_outcome(SimpleNamespace(ctx=make_ctx())))
    assert "no outcome recorded" in caplog.text
