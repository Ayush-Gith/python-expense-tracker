import pytest
from app import create_app
import database


@pytest.fixture
def client(tmp_path):
    database_path = tmp_path / "test_expenses.db"

    app = create_app(database_path)
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_get_empty_expenses(client):
    response = client.get("/expenses")

    assert response.status_code == 200
    assert response.get_json() == []


def test_add_expense(client):
    expense = {
        "description": "lunch",
        "category": "food",
        "amount": 120,
        "date": "2026-12-28"
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 201

    result = client.get("/expenses")
    expenses = result.get_json()

    assert len(expenses) == 1
    assert expenses[0]["amount"] == 120
    assert expenses[0]["category"] == "food"


def test_negative_amount(client):
    expense = {
        "description": "lunch",
        "category": "food",
        "amount": -120,
        "date": "2026-12-28"
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 400

    result = client.get("/expenses")

    assert result.get_json() == []


def test_delete_expense(client):
    expense = {
        "description": "travel",
        "category": "transport",
        "amount": 50,
        "date": "2026-12-28"
    }

    client.post("/expenses", json=expense)

    response = client.delete("/expenses/1")

    assert response.status_code == 200

    response = client.delete("/expenses/1")

    assert response.status_code == 404

    result = client.get("/expenses")

    assert result.get_json() == []

def test_blank_description(client):
    expense = {
        "description": " ",
        "category": "food",
        "amount": 100,
        "date": "2026-12-28"
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 400
    assert client.get("/expenses").get_json() == []


def test_zero_amount(client):
    expense = {
        "description": "lunch",
        "category": "food",
        "amount": 0,
        "date": "2026-12-28"
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 400
    assert client.get("/expenses").get_json() == []


def test_invalid_date(client):
    expense = {
        "description": "lunch",
        "category": "food",
        "amount": 100,
        "date": "28-12-2026"
    }

    response = client.post("/expenses", json=expense)

    assert response.status_code == 400
    assert client.get("/expenses").get_json() == []