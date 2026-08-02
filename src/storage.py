from threading import Lock
from typing import Optional

from .models import Expense, ExpenseCreate


class ExpenseStore:
    """
    In-memory repository for expenses.

    Kept behind this class (rather than scattering dict access through
    main.py) so the storage backend could be swapped for a JSON file or a
    real database later without changing the API layer at all -- every
    route only ever talks to this interface.
    """

    def __init__(self) -> None:
        self._expenses: dict[int, Expense] = {}
        self._next_id: int = 1
        self._lock = Lock()

    def reset(self) -> None:
        """Clear all data. Used between test runs so tests don't leak state."""
        with self._lock:
            self._expenses.clear()
            self._next_id = 1

    def add(self, payload: ExpenseCreate) -> Expense:
        with self._lock:
            expense = Expense(id=self._next_id, **payload.model_dump())
            self._expenses[expense.id] = expense
            self._next_id += 1
            return expense

    def get_all(self, category: Optional[str] = None) -> list[Expense]:
        values = list(self._expenses.values())
        if category is not None:
            values = [e for e in values if e.category.lower() == category.lower()]
        return sorted(values, key=lambda e: e.id)

    def get(self, expense_id: int) -> Optional[Expense]:
        return self._expenses.get(expense_id)

    def delete(self, expense_id: int) -> bool:
        with self._lock:
            if expense_id in self._expenses:
                del self._expenses[expense_id]
                return True
            return False

    def total(self, category: Optional[str] = None) -> tuple[float, int]:
        values = self.get_all(category)
        return round(sum(e.amount for e in values), 2), len(values)

    def summary(self) -> list[dict]:
        totals: dict[str, dict] = {}
        for e in self._expenses.values():
            bucket = totals.setdefault(e.category, {"total": 0.0, "count": 0})
            bucket["total"] += e.amount
            bucket["count"] += 1
        return [
            {"category": cat, "total": round(data["total"], 2), "count": data["count"]}
            for cat, data in sorted(totals.items())
        ]


# Single shared instance used by the API layer (and reset by tests).
store = ExpenseStore()