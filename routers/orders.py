"""
Order management endpoints
"""
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from typing import List, Optional
from datetime import datetime

from data.store import store
from models.order import Order, OrderCreate, OrderUpdate, OrderStatus, OrderItem
from utils.id_generator import generate_order_id, generate_payment_link
from utils.validators import normalize_phone_number

router = APIRouter(prefix="/api/orders", tags=["Orders"])


@router.get("/", response_model=List[dict])
async def list_orders(
    status: Optional[OrderStatus] = Query(None, description="Filter by status"),
    merchant_id: Optional[str] = Query(None, description="Filter by merchant"),
    customer_id: Optional[str] = Query(None, description="Filter by customer"),
    limit: int = Query(50, le=100)
):
    """
    List orders with optional filters
    """
    orders = store.get_all("orders")
    
    if status:
        orders = [o for o in orders if o.get("status") == status.value]
    
    if merchant_id:
        orders = [o for o in orders if o.get("merchant_id") == merchant_id]
    
    if customer_id:
        orders = [o for o in orders if o.get("customer_id") == customer_id]
    
    # Sort by created_at descending
    orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return orders[:limit]


@router.get("/{order_id}")
async def get_order(order_id: str):
    """
    Get a single order by ID
    """
    order = store.get("orders", order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.get("/track/{order_id}")
async def track_order(order_id: str):
    """
    Track order status - simplified view for customers
    """
    order = store.get("orders", order_id.upper())
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    status_progress = {
        "pending": 1,
        "confirmed": 2,
        "paid": 3,
        "processing": 4,
        "shipped": 5,
        "delivered": 6,
        "cancelled": 0
    }
    
    return {
        "order_id": order["id"],
        "status": order["status"],
        "status_label": order["status"].replace("_", " ").title(),
        "progress": status_progress.get(order["status"], 0),
        "total_steps": 6,
        "total_amount": order["total_amount"],
        "currency": order.get("currency", "TZS"),
        "items_count": len(order.get("items", [])),
        "created_at": order["created_at"],
        "updated_at": order.get("updated_at"),
        "sms_text": f"Order {order['id']}: {order['status'].upper()}. Total: TSh{order['total_amount']:,}"
    }


@router.post("/", status_code=201)
async def create_order(order: OrderCreate, background_tasks: BackgroundTasks):
    """
    Create a new order
    """
    # Validate customer
    customer = store.get("customers", order.customer_id)
    if not customer:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    # Validate merchant
    merchant = store.get("merchants", order.merchant_id)
    if not merchant:
        raise HTTPException(status_code=400, detail="Merchant not found")
    
    # Calculate total and validate products
    total_amount = 0
    validated_items = []
    
    for item in order.items:
        product = store.get("products", item.product_id)
        if not product:
            raise HTTPException(
                status_code=400,
                detail=f"Product {item.product_id} not found"
            )
        
        if product.get("stock_quantity", 0) < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product['name']}"
            )
        
        item_total = product["price"] * item.quantity
        validated_items.append({
            "product_id": item.product_id,
            "product_name": product["name"],
            "quantity": item.quantity,
            "unit_price": product["price"],
            "total_price": item_total
        })
        total_amount += item_total
    
    # Generate order ID and payment link
    order_id = generate_order_id()
    payment_link = generate_payment_link(order_id, total_amount, customer["phone_number"])
    
    order_data = {
        "id": order_id,
        "customer_id": order.customer_id,
        "customer_phone": customer["phone_number"],
        "merchant_id": order.merchant_id,
        "items": validated_items,
        "total_amount": total_amount,
        "currency": "TZS",
        "status": OrderStatus.PENDING.value,
        "payment_method": order.payment_method,
        "payment_link": payment_link,
        "delivery_address": order.delivery_address,
        "channel": order.channel,
        "created_at": datetime.now().isoformat()
    }
    
    created = store.create("orders", order_id, order_data)
    
    # Update product stock
    for item in validated_items:
        product = store.get("products", item["product_id"])
        new_stock = product["stock_quantity"] - item["quantity"]
        store.update("products", item["product_id"], {"stock_quantity": new_stock})
    
    return created


@router.patch("/{order_id}/status")
async def update_order_status(
    order_id: str,
    status: OrderStatus,
    payment_reference: Optional[str] = None
):
    """
    Update order status
    """
    order = store.get("orders", order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    update_data = {
        "status": status.value,
        "updated_at": datetime.now().isoformat()
    }
    
    if payment_reference:
        update_data["payment_reference"] = payment_reference
    
    updated = store.update("orders", order_id, update_data)
    return updated


@router.put("/{order_id}")
async def update_order(order_id: str, order: OrderUpdate):
    """
    Update order details
    """
    existing = store.get("orders", order_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Order not found")
    
    update_data = order.model_dump(exclude_unset=True)
    if "status" in update_data:
        update_data["status"] = update_data["status"].value
    update_data["updated_at"] = datetime.now().isoformat()
    
    updated = store.update("orders", order_id, update_data)
    return updated


@router.get("/customer/phone/{phone_number}")
async def get_orders_by_phone(phone_number: str, limit: int = 10):
    """
    Get orders by customer phone number
    """
    normalized_phone = normalize_phone_number(phone_number)
    customer = store.get_customer_by_phone(normalized_phone)
    
    if not customer:
        return {"orders": [], "count": 0}
    
    orders = store.get_orders_by_customer(customer["id"])
    orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return {
        "customer": customer,
        "orders": orders[:limit],
        "count": len(orders)
    }


@router.get("/merchant/{merchant_id}")
async def get_merchant_orders(
    merchant_id: str,
    status: Optional[OrderStatus] = None,
    limit: int = 50
):
    """
    Get orders for a merchant
    """
    orders = store.get_orders_by_merchant(merchant_id)
    
    if status:
        orders = [o for o in orders if o.get("status") == status.value]
    
    orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    # Calculate summary
    total_revenue = sum(o.get("total_amount", 0) for o in orders if o.get("status") == "paid")
    pending_count = len([o for o in orders if o.get("status") == "pending"])
    
    return {
        "orders": orders[:limit],
        "total_count": len(orders),
        "pending_count": pending_count,
        "total_revenue": total_revenue
    }


@router.post("/{order_id}/cancel")
async def cancel_order(order_id: str, reason: Optional[str] = None):
    """
    Cancel an order
    """
    order = store.get("orders", order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Only pending or confirmed orders can be cancelled
    if order["status"] not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel order with status: {order['status']}"
        )
    
    # Restore stock
    for item in order.get("items", []):
        product = store.get("products", item["product_id"])
        if product:
            new_stock = product["stock_quantity"] + item["quantity"]
            store.update("products", item["product_id"], {"stock_quantity": new_stock})
    
    update_data = {
        "status": OrderStatus.CANCELLED.value,
        "cancel_reason": reason,
        "updated_at": datetime.now().isoformat()
    }
    
    updated = store.update("orders", order_id, update_data)
    return updated


@router.get("/{order_id}/payment-link")
async def get_payment_link(order_id: str):
    """
    Get or regenerate payment link for an order
    """
    order = store.get("orders", order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order["status"] != "pending":
        raise HTTPException(
            status_code=400,
            detail="Payment link only available for pending orders"
        )
    
    # Regenerate if not exists
    if not order.get("payment_link"):
        payment_link = generate_payment_link(
            order_id,
            order["total_amount"],
            order["customer_phone"]
        )
        store.update("orders", order_id, {"payment_link": payment_link})
        order["payment_link"] = payment_link
    
    return {
        "order_id": order_id,
        "payment_link": order["payment_link"],
        "amount": order["total_amount"],
        "currency": order.get("currency", "TZS"),
        "sms_text": f"Pay TSh{order['total_amount']:,} for Order #{order_id}. Link: {order['payment_link']}"
    }
