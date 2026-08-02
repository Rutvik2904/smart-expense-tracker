import datetime as dt
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ExpenseCreate(BaseModel):
    """Payload accepted when adding a new expense."""

    title: str = Field(..., min_length=1, description="Short description of the expense")
    amount: float = Field(..., gt=0, description="Amount spent; must be greater than 0")
    category: str = Field(..., min_length=1, description="Expense category, e.g. Food, Travel")
    # NOTE: imported the datetime module as `dt` (rather than `from datetime
    # import date`) because a field literally named `date` typed as `date`
    # trips a pydantic v2 error ("field name clashing with a type
    # annotation"). Using `dt.date` sidesteps that.
    date: dt.date = Field(..., description="Date the expense occurred (YYYY-MM-DD)")

    @field_validator("title", "category")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must not be blank or whitespace-only")
        return v.strip()


class Expense(ExpenseCreate):
    """An expense as stored/returned by the API (includes its id)."""

    id: int


class TotalResponse(BaseModel):
    category: Optional[str] = None
    total: float
    count: int


class CategorySummary(BaseModel):
    category: str
    total: float
    count: int