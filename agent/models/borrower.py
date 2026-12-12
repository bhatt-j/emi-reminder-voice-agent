"""A borrower's loan account, shaped like an LMS record."""

from datetime import date

from pydantic import BaseModel, Field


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
