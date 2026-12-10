import os
from datetime import date, datetime, timedelta
from uuid import uuid4
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from typing import List, Literal, Optional
from pydantic import BaseModel, Field
from mock_data import inventory_items, orders, demand_forecasts, backlog_items, spending_summary, monthly_spending, category_spending, recent_transactions, purchase_orders, restocking_orders

app = FastAPI(title="Factory Inventory Management System")

# Quarter mapping for date filtering
QUARTER_MAP = {
    'Q1-2025': ['2025-01', '2025-02', '2025-03'],
    'Q2-2025': ['2025-04', '2025-05', '2025-06'],
    'Q3-2025': ['2025-07', '2025-08', '2025-09'],
    'Q4-2025': ['2025-10', '2025-11', '2025-12']
}

def filter_by_month(items: list, month: Optional[str]) -> list:
    """Filter items by month/quarter based on order_date field"""
    if not month or month == 'all':
        return items

    if month.startswith('Q'):
        # Handle quarters
        if month in QUARTER_MAP:
            months = QUARTER_MAP[month]
            month_set = set(months)
            return [item for item in items if item.get('order_date', '')[:7] in month_set]
    else:
        # Direct month match on the YYYY-MM prefix ('2' must not match '2025-02-12')
        return [item for item in items if item.get('order_date', '')[:7] == month]

    return items

def apply_filters(items: list, warehouse: Optional[str] = None, category: Optional[str] = None,
                 status: Optional[str] = None) -> list:
    """Apply common filters to a list of items"""
    filtered = items

    if warehouse and warehouse != 'all':
        filtered = [item for item in filtered if item.get('warehouse') == warehouse]

    if category and category != 'all':
        filtered = [item for item in filtered if item.get('category', '').lower() == category.lower()]

    if status and status != 'all':
        filtered = [item for item in filtered if item.get('status', '').lower() == status.lower()]

    return filtered

app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS middleware
# Only the Vite dev frontend may call the API from a browser. Override with a
# comma-separated ALLOWED_ORIGINS env var when serving the frontend elsewhere.
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)

# Input bounds: reject absurd values with a 422 instead of overflowing into a 500
# or letting the in-memory lists grow without limit.
MAX_QUANTITY = 1_000_000
MAX_MONEY = 1_000_000_000
MAX_TASKS = 1000
MAX_PAGE_SIZE = 1000

# Data models
class InventoryItem(BaseModel):
    id: str
    sku: str
    name: str
    category: str
    warehouse: str
    quantity_on_hand: int
    reorder_point: int
    unit_cost: float
    location: str
    last_updated: str

class Order(BaseModel):
    id: str
    order_number: str
    customer: str
    items: List[dict]
    status: str
    order_date: str
    expected_delivery: str
    total_value: float
    actual_delivery: Optional[str] = None
    warehouse: Optional[str] = None
    category: Optional[str] = None

class DemandForecast(BaseModel):
    id: str
    item_sku: str
    item_name: str
    current_demand: int
    forecasted_demand: int
    trend: str
    period: str
    unit_cost: float
    lead_time_days: int

class BacklogItem(BaseModel):
    id: str
    order_id: str
    item_sku: str
    item_name: str
    quantity_needed: int
    quantity_available: int
    days_delayed: int
    priority: str
    has_purchase_order: Optional[bool] = False
    purchase_order_id: Optional[str] = None

class PurchaseOrder(BaseModel):
    id: str
    backlog_item_id: str
    supplier_name: str
    quantity: int
    unit_cost: float
    expected_delivery_date: str
    status: str
    created_date: str
    notes: Optional[str] = None

class CreatePurchaseOrderRequest(BaseModel):
    backlog_item_id: str
    supplier_name: str = Field(min_length=1, max_length=200)
    quantity: int = Field(gt=0, le=MAX_QUANTITY)
    unit_cost: float = Field(ge=0, le=MAX_MONEY, allow_inf_nan=False)
    expected_delivery_date: date
    notes: Optional[str] = Field(default=None, max_length=2000)

class RestockRecommendation(BaseModel):
    item_sku: str
    item_name: str
    trend: str
    demand_gap: int
    recommended_quantity: int
    unit_cost: float
    line_total: float
    lead_time_days: int
    fully_funded: bool

class RestockRecommendationResponse(BaseModel):
    budget: float
    total_cost: float
    remaining_budget: float
    full_restock_cost: float
    items: List[RestockRecommendation]

class RestockOrderLine(BaseModel):
    item_sku: str
    quantity: int = Field(gt=0, le=MAX_QUANTITY)

class CreateRestockOrderRequest(BaseModel):
    budget: float = Field(ge=0, le=MAX_MONEY, allow_inf_nan=False)
    items: List[RestockOrderLine] = Field(min_length=1, max_length=500)

class RestockOrderItem(BaseModel):
    item_sku: str
    item_name: str
    quantity: int
    unit_cost: float
    line_total: float
    lead_time_days: int

class RestockOrder(BaseModel):
    id: str
    order_number: str
    status: str
    submitted_date: str
    expected_delivery: str
    lead_time_days: int
    budget: float
    total_cost: float
    items: List[RestockOrderItem]

TREND_PRIORITY = {'increasing': 0, 'stable': 1, 'decreasing': 2}

def build_restock_recommendations(forecasts: list, budget: float) -> dict:
    """Greedy restock plan: rank by trend (increasing first) then by demand gap,
    fund each item's full gap while the budget allows, partially fund the item
    that exhausts it, and keep going so cheaper items can use leftover budget."""
    candidates = []
    for f in forecasts:
        gap = f['forecasted_demand'] - f['current_demand']
        if gap > 0:
            candidates.append((f, gap))
    candidates.sort(key=lambda c: (TREND_PRIORITY.get(c[0]['trend'].lower(), 3), -c[1], c[0]['item_sku']))

    remaining = budget
    items = []
    for f, gap in candidates:
        unit_cost = f['unit_cost']
        # Small epsilon guards against float error (e.g. 99.99999 / 3.25)
        qty = min(gap, int(remaining / unit_cost + 1e-9))
        if qty <= 0:
            continue
        line_total = round(qty * unit_cost, 2)
        remaining = round(remaining - line_total, 2)
        items.append({
            'item_sku': f['item_sku'],
            'item_name': f['item_name'],
            'trend': f['trend'],
            'demand_gap': gap,
            'recommended_quantity': qty,
            'unit_cost': unit_cost,
            'line_total': line_total,
            'lead_time_days': f['lead_time_days'],
            'fully_funded': qty == gap,
        })

    return {
        'budget': budget,
        'total_cost': round(sum(i['line_total'] for i in items), 2),
        'remaining_budget': remaining,
        'full_restock_cost': round(sum(gap * f['unit_cost'] for f, gap in candidates), 2),
        'items': items,
    }

# API endpoints
@app.get("/")
def root():
    return {"message": "Factory Inventory Management System API", "version": "1.0.0"}

@app.get("/api/inventory", response_model=List[InventoryItem])
def get_inventory(
    warehouse: Optional[str] = None,
    category: Optional[str] = None
):
    """Get all inventory items with optional filtering"""
    return apply_filters(inventory_items, warehouse, category)

@app.get("/api/inventory/{item_id}", response_model=InventoryItem)
def get_inventory_item(item_id: str):
    """Get a specific inventory item"""
    item = next((item for item in inventory_items if item["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.get("/api/orders", response_model=List[Order])
def get_orders(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None,
    limit: Optional[int] = Query(default=None, ge=1, le=MAX_PAGE_SIZE),
    offset: int = Query(default=0, ge=0),
):
    """Get orders with optional filtering. Pass limit/offset to page through
    large result sets; without limit, all matching orders are returned."""
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)
    if limit is None:
        return filtered_orders[offset:]
    return filtered_orders[offset:offset + limit]

@app.get("/api/orders/{order_id}", response_model=Order)
def get_order(order_id: str):
    """Get a specific order"""
    order = next((order for order in orders if order["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/api/demand", response_model=List[DemandForecast])
def get_demand_forecasts():
    """Get demand forecasts"""
    return demand_forecasts

@app.get("/api/backlog", response_model=List[BacklogItem])
def get_backlog():
    """Get backlog items with purchase order status"""
    # Add has_purchase_order flag to each backlog item
    result = []
    for item in backlog_items:
        item_dict = dict(item)
        # Check if this backlog item has a purchase order
        po = find_purchase_order_for_backlog(item["id"])
        item_dict["has_purchase_order"] = po is not None
        item_dict["purchase_order_id"] = po["id"] if po else None
        result.append(item_dict)
    return result

def find_purchase_order_for_backlog(backlog_item_id: str) -> Optional[dict]:
    return next((po for po in purchase_orders if po["backlog_item_id"] == backlog_item_id), None)

@app.get("/api/purchase-orders", response_model=List[PurchaseOrder])
def get_purchase_orders():
    """Get all purchase orders"""
    return purchase_orders

@app.get("/api/purchase-orders/{po_id}", response_model=PurchaseOrder)
def get_purchase_order(po_id: str):
    """Get a single purchase order"""
    po = next((p for p in purchase_orders if p["id"] == po_id), None)
    if po is None:
        raise HTTPException(status_code=404, detail=f"Purchase order {po_id} not found")
    return po

@app.post("/api/purchase-orders", response_model=PurchaseOrder, status_code=201)
def create_purchase_order(request: CreatePurchaseOrderRequest):
    """Create a purchase order for a backlog item (one per item)"""
    if not any(b["id"] == request.backlog_item_id for b in backlog_items):
        raise HTTPException(status_code=404, detail=f"Backlog item {request.backlog_item_id} not found")
    if find_purchase_order_for_backlog(request.backlog_item_id):
        raise HTTPException(status_code=409, detail="Backlog item already has a purchase order")
    if request.expected_delivery_date < date.today():
        raise HTTPException(status_code=400, detail="Expected delivery date cannot be in the past")

    po = {
        **request.model_dump(),
        "id": f"PO-{len(purchase_orders) + 1:04d}",
        "expected_delivery_date": request.expected_delivery_date.isoformat(),
        "status": "Pending",
        "created_date": date.today().isoformat(),
    }
    purchase_orders.append(po)
    return po

@app.get("/api/restocking/recommendations", response_model=RestockRecommendationResponse)
def get_restock_recommendations(budget: float = Query(ge=0, le=MAX_MONEY, allow_inf_nan=False)):
    """Recommend items to restock from the demand forecast within a budget"""
    return build_restock_recommendations(demand_forecasts, budget)

@app.get("/api/restocking/orders", response_model=List[RestockOrder])
def get_restock_orders():
    """List submitted restocking orders, newest first"""
    return list(reversed(restocking_orders))

@app.post("/api/restocking/orders", response_model=RestockOrder, status_code=201)
def create_restock_order(request: CreateRestockOrderRequest):
    """Submit a restocking order. Prices and lead times come from server data,
    not the client, and the total must fit within the stated budget."""
    forecasts_by_sku = {f['item_sku']: f for f in demand_forecasts}

    skus = [line.item_sku for line in request.items]
    if len(skus) != len(set(skus)):
        raise HTTPException(status_code=400, detail="Duplicate SKUs in order")

    order_items = []
    for line in request.items:
        forecast = forecasts_by_sku.get(line.item_sku)
        if not forecast:
            raise HTTPException(status_code=400, detail=f"Unknown SKU: {line.item_sku}")
        order_items.append({
            'item_sku': line.item_sku,
            'item_name': forecast['item_name'],
            'quantity': line.quantity,
            'unit_cost': forecast['unit_cost'],
            'line_total': round(line.quantity * forecast['unit_cost'], 2),
            'lead_time_days': forecast['lead_time_days'],
        })

    total_cost = round(sum(i['line_total'] for i in order_items), 2)
    if total_cost > request.budget:
        raise HTTPException(status_code=400, detail=f"Order total {total_cost} exceeds budget {request.budget}")

    lead_time_days = max(i['lead_time_days'] for i in order_items)
    submitted = datetime.now().replace(microsecond=0)
    order = {
        'id': str(uuid4()),
        'order_number': f"RST-{len(restocking_orders) + 1:04d}",
        'status': 'Submitted',
        'submitted_date': submitted.isoformat(),
        'expected_delivery': (submitted + timedelta(days=lead_time_days)).isoformat(),
        'lead_time_days': lead_time_days,
        'budget': request.budget,
        'total_cost': total_cost,
        'items': order_items,
    }
    restocking_orders.append(order)
    return order

@app.get("/api/dashboard/summary")
def get_dashboard_summary(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get summary statistics for dashboard with optional filtering"""
    # Filter inventory
    filtered_inventory = apply_filters(inventory_items, warehouse, category)

    # Filter orders
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)

    total_inventory_value = sum(item["quantity_on_hand"] * item["unit_cost"] for item in filtered_inventory)
    low_stock_items = len([item for item in filtered_inventory if item["quantity_on_hand"] <= item["reorder_point"]])
    pending_orders = len([order for order in filtered_orders if order["status"] in ["Processing", "Backordered"]])
    total_backlog_items = len(backlog_items)

    return {
        "total_inventory_value": round(total_inventory_value, 2),
        "low_stock_items": low_stock_items,
        "pending_orders": pending_orders,
        "total_backlog_items": total_backlog_items,
        "total_orders_value": sum(order["total_value"] for order in filtered_orders)
    }

@app.get("/api/spending/summary")
def get_spending_summary():
    """Get spending summary statistics"""
    return spending_summary

@app.get("/api/spending/monthly")
def get_monthly_spending():
    """Get monthly spending breakdown"""
    return monthly_spending

@app.get("/api/spending/categories")
def get_category_spending():
    """Get spending by category"""
    return category_spending

@app.get("/api/spending/transactions")
def get_recent_transactions():
    """Get recent transactions"""
    return recent_transactions

class QuarterlyReport(BaseModel):
    quarter: str
    total_orders: int
    total_revenue: float
    delivered_orders: int
    avg_order_value: float
    fulfillment_rate: float


class MonthlyTrend(BaseModel):
    month: str
    order_count: int
    revenue: float
    delivered_count: int


def filtered_report_orders(warehouse: Optional[str], category: Optional[str],
                           status: Optional[str], month: Optional[str]) -> list:
    """Orders matching the global filter bar, same semantics as /api/orders."""
    filtered = apply_filters(orders, warehouse, category, status)
    return filter_by_month(filtered, month)


def quarter_for_date(order_date: str) -> Optional[str]:
    """Map 'YYYY-MM-DD' to 'Qn-YYYY', or None if the date is malformed."""
    try:
        year, month = int(order_date[:4]), int(order_date[5:7])
    except (ValueError, TypeError):
        return None
    if not 1 <= month <= 12:
        return None
    return f"Q{(month - 1) // 3 + 1}-{year}"


@app.get("/api/reports/quarterly", response_model=List[QuarterlyReport])
def get_quarterly_reports(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None,
):
    """Get quarterly performance reports, honouring the global filters"""
    # Calculate quarterly statistics from orders
    quarters = {}

    for order in filtered_report_orders(warehouse, category, status, month):
        quarter = quarter_for_date(order.get('order_date', ''))
        if quarter is None:
            continue

        if quarter not in quarters:
            quarters[quarter] = {
                'quarter': quarter,
                'total_orders': 0,
                'total_revenue': 0,
                'delivered_orders': 0,
                'avg_order_value': 0
            }

        quarters[quarter]['total_orders'] += 1
        quarters[quarter]['total_revenue'] += order.get('total_value', 0)
        if order.get('status') == 'Delivered':
            quarters[quarter]['delivered_orders'] += 1

    # Calculate averages and fulfillment rate
    result = []
    for q, data in quarters.items():
        if data['total_orders'] > 0:
            data['avg_order_value'] = round(data['total_revenue'] / data['total_orders'], 2)
            data['fulfillment_rate'] = round((data['delivered_orders'] / data['total_orders']) * 100, 1)
        result.append(data)

    # Sort chronologically: 'Q1-2026' must come after 'Q4-2025'
    result.sort(key=lambda x: (x['quarter'][3:], x['quarter'][:2]))
    return result

@app.get("/api/reports/monthly-trends", response_model=List[MonthlyTrend])
def get_monthly_trends(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None,
):
    """Get month-over-month trends, honouring the global filters"""
    months = {}

    for order in filtered_report_orders(warehouse, category, status, month):
        order_date = order.get('order_date', '')
        if not order_date:
            continue

        # Extract month (format: YYYY-MM-DD)
        month = order_date[:7]  # Gets YYYY-MM

        if month not in months:
            months[month] = {
                'month': month,
                'order_count': 0,
                'revenue': 0,
                'delivered_count': 0
            }

        months[month]['order_count'] += 1
        months[month]['revenue'] += order.get('total_value', 0)
        if order.get('status') == 'Delivered':
            months[month]['delivered_count'] += 1

    # Convert to list and sort
    result = list(months.values())
    result.sort(key=lambda x: x['month'])
    return result


# Tasks (in-memory, reset on server restart)
class CreateTaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    priority: Literal["high", "medium", "low"] = "medium"
    dueDate: date


class Task(CreateTaskRequest):
    id: str
    status: Literal["pending", "completed"] = "pending"


tasks: List[dict] = []


def find_task(task_id: str) -> dict:
    task = next((t for t in tasks if t["id"] == task_id), None)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.get("/api/tasks", response_model=List[Task])
def get_tasks():
    """Get all tasks created through the API"""
    return tasks


@app.post("/api/tasks", response_model=Task, status_code=201)
def create_task(request: CreateTaskRequest):
    """Create a task; newest tasks come first"""
    if len(tasks) >= MAX_TASKS:
        raise HTTPException(status_code=409, detail=f"Task limit of {MAX_TASKS} reached")
    task = {"id": f"task-{uuid4().hex[:8]}", "status": "pending", **request.model_dump(mode="json")}
    tasks.insert(0, task)
    return task


@app.patch("/api/tasks/{task_id}", response_model=Task)
def toggle_task(task_id: str):
    """Toggle a task between pending and completed"""
    task = find_task(task_id)
    task["status"] = "completed" if task["status"] == "pending" else "pending"
    return task


@app.delete("/api/tasks/{task_id}", response_model=Task)
def delete_task(task_id: str):
    """Delete a task and return it"""
    task = find_task(task_id)
    tasks.remove(task)
    return task


if __name__ == "__main__":
    import uvicorn
    # Bind to loopback by default so the unauthenticated API isn't exposed on
    # the LAN. Set HOST=0.0.0.0 explicitly to opt in to network access.
    uvicorn.run(app, host=os.environ.get("HOST", "127.0.0.1"), port=8001)
