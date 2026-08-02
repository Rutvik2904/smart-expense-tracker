from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse

from .models import CategorySummary, Expense, ExpenseCreate, TotalResponse
from .storage import store

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A small REST API for tracking personal expenses.",
    version="1.0.0",
)


@app.get("/", include_in_schema=False)
def root():
    # Convenience redirect so hitting the bare host lands on the docs.
    return RedirectResponse(url="/docs")


@app.post("/expenses", response_model=Expense, status_code=201)
def add_expense(payload: ExpenseCreate):
    """Add a new expense."""
    return store.add(payload)


# NOTE on route order: /expenses/total and /expenses/summary are declared
# BEFORE /expenses/{expense_id}, on purpose. FastAPI/Starlette match routes
# in registration order, and {expense_id} is typed as int. If the dynamic
# route were declared first, a request to /expenses/total would be matched
# there first and fail (or 422) trying to parse "total" as an int, instead
# of ever reaching this route.
@app.get("/expenses/total", response_model=TotalResponse)
def get_total(category: Optional[str] = Query(default=None, description="Filter total by category")):
    """Overall total, or total for a single category if `category` is given."""
    total, count = store.total(category)
    return TotalResponse(category=category, total=total, count=count)


@app.get("/expenses/summary", response_model=list[CategorySummary])
def get_summary():
    """Total spend broken down by category."""
    return store.summary()


@app.get("/expenses", response_model=list[Expense])
def list_expenses(category: Optional[str] = Query(default=None, description="Filter by category")):
    """View all expenses, optionally filtered by category."""
    return store.get_all(category)


@app.get("/expenses/{expense_id}", response_model=Expense)
def get_expense(expense_id: int):
    """Fetch a single expense by id."""
    expense = store.get(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return expense


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    """Delete an expense by id."""
    deleted = store.delete(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return None