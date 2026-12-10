"""
Tests for restocking API endpoints (recommendations and submitted orders).
"""
import pytest
from datetime import datetime

from mock_data import restocking_orders

TREND_RANK = {"increasing": 0, "stable": 1, "decreasing": 2}


@pytest.fixture(autouse=True)
def reset_restocking_orders():
    """Restocking orders live in memory; clear them so tests stay independent."""
    restocking_orders.clear()
    yield
    restocking_orders.clear()


def forecasts_by_sku(client):
    return {f["item_sku"]: f for f in client.get("/api/demand").json()}


class TestRestockRecommendationEndpoints:
    """Test suite for GET /api/restocking/recommendations."""

    def test_get_recommendations_structure(self, client):
        """Test the recommendation response structure and types."""
        response = client.get("/api/restocking/recommendations?budget=1000")
        assert response.status_code == 200

        data = response.json()
        for field in ["budget", "total_cost", "remaining_budget", "full_restock_cost", "items"]:
            assert field in data
        assert isinstance(data["items"], list)
        assert len(data["items"]) > 0

        for item in data["items"]:
            assert isinstance(item["recommended_quantity"], int)
            assert isinstance(item["unit_cost"], (int, float))
            assert isinstance(item["lead_time_days"], int)
            assert isinstance(item["fully_funded"], bool)
            assert item["recommended_quantity"] > 0

    def test_recommendations_stay_within_budget(self, client):
        """Test that the recommended total never exceeds the budget."""
        for budget in [0, 50, 99.99, 500, 1234.56, 3000]:
            data = client.get(f"/api/restocking/recommendations?budget={budget}").json()
            assert data["total_cost"] <= budget + 0.001
            assert abs(data["total_cost"] + data["remaining_budget"] - budget) < 0.01

    def test_recommendations_total_calculation(self, client):
        """Test that line totals and the overall total are consistent."""
        data = client.get("/api/restocking/recommendations?budget=2500").json()

        for item in data["items"]:
            assert abs(item["line_total"] - item["recommended_quantity"] * item["unit_cost"]) < 0.01
        assert abs(data["total_cost"] - sum(i["line_total"] for i in data["items"])) < 0.01

    def test_zero_budget_returns_no_items(self, client):
        """Test that a zero budget recommends nothing."""
        data = client.get("/api/restocking/recommendations?budget=0").json()
        assert data["items"] == []
        assert data["total_cost"] == 0

    def test_large_budget_funds_every_positive_gap(self, client):
        """Test that an ample budget fully funds all items with demand growth."""
        forecasts = client.get("/api/demand").json()
        expected = {f["item_sku"] for f in forecasts if f["forecasted_demand"] > f["current_demand"]}

        data = client.get("/api/restocking/recommendations?budget=1000000").json()
        assert {i["item_sku"] for i in data["items"]} == expected
        assert all(i["fully_funded"] for i in data["items"])
        assert abs(data["total_cost"] - data["full_restock_cost"]) < 0.01

    def test_recommendations_exclude_non_positive_gaps(self, client):
        """Test that items without forecasted growth are never recommended."""
        forecasts = forecasts_by_sku(client)
        data = client.get("/api/restocking/recommendations?budget=1000000").json()

        for item in data["items"]:
            f = forecasts[item["item_sku"]]
            assert item["demand_gap"] == f["forecasted_demand"] - f["current_demand"]
            assert item["demand_gap"] > 0
            assert item["recommended_quantity"] <= item["demand_gap"]

    def test_recommendations_priority_order(self, client):
        """Test ranking: increasing trend first, then larger demand gap."""
        data = client.get("/api/restocking/recommendations?budget=1000000").json()
        keys = [(TREND_RANK[i["trend"].lower()], -i["demand_gap"]) for i in data["items"]]
        assert keys == sorted(keys)

    def test_partial_budget_partially_funds_one_item(self, client):
        """Test that a mid-range budget fills top items fully and the next partially."""
        data = client.get("/api/restocking/recommendations?budget=2000").json()
        items = data["items"]
        assert items[0]["fully_funded"] is True
        assert any(not i["fully_funded"] for i in items)
        # Leftover is smaller than the cheapest still-unfunded unit
        assert data["remaining_budget"] < min(i["unit_cost"] for i in items if not i["fully_funded"])

    def test_recommendations_require_budget(self, client):
        """Test that the budget query parameter is required."""
        response = client.get("/api/restocking/recommendations")
        assert response.status_code == 422

    def test_recommendations_reject_negative_budget(self, client):
        """Test that a negative budget is rejected."""
        response = client.get("/api/restocking/recommendations?budget=-10")
        assert response.status_code == 422


class TestRestockOrderEndpoints:
    """Test suite for POST/GET /api/restocking/orders."""

    def test_get_orders_initially_empty(self, client):
        """Test that no restocking orders exist before any are submitted."""
        response = client.get("/api/restocking/orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_order_from_recommendations(self, client):
        """Test submitting the recommended plan as an order."""
        plan = client.get("/api/restocking/recommendations?budget=1500").json()
        payload = {
            "budget": 1500,
            "items": [{"item_sku": i["item_sku"], "quantity": i["recommended_quantity"]} for i in plan["items"]],
        }

        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 201

        order = response.json()
        assert order["order_number"] == "RST-0001"
        assert order["status"] == "Submitted"
        assert abs(order["total_cost"] - plan["total_cost"]) < 0.01
        assert len(order["items"]) == len(plan["items"])

    def test_order_uses_server_prices(self, client):
        """Test that unit cost and line totals come from forecast data."""
        forecasts = forecasts_by_sku(client)
        order = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [{"item_sku": "GSK-203", "quantity": 10}]},
        ).json()

        item = order["items"][0]
        assert item["unit_cost"] == forecasts["GSK-203"]["unit_cost"]
        assert abs(item["line_total"] - 10 * forecasts["GSK-203"]["unit_cost"]) < 0.01
        assert item["item_name"] == forecasts["GSK-203"]["item_name"]

    def test_order_lead_time_calculation(self, client):
        """Test that lead time is the longest item lead time and drives delivery date."""
        forecasts = forecasts_by_sku(client)
        order = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [
                {"item_sku": "GSK-203", "quantity": 10},
                {"item_sku": "BRG-102", "quantity": 2},
            ]},
        ).json()

        expected_lead = max(forecasts["GSK-203"]["lead_time_days"], forecasts["BRG-102"]["lead_time_days"])
        assert order["lead_time_days"] == expected_lead

        submitted = datetime.fromisoformat(order["submitted_date"])
        expected = datetime.fromisoformat(order["expected_delivery"])
        assert (expected - submitted).days == expected_lead

    def test_submitted_order_appears_in_list(self, client):
        """Test that submitted orders are listed newest first."""
        first = client.post("/api/restocking/orders", json={"budget": 100, "items": [{"item_sku": "GSK-203", "quantity": 1}]}).json()
        second = client.post("/api/restocking/orders", json={"budget": 100, "items": [{"item_sku": "FLT-405", "quantity": 1}]}).json()

        data = client.get("/api/restocking/orders").json()
        assert [o["id"] for o in data] == [second["id"], first["id"]]
        assert second["order_number"] == "RST-0002"

    def test_create_order_over_budget(self, client):
        """Test that an order exceeding its budget is rejected and not stored."""
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 10, "items": [{"item_sku": "MTR-304", "quantity": 1}]},
        )
        assert response.status_code == 400
        assert "exceeds budget" in response.json()["detail"]
        assert client.get("/api/restocking/orders").json() == []

    def test_create_order_unknown_sku(self, client):
        """Test that an unknown SKU is rejected."""
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [{"item_sku": "NOPE-999", "quantity": 1}]},
        )
        assert response.status_code == 400
        assert "unknown sku" in response.json()["detail"].lower()

    def test_create_order_duplicate_sku(self, client):
        """Test that duplicate SKUs in one order are rejected."""
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [
                {"item_sku": "GSK-203", "quantity": 1},
                {"item_sku": "GSK-203", "quantity": 2},
            ]},
        )
        assert response.status_code == 400

    def test_create_order_empty_items(self, client):
        """Test that an order with no items fails validation."""
        response = client.post("/api/restocking/orders", json={"budget": 1000, "items": []})
        assert response.status_code == 422

    def test_create_order_non_positive_quantity(self, client):
        """Test that zero quantity fails validation."""
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [{"item_sku": "GSK-203", "quantity": 0}]},
        )
        assert response.status_code == 422


class TestDemandForecastRestockFields:
    """Test the restocking fields added to demand forecasts."""

    def test_demand_forecasts_have_cost_and_lead_time(self, client):
        """Test that every forecast has a positive unit cost and lead time."""
        for f in client.get("/api/demand").json():
            assert isinstance(f["unit_cost"], (int, float))
            assert isinstance(f["lead_time_days"], int)
            assert f["unit_cost"] > 0
            assert f["lead_time_days"] > 0
