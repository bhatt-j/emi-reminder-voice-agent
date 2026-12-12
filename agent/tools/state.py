"""Per-call state shared by the tools, and the helper that saves an outcome."""

import asyncio
from dataclasses import dataclass, field
from datetime import date

from agent.models import Borrower, CallOutcome
from agent.store import Store


@dataclass
class CallState:
    """Per-call data the tools need, kept in the session's userdata."""

    borrower: Borrower
    store: Store
    today: date = field(default_factory=date.today)
    outcome: CallOutcome | None = None


async def save_outcome(state: CallState, outcome: CallOutcome) -> None:
    # The store may call Google Sheets, so keep it off the audio loop.
    await asyncio.to_thread(state.store.write_outcome, outcome)
    state.outcome = outcome
