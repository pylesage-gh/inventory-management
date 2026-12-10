"""
Regression tests for fixes from the security/performance audit:
CORS lockdown, input bounds, month filtering, pagination, gzip and report filters.
"""


class TestCorsPolicy:
    """Only the local frontend origin may call the API from a browser."""

    def test_frontend_origin_allowed(self, client):
        """Test that the Vite dev origin passes the CORS preflight."""
        response = client.options(
            "/api/tasks",
            headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "DELETE"},
        )
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
        assert "access-control-allow-credentials" not in response.headers

    def test_foreign_origin_rejected(self, client):
        """Test that an arbitrary website is not granted CORS access."""
        response = client.options(
            "/api/tasks",
            headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "DELETE"},
        )
        assert response.status_code == 400
        assert "access-control-allow-origin" not in response.headers


class TestMonthFilter:
    """Month filtering matches whole YYYY-MM values, not substrings."""

    def test_partial_month_matches_nothing(self, client):
        """Test that month=2 no longer matches every date containing a 2."""
        response = client.get("/api/orders?month=2")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_orders_by_month(self, client):
        """Test that a YYYY-MM month returns only orders from that month."""
        data = client.get("/api/orders?month=2025-02").json()
        assert len(data) > 0
        for order in data:
            assert order["order_date"].startswith("2025-02")

    def test_get_orders_by_quarter(self, client):
        """Test that a quarter returns only orders from its three months."""
        data = client.get("/api/orders?month=Q1-2025").json()
        assert len(data) > 0
        for order in data:
            assert order["order_date"][:7] in {"2025-01", "2025-02", "2025-03"}


class TestOrdersPagination:
    """Optional limit/offset paging on /api/orders."""

    def test_limit_and_offset(self, client):
        """Test that limit/offset return the matching slice."""
        all_orders = client.get("/api/orders").json()
        page = client.get("/api/orders?limit=10&offset=5").json()
        assert [o["id"] for o in page] == [o["id"] for o in all_orders[5:15]]

    def test_limit_above_maximum_rejected(self, client):
        """Test that page sizes above the server maximum are rejected."""
        response = client.get("/api/orders?limit=5000")
        assert response.status_code == 422


class TestInputBounds:
    """Absurd inputs get a 422 instead of a 500 or unbounded storage."""

    def test_infinite_budget_rejected(self, client):
        """Test that budget=inf is rejected on recommendations."""
        response = client.get("/api/restocking/recommendations?budget=inf")
        assert response.status_code == 422

    def test_huge_restock_quantity_rejected(self, client):
        """Test that quantity and budget caps apply to restock orders."""
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 1e308, "items": [{"item_sku": "x", "quantity": 10**15}]},
        )
        assert response.status_code == 422

    def test_task_title_too_long_rejected(self, client):
        """Test that task titles over 200 characters are rejected."""
        response = client.post("/api/tasks", json={"title": "x" * 201, "dueDate": "2026-12-31"})
        assert response.status_code == 422

    def test_task_invalid_due_date_rejected(self, client):
        """Test that dueDate must be a real ISO date."""
        response = client.post("/api/tasks", json={"title": "Check stock", "dueDate": "not-a-date"})
        assert response.status_code == 422

    def test_task_due_date_returned_as_iso(self, client):
        """Test that a valid dueDate round-trips as YYYY-MM-DD."""
        response = client.post("/api/tasks", json={"title": "Check stock", "dueDate": "2026-12-31"})
        assert response.status_code == 201
        task = response.json()
        assert task["dueDate"] == "2026-12-31"
        client.delete(f"/api/tasks/{task['id']}")


class TestCompression:
    """Large responses are gzip-compressed."""

    def test_orders_gzip(self, client):
        """Test that /api/orders is gzipped when the client accepts it."""
        response = client.get("/api/orders", headers={"Accept-Encoding": "gzip"})
        assert response.status_code == 200
        assert response.headers.get("content-encoding") == "gzip"


class TestReportFilters:
    """Report endpoints honour the global filter bar."""

    def test_monthly_trends_match_filtered_orders(self, client):
        """Test that monthly-trend order counts equal the filtered orders count."""
        orders = client.get("/api/orders?warehouse=Tokyo").json()
        trends = client.get("/api/reports/monthly-trends?warehouse=Tokyo").json()
        assert sum(m["order_count"] for m in trends) == len(orders)

    def test_quarterly_respects_quarter_filter(self, client):
        """Test that a quarter filter yields only that quarter."""
        data = client.get("/api/reports/quarterly?month=Q2-2025").json()
        assert [q["quarter"] for q in data] == ["Q2-2025"]

    def test_reports_unfiltered_cover_all_orders(self, client):
        """Test that unfiltered quarterly totals cover every order."""
        orders = client.get("/api/orders").json()
        quarterly = client.get("/api/reports/quarterly").json()
        assert sum(q["total_orders"] for q in quarterly) == len(orders)

    def test_reports_empty_when_nothing_matches(self, client):
        """Test that filters matching no orders return empty lists."""
        assert client.get("/api/reports/quarterly?month=2024-01").json() == []
        assert client.get("/api/reports/monthly-trends?month=2024-01").json() == []
