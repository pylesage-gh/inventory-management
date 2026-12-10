"""
Tests for purchase order API endpoints.
"""
from datetime import date, timedelta

import pytest

import main


@pytest.fixture(autouse=True)
def reset_purchase_orders():
    """Keep tests independent: purchase orders live in a module-level list."""
    saved = list(main.purchase_orders)
    main.purchase_orders.clear()
    yield
    main.purchase_orders[:] = saved


@pytest.fixture
def po_request(client):
    backlog_item_id = client.get("/api/backlog").json()[0]["id"]
    return {
        "backlog_item_id": backlog_item_id,
        "supplier_name": "Acme Parts",
        "quantity": 350,
        "unit_cost": 12.5,
        "expected_delivery_date": (date.today() + timedelta(days=14)).isoformat(),
        "notes": "Rush order",
    }


class TestPurchaseOrderEndpoints:
    """Test suite for purchase-order-related endpoints."""

    def test_get_all_purchase_orders_empty(self, client):
        """Test that the purchase order list starts empty."""
        response = client.get("/api/purchase-orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_purchase_order(self, client, po_request):
        """Test creating a purchase order."""
        response = client.post("/api/purchase-orders", json=po_request)
        assert response.status_code == 201

        po = response.json()
        assert po["id"].startswith("PO-")
        assert po["backlog_item_id"] == po_request["backlog_item_id"]
        assert po["supplier_name"] == "Acme Parts"
        assert po["quantity"] == 350
        assert abs(po["unit_cost"] - 12.5) < 0.01
        assert po["expected_delivery_date"] == po_request["expected_delivery_date"]
        assert po["status"] == "Pending"
        assert po["created_date"] == date.today().isoformat()
        assert po["notes"] == "Rush order"

    def test_get_purchase_order_by_id(self, client, po_request):
        """Test getting a specific purchase order by ID."""
        po_id = client.post("/api/purchase-orders", json=po_request).json()["id"]

        response = client.get(f"/api/purchase-orders/{po_id}")
        assert response.status_code == 200
        assert response.json()["id"] == po_id

    def test_get_nonexistent_purchase_order(self, client):
        """Test getting a purchase order that doesn't exist."""
        response = client.get("/api/purchase-orders/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_backlog_reflects_purchase_order(self, client, po_request):
        """Test that the backlog item links to its new purchase order."""
        backlog_id = po_request["backlog_item_id"]
        before = next(b for b in client.get("/api/backlog").json() if b["id"] == backlog_id)
        assert before["has_purchase_order"] is False
        assert before["purchase_order_id"] is None

        po_id = client.post("/api/purchase-orders", json=po_request).json()["id"]

        after = next(b for b in client.get("/api/backlog").json() if b["id"] == backlog_id)
        assert after["has_purchase_order"] is True
        assert after["purchase_order_id"] == po_id

    def test_create_duplicate_purchase_order(self, client, po_request):
        """Test that a backlog item can only have one purchase order."""
        assert client.post("/api/purchase-orders", json=po_request).status_code == 201
        response = client.post("/api/purchase-orders", json=po_request)
        assert response.status_code == 409

    def test_create_purchase_order_unknown_backlog_item(self, client, po_request):
        """Test that an unknown backlog item returns 404."""
        response = client.post("/api/purchase-orders", json={**po_request, "backlog_item_id": "nonexistent-999"})
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_create_purchase_order_past_date(self, client, po_request):
        """Test that a delivery date in the past is rejected."""
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        response = client.post("/api/purchase-orders", json={**po_request, "expected_delivery_date": yesterday})
        assert response.status_code == 400

    @pytest.mark.parametrize("override", [
        {"supplier_name": ""},
        {"quantity": 0},
        {"unit_cost": -1},
        {"expected_delivery_date": "not-a-date"},
    ])
    def test_create_purchase_order_invalid_input(self, client, po_request, override):
        """Test that invalid fields are rejected with 422."""
        response = client.post("/api/purchase-orders", json={**po_request, **override})
        assert response.status_code == 422
