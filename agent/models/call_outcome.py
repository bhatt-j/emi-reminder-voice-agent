"""Data models for borrowers and call outcomes."""

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class Borrower(BaseModel):
    """One loan account to call, shaped like an LMS record."""

    loan_id: str
    name: str
    phone: str
    language: str = "te"
    branch: str
    rm_name: str  # relationship manager the borrower knows
    rm_phone: str
    emi_amount: int = Field(gt=0, description="EMI amount in rupees")
    due_date: date
    days_overdue: int = Field(default=0, ge=0)
    overdue_amount: int = Field(default=0, ge=0, description="Unpaid amount in rupees")


class CallStatus(StrEnum):
    PROMISED_TO_PAY = "PROMISED_TO_PAY"
    ALREADY_PAID = "ALREADY_PAID"
    ESCALATED = "ESCALATED"  # handed over to a person
    CALLBACK = "CALLBACK"  # borrower asked to be called later
    WRONG_PERSON = "WRONG_PERSON"


class HandoffReason(StrEnum):
    DISPUTE = "DISPUTE"
    FINANCIAL_HARDSHIP = "FINANCIAL_HARDSHIP"
    REQUESTED_HUMAN = "REQUESTED_HUMAN"
    OTHER = "OTHER"


class CallOutcome(BaseModel):
    """What happened on a call; one row written to the sheet."""

    loan_id: str
    status: CallStatus
    promised_date: date | None = None
    handoff_reason: HandoffReason | None = None
    notes: str = ""
    called_at: datetime = Field(default_factory=datetime.now)

    @model_validator(mode="after")
    def check_required_fields(self) -> "CallOutcome":
        if self.status == CallStatus.PROMISED_TO_PAY and self.promised_date is None:
            raise ValueError("promised_date is required when status is PROMISED_TO_PAY")
        if self.status == CallStatus.ESCALATED and self.handoff_reason is None:
            raise ValueError("handoff_reason is required when status is ESCALATED")
        return self
