"""Read borrowers and write call outcomes: Google Sheets, or CSV files as a fallback."""

import csv
from pathlib import Path
from typing import Protocol

from agent.config import Settings
from agent.models import Borrower, CallOutcome

BORROWERS_TAB = "borrowers"
OUTCOMES_TAB = "call_outcomes"
OUTCOME_COLUMNS = ["called_at", "loan_id", "status", "promised_date", "handoff_reason", "notes"]


def outcome_to_row(outcome: CallOutcome) -> list[str]:
    return [
        outcome.called_at.isoformat(timespec="seconds"),
        outcome.loan_id,
        outcome.status.value,
        outcome.promised_date.isoformat() if outcome.promised_date else "",
        outcome.handoff_reason.value if outcome.handoff_reason else "",
        outcome.notes,
    ]


class Store(Protocol):
    def get_borrower(self, loan_id: str) -> Borrower: ...
    def write_outcome(self, outcome: CallOutcome) -> None: ...


class CsvStore:
    """Borrowers from a CSV file; outcomes appended to another CSV file."""

    def __init__(self, borrowers_csv: Path, outcomes_csv: Path):
        self.borrowers_csv = borrowers_csv
        self.outcomes_csv = outcomes_csv

    def get_borrower(self, loan_id: str) -> Borrower:
        with self.borrowers_csv.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["loan_id"] == loan_id:
                    return Borrower(**row)
        raise KeyError(f"Loan {loan_id} not found in {self.borrowers_csv.name}")

    def write_outcome(self, outcome: CallOutcome) -> None:
        is_new = not self.outcomes_csv.exists()
        with self.outcomes_csv.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(OUTCOME_COLUMNS)
            writer.writerow(outcome_to_row(outcome))


class SheetsStore:
    """Borrowers from the 'borrowers' tab; outcomes appended to the 'call_outcomes' tab."""

    def __init__(self, service_account_file: Path, sheet_id: str):
        import gspread  # imported here so the CSV fallback works without Google setup

        client = gspread.service_account(filename=str(service_account_file))
        self.sheet = client.open_by_key(sheet_id)

    def get_borrower(self, loan_id: str) -> Borrower:
        # Keep every cell as text (phone numbers would lose their "+"); pydantic converts types.
        rows = self.sheet.worksheet(BORROWERS_TAB).get_all_records(numericise_ignore=["all"])
        for row in rows:
            if row["loan_id"] == loan_id:
                return Borrower(**row)
        raise KeyError(f"Loan {loan_id} not found in the '{BORROWERS_TAB}' tab")

    def write_outcome(self, outcome: CallOutcome) -> None:
        import gspread

        try:
            tab = self.sheet.worksheet(OUTCOMES_TAB)
        except gspread.WorksheetNotFound:
            tab = self.sheet.add_worksheet(OUTCOMES_TAB, rows=1000, cols=len(OUTCOME_COLUMNS))
            tab.append_row(OUTCOME_COLUMNS)
        # RAW stops notes that start with "=" from being run as a formula.
        tab.append_row(outcome_to_row(outcome), value_input_option="RAW")


def get_store(settings: Settings) -> Store:
    """Use Google Sheets when configured, otherwise the CSV files in data/."""
    if settings.use_sheets:
        return SheetsStore(settings.google_service_account_file, settings.sheet_id)
    return CsvStore(settings.borrowers_csv, settings.borrowers_csv.parent / "call_outcomes.csv")
