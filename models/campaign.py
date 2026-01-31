"""
Campaign models for marketing
"""
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum
from pydantic import BaseModel, Field


class CampaignType(str, Enum):
    """Campaign delivery channel"""
    SMS = "sms"
    VOICE = "voice"


class CampaignStatus(str, Enum):
    """Campaign status"""
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class CampaignCreate(BaseModel):
    """Schema for creating a campaign"""
    name: str = Field(..., min_length=1, max_length=100)
    merchant_id: str
    type: CampaignType = CampaignType.SMS
    message_template: str = Field(..., max_length=480, description="SMS content with {placeholders}")
    target_filters: Optional[Dict] = Field(
        default=None,
        description="Filters: location, last_order_days, category_purchased"
    )
    scheduled_at: Optional[datetime] = None


class Campaign(BaseModel):
    """Complete campaign model"""
    id: str
    name: str
    merchant_id: str
    type: CampaignType = CampaignType.SMS
    message_template: str
    target_filters: Optional[Dict] = None
    recipients: List[str] = Field(default_factory=list)
    recipients_count: int = 0
    sent_count: int = 0
    failed_count: int = 0
    status: CampaignStatus = CampaignStatus.DRAFT
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)
    
    def format_product_message(
        self,
        product_name: str,
        price: int,
        code: str,
        ussd_code: str = "*123#"
    ) -> str:
        """Format marketing message for a product"""
        return (
            f"📦 {product_name}\n"
            f"💰 Price: TSh{price:,}\n"
            f"🔢 Code: {code}\n"
            f"📱 Dial {ussd_code} & enter code {code} to order, "
            f"or reply BUY {code} to this message."
        )


class CategoryRecommendation(BaseModel):
    """Post-purchase category recommendation"""
    customer_phone: str
    category_id: str
    category_name: str
    purchased_product_id: str
    recommended_products: List[Dict] = Field(default_factory=list)
    sent: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    scheduled_send_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    
    def format_recommendation_sms(self, ussd_code: str = "*123#") -> str:
        """Format recommendation SMS with similar products"""
        if not self.recommended_products:
            return ""
        
        lines = [f"🛍️ More from {self.category_name}:"]
        for p in self.recommended_products[:3]:
            lines.append(f"• {p['name']} - TSh{p['price']:,} (Code: {p['short_code']})")
        
        lines.append(f"\nDial {ussd_code} to order or reply with product code!")
        return "\n".join(lines)
