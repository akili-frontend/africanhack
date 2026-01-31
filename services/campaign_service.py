"""
Campaign Service - Bulk promotional messaging
"""
from datetime import datetime
from typing import Dict, List, Optional

from data.store import store
from core.africastalking_client import at_client
from config import settings
from utils.id_generator import generate_id


class CampaignService:
    """
    Marketing campaign management
    
    Supports:
    - Bulk SMS campaigns
    - Product promotions
    - Targeted messaging based on customer segments
    """
    
    def __init__(self):
        pass
    
    def create_campaign(
        self,
        name: str,
        merchant_id: str,
        message_template: str,
        target_filters: Optional[Dict] = None
    ) -> Dict:
        """
        Create a new marketing campaign
        
        Args:
            name: Campaign name
            merchant_id: Merchant ID
            message_template: Message template with {placeholders}
            target_filters: Optional filters for targeting
        
        Returns:
            Created campaign
        """
        campaign_id = generate_id("CAMP")
        
        campaign = {
            "id": campaign_id,
            "name": name,
            "merchant_id": merchant_id,
            "type": "sms",
            "message_template": message_template,
            "target_filters": target_filters or {},
            "recipients": [],
            "recipients_count": 0,
            "sent_count": 0,
            "failed_count": 0,
            "status": "draft",
            "created_at": datetime.now().isoformat()
        }
        
        store.create("campaigns", campaign_id, campaign)
        return campaign
    
    def create_product_campaign(
        self,
        name: str,
        merchant_id: str,
        product_ids: List[str],
        custom_intro: Optional[str] = None
    ) -> Dict:
        """
        Create a product promotion campaign
        
        Args:
            name: Campaign name
            merchant_id: Merchant ID
            product_ids: List of product IDs to promote
            custom_intro: Optional custom introduction
        
        Returns:
            Created campaign with formatted message
        """
        # Build message from products
        products = []
        for pid in product_ids[:3]:  # Max 3 products
            product = store.get("products", pid)
            if product:
                products.append(product)
        
        if not products:
            raise ValueError("No valid products found")
        
        # Format message
        lines = [custom_intro or "🔥 Special Offers!"]
        lines.append("")
        
        for p in products:
            lines.append(f"📦 {p['name']}")
            lines.append(f"   💰 TSh{p['price']:,}")
            lines.append(f"   🔢 Code: {p['short_code']}")
            lines.append("")
        
        lines.append("To order: Reply BUY <code>")
        lines.append("Or dial *123# to browse")
        
        message = "\n".join(lines)
        
        return self.create_campaign(
            name=name,
            merchant_id=merchant_id,
            message_template=message,
            target_filters={"promoted_products": product_ids}
        )
    
    def get_target_recipients(self, campaign: Dict) -> List[str]:
        """
        Get list of phone numbers to target based on filters
        
        Args:
            campaign: Campaign with target_filters
        
        Returns:
            List of phone numbers
        """
        customers = store.get_all("customers")
        filters = campaign.get("target_filters", {})
        
        recipients = []
        
        for customer in customers:
            if customer.get("is_blocked"):
                continue
            
            # Apply filters
            if "location" in filters:
                if customer.get("location") != filters["location"]:
                    continue
            
            if "min_orders" in filters:
                if customer.get("total_orders", 0) < filters["min_orders"]:
                    continue
            
            if "has_ordered" in filters:
                if filters["has_ordered"] and customer.get("total_orders", 0) == 0:
                    continue
            
            recipients.append(customer["phone_number"])
        
        return recipients
    
    def execute_campaign(self, campaign_id: str) -> Dict:
        """
        Execute a campaign - send messages to all recipients
        
        Args:
            campaign_id: Campaign ID
        
        Returns:
            Execution results
        """
        campaign = store.get("campaigns", campaign_id)
        if not campaign:
            raise ValueError("Campaign not found")
        
        if campaign["status"] == "completed":
            raise ValueError("Campaign already completed")
        
        # Get recipients
        recipients = self.get_target_recipients(campaign)
        
        if not recipients:
            store.update("campaigns", campaign_id, {
                "status": "failed",
                "error": "No recipients found"
            })
            return {"success": False, "error": "No recipients found"}
        
        # Update campaign status
        store.update("campaigns", campaign_id, {
            "status": "running",
            "recipients": recipients,
            "recipients_count": len(recipients),
            "started_at": datetime.now().isoformat()
        })
        
        # Send bulk SMS
        message = campaign["message_template"]
        result = at_client.send_bulk_sms(message, recipients, enqueue=True)
        
        if result.get("success"):
            sent_count = len(recipients)
            failed_count = 0
            
            # Parse AT response for actual counts if available
            data = result.get("data", {})
            if "SMSMessageData" in data:
                recipients_data = data["SMSMessageData"].get("Recipients", [])
                sent_count = len([r for r in recipients_data if r.get("status") == "Success"])
                failed_count = len(recipients_data) - sent_count
            
            store.update("campaigns", campaign_id, {
                "status": "completed",
                "sent_count": sent_count,
                "failed_count": failed_count,
                "completed_at": datetime.now().isoformat()
            })
            
            return {
                "success": True,
                "campaign_id": campaign_id,
                "recipients_count": len(recipients),
                "sent_count": sent_count,
                "failed_count": failed_count
            }
        else:
            store.update("campaigns", campaign_id, {
                "status": "failed",
                "error": result.get("error")
            })
            
            return {
                "success": False,
                "error": result.get("error")
            }
    
    def get_campaign_stats(self, campaign_id: str) -> Dict:
        """Get campaign statistics"""
        campaign = store.get("campaigns", campaign_id)
        if not campaign:
            raise ValueError("Campaign not found")
        
        return {
            "id": campaign["id"],
            "name": campaign["name"],
            "status": campaign["status"],
            "recipients_count": campaign.get("recipients_count", 0),
            "sent_count": campaign.get("sent_count", 0),
            "failed_count": campaign.get("failed_count", 0),
            "delivery_rate": (
                (campaign.get("sent_count", 0) / campaign.get("recipients_count", 1)) * 100
                if campaign.get("recipients_count", 0) > 0 else 0
            ),
            "created_at": campaign.get("created_at"),
            "started_at": campaign.get("started_at"),
            "completed_at": campaign.get("completed_at")
        }


# Global instance
campaign_service = CampaignService()
