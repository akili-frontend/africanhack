"""
Incentive management endpoints
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional

from data.store import store
from services.incentive_service import incentive_service
from utils.validators import normalize_phone_number

router = APIRouter(prefix="/api/incentives", tags=["Incentives"])


@router.post("/process-order/{order_id}")
async def process_order_incentives(order_id: str, background_tasks: BackgroundTasks):
    """
    Process and send all applicable incentives for an order
    
    This should be called after payment confirmation.
    """
    order = store.get("orders", order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.get("status") not in ["paid", "processing", "shipped", "delivered"]:
        raise HTTPException(
            status_code=400,
            detail="Incentives only processed for paid orders"
        )
    
    # Process incentives in background
    incentives = incentive_service.process_order_incentives(order)
    
    return {
        "order_id": order_id,
        "incentives_created": len(incentives),
        "incentives": incentives
    }


@router.get("/customer/{phone_number}")
async def get_customer_incentives(phone_number: str):
    """
    Get all incentives for a customer
    """
    normalized = normalize_phone_number(phone_number)
    incentives = incentive_service.get_customer_incentives(normalized)
    
    return {
        "phone_number": normalized,
        "incentives": incentives,
        "count": len(incentives)
    }


@router.get("/customer/{phone_number}/stats")
async def get_customer_incentive_stats(phone_number: str):
    """
    Get incentive statistics for a customer
    """
    normalized = normalize_phone_number(phone_number)
    stats = incentive_service.get_incentive_stats(normalized)
    
    return {
        "phone_number": normalized,
        **stats
    }


@router.get("/fraud-check/{phone_number}")
async def check_fraud_limits(phone_number: str):
    """
    Check fraud limits for a customer
    """
    normalized = normalize_phone_number(phone_number)
    fraud_record = store.get_fraud_record(normalized)
    
    if not fraud_record:
        return {
            "phone_number": normalized,
            "has_record": False,
            "limits_ok": True
        }
    
    from config import settings
    
    return {
        "phone_number": normalized,
        "has_record": True,
        "daily_airtime_total": fraud_record.get("daily_airtime_total", 0),
        "daily_airtime_limit": settings.MAX_DAILY_AIRTIME_PER_CUSTOMER,
        "daily_incentive_count": fraud_record.get("daily_incentive_count", 0),
        "daily_incentive_limit": settings.MAX_INCENTIVES_PER_DAY,
        "last_reset": fraud_record.get("last_reset_date"),
        "limits_ok": (
            fraud_record.get("daily_airtime_total", 0) < settings.MAX_DAILY_AIRTIME_PER_CUSTOMER and
            fraud_record.get("daily_incentive_count", 0) < settings.MAX_INCENTIVES_PER_DAY
        )
    }


@router.post("/send-manual")
async def send_manual_incentive(
    phone_number: str,
    amount: int,
    reason: str = "manual_reward"
):
    """
    Manually send airtime incentive to a customer
    
    For admin/support use cases
    """
    if amount <= 0 or amount > 10000:
        raise HTTPException(
            status_code=400,
            detail="Amount must be between 1 and 10,000 TZS"
        )
    
    normalized = normalize_phone_number(phone_number)
    
    # Check fraud limits
    fraud_record = store.get_fraud_record(normalized)
    from config import settings
    
    if fraud_record:
        if fraud_record.get("daily_airtime_total", 0) + amount > settings.MAX_DAILY_AIRTIME_PER_CUSTOMER:
            raise HTTPException(
                status_code=400,
                detail="Would exceed daily airtime limit for customer"
            )
    
    from core.africastalking_client import at_client
    from utils.id_generator import generate_id
    from datetime import datetime
    
    # Create incentive record
    incentive_id = generate_id("INC")
    incentive = {
        "id": incentive_id,
        "customer_phone": normalized,
        "type": "airtime",
        "trigger": "manual",
        "reason": reason,
        "amount": amount,
        "currency": "TZS",
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    
    store.create("incentives", incentive_id, incentive)
    
    # Send airtime
    result = at_client.send_airtime(normalized, amount, "TZS")
    
    if result.get("success"):
        store.update("incentives", incentive_id, {
            "status": "sent",
            "sent_at": datetime.now().isoformat()
        })
        
        # Send notification
        at_client.send_sms(
            f"🎁 You've received TSh{amount:,} airtime from Duka Kuu! {reason}",
            [normalized]
        )
        
        return {"success": True, "incentive_id": incentive_id}
    else:
        store.update("incentives", incentive_id, {
            "status": "failed",
            "error_message": result.get("error")
        })
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send airtime: {result.get('error')}"
        )


@router.get("/")
async def list_recent_incentives(limit: int = 50):
    """
    List all recent incentives
    """
    incentives = store.get_all("incentives")
    
    # Sort by created_at descending
    incentives = sorted(
        incentives,
        key=lambda x: x.get("created_at", ""),
        reverse=True
    )
    
    # Calculate totals
    total_sent = sum(
        i.get("amount", 0)
        for i in incentives
        if i.get("status") == "sent"
    )
    
    return {
        "incentives": incentives[:limit],
        "total_count": len(incentives),
        "total_sent": total_sent
    }
