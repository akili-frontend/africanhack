"""
Campaign and recommendation endpoints
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
from pydantic import BaseModel

from data.store import store
from services.campaign_service import campaign_service
from services.recommendation_service import recommendation_service

router = APIRouter(prefix="/api/campaigns", tags=["Campaigns"])


class CampaignCreate(BaseModel):
    name: str
    merchant_id: str
    message_template: str
    target_filters: Optional[dict] = None


class ProductCampaignCreate(BaseModel):
    name: str
    merchant_id: str
    product_ids: List[str]
    custom_intro: Optional[str] = None


@router.post("/")
async def create_campaign(campaign: CampaignCreate):
    """
    Create a new marketing campaign
    """
    merchant = store.get("merchants", campaign.merchant_id)
    if not merchant:
        raise HTTPException(status_code=400, detail="Merchant not found")
    
    created = campaign_service.create_campaign(
        name=campaign.name,
        merchant_id=campaign.merchant_id,
        message_template=campaign.message_template,
        target_filters=campaign.target_filters
    )
    
    return created


@router.post("/product-promo")
async def create_product_campaign(campaign: ProductCampaignCreate):
    """
    Create a product promotion campaign
    
    Automatically formats message with product details and ordering instructions
    """
    merchant = store.get("merchants", campaign.merchant_id)
    if not merchant:
        raise HTTPException(status_code=400, detail="Merchant not found")
    
    try:
        created = campaign_service.create_product_campaign(
            name=campaign.name,
            merchant_id=campaign.merchant_id,
            product_ids=campaign.product_ids,
            custom_intro=campaign.custom_intro
        )
        return created
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/")
async def list_campaigns(
    merchant_id: Optional[str] = None,
    status: Optional[str] = None
):
    """
    List all campaigns
    """
    campaigns = store.get_all("campaigns")
    
    if merchant_id:
        campaigns = [c for c in campaigns if c.get("merchant_id") == merchant_id]
    
    if status:
        campaigns = [c for c in campaigns if c.get("status") == status]
    
    campaigns.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return {
        "campaigns": campaigns,
        "count": len(campaigns)
    }


@router.get("/{campaign_id}")
async def get_campaign(campaign_id: str):
    """
    Get campaign details
    """
    campaign = store.get("campaigns", campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.get("/{campaign_id}/preview")
async def preview_campaign(campaign_id: str):
    """
    Preview campaign recipients and message
    """
    campaign = store.get("campaigns", campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    recipients = campaign_service.get_target_recipients(campaign)
    
    return {
        "campaign_id": campaign_id,
        "message": campaign.get("message_template"),
        "message_length": len(campaign.get("message_template", "")),
        "recipients_count": len(recipients),
        "recipients_preview": recipients[:10],
        "sms_parts": (len(campaign.get("message_template", "")) // 160) + 1
    }


@router.post("/{campaign_id}/send")
async def send_campaign(campaign_id: str, background_tasks: BackgroundTasks):
    """
    Execute campaign - send to all recipients
    """
    campaign = store.get("campaigns", campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if campaign.get("status") == "completed":
        raise HTTPException(status_code=400, detail="Campaign already completed")
    
    if campaign.get("status") == "running":
        raise HTTPException(status_code=400, detail="Campaign already running")
    
    # Execute in background for large campaigns
    result = campaign_service.execute_campaign(campaign_id)
    
    return result


@router.get("/{campaign_id}/stats")
async def get_campaign_stats(campaign_id: str):
    """
    Get campaign statistics
    """
    try:
        stats = campaign_service.get_campaign_stats(campaign_id)
        return stats
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== Recommendation Endpoints ====================

@router.post("/recommendations/process-order/{order_id}")
async def create_order_recommendation(order_id: str):
    """
    Create post-purchase recommendation for an order
    
    This should be called after payment confirmation.
    The recommendation will be sent after a delay (default 30 min).
    """
    order = store.get("orders", order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    recommendation = recommendation_service.create_recommendation(order)
    
    if not recommendation:
        return {"message": "No recommendations available for this order"}
    
    return {
        "recommendation_id": recommendation["id"],
        "category": recommendation["category_name"],
        "products_count": len(recommendation.get("recommended_products", [])),
        "scheduled_send_at": recommendation.get("scheduled_send_at")
    }


@router.post("/recommendations/send-pending")
async def send_pending_recommendations():
    """
    Send all pending recommendations that are due
    
    This endpoint should be called periodically (e.g., every 5 minutes)
    by a cron job or scheduler.
    """
    results = recommendation_service.send_pending_recommendations()
    
    return {
        "processed": len(results),
        "results": results
    }


@router.get("/recommendations/customer/{phone_number}")
async def get_customer_recommendations(phone_number: str):
    """
    Get recommendation history for a customer
    """
    from utils.validators import normalize_phone_number
    
    normalized = normalize_phone_number(phone_number)
    recommendations = recommendation_service.get_customer_recommendations(normalized)
    
    return {
        "phone_number": normalized,
        "recommendations": recommendations,
        "count": len(recommendations)
    }


@router.post("/recommendations/{recommendation_id}/send")
async def send_recommendation_now(recommendation_id: str):
    """
    Send a specific recommendation immediately
    """
    recommendation = store.get("recommendations", recommendation_id)
    if not recommendation:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    result = recommendation_service.send_recommendation(recommendation)
    
    if result.get("success"):
        return result
    else:
        raise HTTPException(status_code=400, detail=result.get("error"))
