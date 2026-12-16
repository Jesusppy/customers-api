from datetime import datetime, timedelta
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


def create_customer(client: TestClient, email: str = "juan@example.com") -> int:
    response = client.post("/customers", json={"name": "Juan Pérez", "email": email})
    assert response.status_code == 201
    customer_id = response.json()["id"]
    assert isinstance(customer_id, int)
    return customer_id


def test_create_customer(client: TestClient) -> None:
    response = client.post(
        "/customers", json={"name": "  Juan Pérez  ", "email": "Juan@EXAMPLE.com"}
    )
    assert response.status_code == 201
    customer = response.json()
    assert isinstance(customer["id"], int)
    assert customer["name"] == "Juan Pérez"
    assert customer["email"] == "juan@example.com"
    assert customer["status"] == "PENDING"
    assert datetime.fromisoformat(customer["created_at"]).utcoffset() == timedelta(0)


@pytest.mark.parametrize("email", ["juan@example.com", "JUAN@Example.com"])
def test_duplicate_email(client: TestClient, email: str) -> None:
    create_customer(client)
    response = client.post("/customers", json={"name": "Ana", "email": email})
    assert response.status_code == 409
    assert "correo" in response.json()["detail"]


def test_duplicate_during_commit(client: TestClient) -> None:
    create_customer(client)
    # La consulta previa no vio el alta concurrente. El INSERT sí choca con UNIQUE.
    with patch.object(Session, "scalar", return_value=None):
        response = client.post(
            "/customers", json={"name": "Ana", "email": "juan@example.com"}
        )
    assert response.status_code == 409
    assert len(client.get("/customers").json()) == 1


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Juan", "email": "invalido"},
        {"name": "", "email": "juan@example.com"},
        {"name": " \t ", "email": "juan@example.com"},
        {"email": "juan@example.com"},
        {"name": "Juan"},
        {"name": "Juan", "email": "juan@example.com", "status": "ACTIVE"},
    ],
    ids=["email", "empty", "spaces", "missing-name", "missing-email", "initial-status"],
)
def test_invalid_create(client: TestClient, payload: dict[str, str]) -> None:
    assert client.post("/customers", json=payload).status_code == 422


def test_list_and_filter_customers(client: TestClient) -> None:
    assert client.get("/customers").json() == []
    first = create_customer(client)
    second = create_customer(client, "ana@example.com")
    client.patch(f"/customers/{first}/status", json={"status": "ACTIVE"})

    response = client.get("/customers")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [second, first]

    filtered = client.get("/customers", params={"status": "ACTIVE"})
    assert filtered.status_code == 200
    assert filtered.json() == [response.json()[1]]
    assert filtered.json()[0]["status"] == "ACTIVE"


def test_invalid_filter(client: TestClient) -> None:
    assert client.get("/customers?status=active").status_code == 422


def test_get_customer(client: TestClient) -> None:
    customer_id = create_customer(client)
    response = client.get(f"/customers/{customer_id}")
    assert response.status_code == 200
    assert response.json()["id"] == customer_id
    assert response.json()["email"] == "juan@example.com"
    assert datetime.fromisoformat(response.json()["created_at"]).utcoffset() == timedelta(0)


def test_get_missing_customer(client: TestClient) -> None:
    assert client.get("/customers/999").status_code == 404


@pytest.mark.parametrize("status", ["ACTIVE", "BLOCKED"])
def test_update_status(client: TestClient, status: str) -> None:
    customer_id = create_customer(client)
    url = f"/customers/{customer_id}"
    original = client.get(url).json()
    response = client.patch(f"{url}/status", json={"status": status})
    assert response.status_code == 200
    assert response.json() == {**original, "status": status}
    assert client.get(url).json() == response.json()


def test_invalid_status_update(client: TestClient) -> None:
    customer_id = create_customer(client)
    url = f"/customers/{customer_id}"
    response = client.patch(f"{url}/status", json={"status": "UNKNOWN"})
    assert response.status_code == 422
    assert client.get(url).json()["status"] == "PENDING"


def test_update_missing_customer(client: TestClient) -> None:
    response = client.patch("/customers/999/status", json={"status": "ACTIVE"})
    assert response.status_code == 404


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
