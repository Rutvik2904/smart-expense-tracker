# AI Notes


## 1. What was AI-generated vs. what I wrote

I used Claude to generate the initial implementation from a plain-English
description of the assignment (add/list/filter/delete expenses, totals
overall and by category, FastAPI, in-memory storage, pytest suite).
AI-generated:

- `src/models.py` — Pydantic request/response models and validation rules
- `src/storage.py` — in-memory repository class
- `src/main.py` — route handlers
- `tests/test_api.py`, `tests/conftest.py` — the test suite
- First drafts of `README.md` and this file



## 2. What I validated, tested, or changed — and why


- Run `pytest -v` myself on a clean checkout and confirm all tests pass.
- Start the server and hit a few endpoints manually (`curl` or the
  `/docs` Swagger UI) — try a normal request, then an invalid one
  (e.g. `amount: -5`, or a blank `title`) and check you get a `422`,
  not a silent success.
- Try deleting an id that doesn't exist and confirm you get `404`, not a
  crash.
- Read `src/storage.py` and make sure you can explain, in your own words,
  why `/expenses/total` and `/expenses/summary` are registered *before*
  `/expenses/{expense_id}` in `src/main.py` — this was a real bug class the
  AI-generated code needed to get right, and it's a good thing to be able
  to explain if asked in an interview.
- Decide whether y agree with in-memory storage over a JSON file for
  this assignment, and be ready to say why (or switch it, if you'd rather
  implement JSON persistence yourself).

ran pytest, all 14 passed"; "tried POSTing amount: 0, got 422 as
expected"; "traced through storage.py and confirmed the category filter is
case-insensitive by design, not by accident

## 3. AI suggestions I decided not to use

**TODO:** this section should reflect a real decision you made. Some
genuine options the AI-generated code took a position on, where you might
reasonably disagree and could say so here instead:

- In-memory storage vs. a JSON file for persistence across restarts
- Auto-incrementing integer ids vs. UUIDs
- Case-insensitive category matching vs. exact match
- Returning `204 No Content` on delete vs. returning the deleted record

