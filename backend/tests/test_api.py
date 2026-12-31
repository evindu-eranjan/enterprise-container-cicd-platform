from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from botocore.exceptions import ClientError

from app.main import app


client = TestClient(app)

SAMPLE_TICKET = {
    "title": "VPN connection failed",
    "description": "Unable to connect to corporate VPN",
    "department": "Finance",
    "priority": "High",
    "status": "Open",
    "assigned_to": "NOC Team"
}


@pytest.fixture
def table(monkeypatch):
    mock_table = MagicMock()

    monkeypatch.setattr(
        "app.main.get_table",
        lambda: mock_table
    )

    return mock_table


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness(table):
    table.scan.return_value = {"Count": 0}

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_create_ticket(table):
    response = client.post(
        "/tickets",
        json=SAMPLE_TICKET
    )

    assert response.status_code == 201
    assert "ticket_id" in response.json()
    assert response.json()["priority"] == "High"

    table.put_item.assert_called_once()


def test_get_all_tickets(table):
    table.scan.return_value = {
        "Items": [
            {"ticket_id": "TKT-001", **SAMPLE_TICKET}
        ]
    }

    response = client.get("/tickets")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_ticket(table):
    table.get_item.return_value = {
        "Item": {
            "ticket_id": "TKT-001",
            **SAMPLE_TICKET
        }
    }

    response = client.get("/tickets/TKT-001")

    assert response.status_code == 200
    assert response.json()["ticket_id"] == "TKT-001"


def test_ticket_not_found(table):
    table.get_item.return_value = {}

    response = client.get("/tickets/TKT-999")

    assert response.status_code == 404


def test_update_ticket(table):
    updated = {
        **SAMPLE_TICKET,
        "status": "Resolved"
    }

    table.update_item.return_value = {
        "Attributes": {
            "ticket_id": "TKT-001",
            **updated
        }
    }

    response = client.put(
        "/tickets/TKT-001",
        json=updated
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Resolved"

    table.update_item.assert_called_once()


def test_delete_ticket(table):
    response = client.delete("/tickets/TKT-001")

    assert response.status_code == 204

    table.delete_item.assert_called_once()


def test_invalid_priority(table):
    invalid = {
        **SAMPLE_TICKET,
        "priority": "Unknown"
    }

    response = client.post(
        "/tickets",
        json=invalid
    )

    assert response.status_code == 422

    table.put_item.assert_not_called()


def test_database_unavailable(table):
    table.scan.side_effect = ClientError(
        {
            "Error": {
                "Code": "InternalServerError",
                "Message": "Database unavailable"
            }
        },
        "Scan"
    )

    response = client.get("/ready")

    assert response.status_code == 503
