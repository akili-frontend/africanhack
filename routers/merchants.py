"""
Merchant management endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime

from data.store import store
from models.merchant import Merchant, MerchantCreate, MerchantUpdate
from utils.id_generator import generate_id
from utils.validators import validate_phone_number, normalize_phone_number

router = APIRouter(prefix="/api/merchants", tags=["Merchants"])


@router.get("/", response_model=List[dict])
async def list_merchants(active_only: bool = True):
    """
    List all merchants
    """
    merchants = store.get_all("merchants")
    
    if active_only:
        merchants = [m for m in merchants if m.get("is_active", True)]
    
    return merchants


@router.get("/{merchant_id}")
async def get_merchant(merchant_id: str):
    """
    Get a single merchant by ID
    """
    merchant = store.get("merchants", merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    return merchant


@router.post("/", status_code=201)
async def create_merchant(merchant: MerchantCreate):
    """
    Create a new merchant
    """
    # Validate phone number
    is_valid, error = validate_phone_number(merchant.phone_number)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    normalized_phone = normalize_phone_number(merchant.phone_number)
    
    merchant_id = generate_id("M")
    merchant_data = {
        "id": merchant_id,
        "name": merchant.name,
        "phone_number": normalized_phone,
        "email": merchant.email,
        "business_type": merchant.business_type,
        "location": merchant.location,
        "notification_preferences": merchant.notification_preferences.model_dump() if merchant.notification_preferences else {
            "sms": True,
            "voice": False,
            "high_value_voice_threshold": 100000
        },
        "total_orders": 0,
        "total_revenue": 0,
        "is_active": True,
        "created_at": datetime.now().isoformat()
    }
    
    created = store.create("merchants", merchant_id, merchant_data)
    return created


@router.put("/{merchant_id}")
async def update_merchant(merchant_id: str, merchant: MerchantUpdate):
    """
    Update an existing merchant
    """
    existing = store.get("merchants", merchant_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    update_data = merchant.model_dump(exclude_unset=True)
    
    if "phone_number" in update_data:
        update_data["phone_number"] = normalize_phone_number(update_data["phone_number"])
    
    if "notification_preferences" in update_data and update_data["notification_preferences"]:
        update_data["notification_preferences"] = update_data["notification_preferences"].model_dump()
    
    update_data["updated_at"] = datetime.now().isoformat()
    
    updated = store.update("merchants", merchant_id, update_data)
    return updated


@router.delete("/{merchant_id}")
async def delete_merchant(merchant_id: str):
    """
    Deactivate a merchant (soft delete)
    """
    existing = store.get("merchants", merchant_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    store.update("merchants", merchant_id, {
        "is_active": False,
        "updated_at": datetime.now().isoformat()
    })
    return {"message": "Merchant deactivated successfully"}


@router.get("/{merchant_id}/dashboard")
async def get_merchant_dashboard(merchant_id: str):
    """
    Get merchant dashboard summary
    """
    merchant = store.get("merchants", merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    # Get orders
    orders = store.get_orders_by_merchant(merchant_id)
    
    # Calculate stats
    pending_orders = [o for o in orders if o.get("status") == "pending"]
    processing_orders = [o for o in orders if o.get("status") in ["confirmed", "paid", "processing"]]
    completed_orders = [o for o in orders if o.get("status") == "delivered"]
    
    total_revenue = sum(
        o.get("total_amount", 0) 
        for o in orders 
        if o.get("status") in ["paid", "processing", "shipped", "delivered"]
    )
    
    # Get products
    products = store.find("products", {"merchant_id": merchant_id, "is_active": True})
    low_stock_products = [p for p in products if p.get("stock_quantity", 0) < 5]
    
    return {
        "merchant": merchant,
        "stats": {
            "total_orders": len(orders),
            "pending_orders": len(pending_orders),
            "processing_orders": len(processing_orders),
            "completed_orders": len(completed_orders),
            "total_revenue": total_revenue,
            "total_products": len(products),
            "low_stock_products": len(low_stock_products)
        },
        "recent_orders": sorted(orders, key=lambda x: x.get("created_at", ""), reverse=True)[:5],
        "low_stock_alerts": low_stock_products
    }


@router.patch("/{merchant_id}/notifications")
async def update_notification_preferences(
    merchant_id: str,
    sms: Optional[bool] = None,
    voice: Optional[bool] = None,
    high_value_threshold: Optional[int] = None
):
    """
    Update merchant notification preferences
    """
    merchant = store.get("merchants", merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    prefs = merchant.get("notification_preferences", {})
    
    if sms is not None:
        prefs["sms"] = sms
    if voice is not None:
        prefs["voice"] = voice
    if high_value_threshold is not None:
        prefs["high_value_voice_threshold"] = high_value_threshold
    
    updated = store.update("merchants", merchant_id, {
        "notification_preferences": prefs,
        "updated_at": datetime.now().isoformat()
    })
    return updated


@router.get("/{merchant_id}/products")
async def get_merchant_products(merchant_id: str, active_only: bool = True):
    """
    Get all products for a merchant
    """
    merchant = store.get("merchants", merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    products = store.find("products", {"merchant_id": merchant_id})
    
    if active_only:
        products = [p for p in products if p.get("is_active", True)]
    
    return {
        "merchant": merchant,
        "products": products,
        "count": len(products)
    }
