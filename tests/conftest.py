"""Shared test fixtures: a CSV store in a temp folder and a fake tool context."""

from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from agent.store import CsvStore
from agent.tools import CallState

BORROWERS_CSV = Path(__file__).resolve().parent.parent / "data" / "sample_borrowers.csv"
TODAY = date(2026, 12, 12)


@pytest.fixture
def store(tmp_path: Path) -> CsvStore:
    return CsvStore(BORROWERS_CSV, tmp_path / "call_outcomes.csv")


@pytest.fixture
def make_ctx(store: CsvStore):
    """Build the context a tool receives, for a given loan."""

    def _make(loan_id: str = "LAP-HYD-0001") -> SimpleNamespace:
        state = CallState(borrower=store.get_borrower(loan_id), store=store, today=TODAY)
        return SimpleNamespace(userdata=state)

    return _make


def read_rows(store: CsvStore) -> list[list[str]]:
    """Outcome rows written so far, without the header."""
    return [line.split(",", 5) for line in store.outcomes_csv.read_text().splitlines()[1:]]
