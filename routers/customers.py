"""
Customer management endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime

from data.store import store
from models.customer import Customer, CustomerCreate, CustomerUpdate
from utils.id_generator import generate_id
from utils.validators import validate_phone_number, normalize_phone_number

router = APIRouter(prefix="/api/customers", tags=["Customers"])


@router.get("/", response_model=List[dict])
async def list_customers(
    location: Optional[str] = Query(None, description="Filter by location"),
    limit: int = Query(50, le=100)
):
    """
    List all customers with optional filters
    """
    customers = store.get_all("customers")
    
    if location:
        customers = [c for c in customers if c.get("location") == location]
    
    # Exclude blocked customers by default
    customers = [c for c in customers if not c.get("is_blocked", False)]
    
    return customers[:limit]


@router.get("/{customer_id}")
async def get_customer(customer_id: str):
    """
    Get a single customer by ID
    """
    customer = store.get("customers", customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.get("/phone/{phone_number}")
async def get_customer_by_phone(phone_number: str):
    """
    Get customer by phone number
    """
    normalized = normalize_phone_number(phone_number)
    customer = store.get_customer_by_phone(normalized)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.post("/", status_code=201)
async def create_customer(customer: CustomerCreate):
    """
    Create a new customer or return existing
    """
    # Validate phone number
    is_valid, error = validate_phone_number(customer.phone_number)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    normalized_phone = normalize_phone_number(customer.phone_number)
    
    # Check if customer already exists
    existing = store.get_customer_by_phone(normalized_phone)
    if existing:
        return existing  # Return existing customer
    
    customer_id = generate_id("C")
    customer_data = {
        "id": customer_id,
        "phone_number": normalized_phone,
        "name": customer.name,
        "preferred_language": customer.preferred_language,
        "location": customer.location,
        "loyalty_points": 0,
        "total_orders": 0,
        "total_spent": 0,
        "first_order_completed": False,
        "is_blocked": False,
        "created_at": datetime.now().isoformat()
    }
    
    created = store.create("customers", customer_id, customer_data)
    return created


@router.put("/{customer_id}")
async def update_customer(customer_id: str, customer: CustomerUpdate):
    """
    Update an existing customer
    """
    existing = store.get("customers", customer_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    update_data = customer.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now().isoformat()
    
    updated = store.update("customers", customer_id, update_data)
    return updated


@router.post("/phone/{phone_number}/get-or-create")
async def get_or_create_customer(phone_number: str, name: Optional[str] = None):
    """
    Get existing customer or create new one by phone number
    Useful for USSD/SMS flows where customer may not exist
    """
    is_valid, error = validate_phone_number(phone_number)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    normalized_phone = normalize_phone_number(phone_number)
    
    existing = store.get_customer_by_phone(normalized_phone)
    if existing:
        return {"customer": existing, "is_new": False}
    
    # Create new customer
    customer_id = generate_id("C")
    customer_data = {
        "id": customer_id,
        "phone_number": normalized_phone,
        "name": name,
        "preferred_language": "sw",
        "loyalty_points": 0,
        "total_orders": 0,
        "total_spent": 0,
        "first_order_completed": False,
        "is_blocked": False,
        "created_at": datetime.now().isoformat()
    }
    
    created = store.create("customers", customer_id, customer_data)
    return {"customer": created, "is_new": True}


@router.patch("/{customer_id}/block")
async def block_customer(customer_id: str, reason: Optional[str] = None):
    """
    Block a customer (fraud prevention)
    """
    existing = store.get("customers", customer_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    updated = store.update("customers", customer_id, {
        "is_blocked": True,
        "block_reason": reason,
        "updated_at": datetime.now().isoformat()
    })
    return updated


@router.patch("/{customer_id}/unblock")
async def unblock_customer(customer_id: str):
    """
    Unblock a customer
    """
    existing = store.get("customers", customer_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    updated = store.update("customers", customer_id, {
        "is_blocked": False,
        "block_reason": None,
        "updated_at": datetime.now().isoformat()
    })
    return updated


@router.get("/{customer_id}/orders")
async def get_customer_orders(customer_id: str, limit: int = 10):
    """
    Get all orders for a customer
    """
    customer = store.get("customers", customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    orders = store.get_orders_by_customer(customer_id)
    orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return {
        "customer": customer,
        "orders": orders[:limit],
        "total_orders": len(orders)
    }


@router.get("/{customer_id}/stats")
async def get_customer_stats(customer_id: str):
    """
    Get customer statistics
    """
    customer = store.get("customers", customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    orders = store.get_orders_by_customer(customer_id)
    paid_orders = [o for o in orders if o.get("status") == "paid"]
    
    total_spent = sum(o.get("total_amount", 0) for o in paid_orders)
    
    # Get incentives
    incentives = store.find("incentives", {"customer_id": customer_id})
    total_rewards = sum(i.get("amount", 0) for i in incentives if i.get("status") == "sent")
    
    return {
        "customer_id": customer_id,
        "total_orders": len(orders),
        "completed_orders": len(paid_orders),
        "total_spent": total_spent,
        "loyalty_points": customer.get("loyalty_points", 0),
        "total_rewards_earned": total_rewards,
        "is_first_time_buyer": not customer.get("first_order_completed", False)
    }
