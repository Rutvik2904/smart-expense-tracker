def test_add_expense_returns_201_and_data(client):
    resp = client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] == 1
    assert body["title"] == "Coffee"
    assert body["amount"] == 4.5
    assert body["category"] == "Food"
    assert body["date"] == "2026-07-01"


def test_add_expense_rejects_non_positive_amount(client):
    resp = client.post(
        "/expenses",
        json={"title": "Bad", "amount": 0, "category": "Food", "date": "2026-07-01"},
    )
    assert resp.status_code == 422


def test_add_expense_rejects_blank_title(client):
    resp = client.post(
        "/expenses",
        json={"title": "   ", "amount": 10, "category": "Food", "date": "2026-07-01"},
    )
    assert resp.status_code == 422


def test_add_expense_rejects_invalid_date(client):
    resp = client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "not-a-date"},
    )
    assert resp.status_code == 422


def test_list_all_expenses(client):
    client.post("/expenses", json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"})
    client.post("/expenses", json={"title": "Bus", "amount": 2.0, "category": "Travel", "date": "2026-07-02"})
    resp = client.get("/expenses")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_filter_by_category_is_case_insensitive(client):
    client.post("/expenses", json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"})
    client.post("/expenses", json={"title": "Bus", "amount": 2.0, "category": "Travel", "date": "2026-07-02"})
    resp = client.get("/expenses", params={"category": "food"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["title"] == "Coffee"


def test_filter_by_unknown_category_returns_empty_list(client):
    client.post("/expenses", json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"})
    resp = client.get("/expenses", params={"category": "Nonexistent"})
    assert resp.status_code == 200
    assert resp.json() == []


def test_total_overall(client):
    client.post("/expenses", json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"})
    client.post("/expenses", json={"title": "Bus", "amount": 2.0, "category": "Travel", "date": "2026-07-02"})
    resp = client.get("/expenses/total")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 6.5
    assert body["count"] == 2
    assert body["category"] is None


def test_total_by_category(client):
    client.post("/expenses", json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"})
    client.post("/expenses", json={"title": "Lunch", "amount": 10.0, "category": "Food", "date": "2026-07-02"})
    client.post("/expenses", json={"title": "Bus", "amount": 2.0, "category": "Travel", "date": "2026-07-03"})
    resp = client.get("/expenses/total", params={"category": "Food"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 14.5
    assert body["count"] == 2


def test_summary_groups_by_category(client):
    client.post("/expenses", json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"})
    client.post("/expenses", json={"title": "Lunch", "amount": 10.0, "category": "Food", "date": "2026-07-02"})
    client.post("/expenses", json={"title": "Bus", "amount": 2.0, "category": "Travel", "date": "2026-07-03"})
    resp = client.get("/expenses/summary")
    assert resp.status_code == 200
    rows = {row["category"]: row for row in resp.json()}
    assert rows["Food"]["total"] == 14.5
    assert rows["Food"]["count"] == 2
    assert rows["Travel"]["total"] == 2.0


def test_get_single_expense(client):
    created = client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"},
    ).json()
    resp = client.get(f"/expenses/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Coffee"


def test_get_missing_expense_returns_404(client):
    resp = client.get("/expenses/999")
    assert resp.status_code == 404


def test_delete_expense(client):
    created = client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"},
    ).json()
    resp = client.delete(f"/expenses/{created['id']}")
    assert resp.status_code == 204
    resp2 = client.get(f"/expenses/{created['id']}")
    assert resp2.status_code == 404


def test_delete_missing_expense_returns_404(client):
    resp = client.delete("/expenses/999")
    assert resp.status_code == 404