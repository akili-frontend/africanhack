"""
Merchant models
"""
from datetime import datetime
from typing import Optional, Dict
from pydantic import BaseModel, Field


class NotificationPreferences(BaseModel):
    """Merchant notification preferences"""
    sms: bool = True
    voice: bool = False
    high_value_voice_threshold: int = Field(
        default=100000,
        description="Order value threshold for voice alerts (TZS)"
    )


class MerchantCreate(BaseModel):
    """Schema for creating a merchant"""
    name: str = Field(..., min_length=1, max_length=100)
    phone_number: str = Field(..., description="International format: +255...")
    email: Optional[str] = None
    business_type: Optional[str] = None
    location: Optional[str] = None
    notification_preferences: Optional[NotificationPreferences] = None


class MerchantUpdate(BaseModel):
    """Schema for updating a merchant"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone_number: Optional[str] = None
    email: Optional[str] = None
    business_type: Optional[str] = None
    location: Optional[str] = None
    notification_preferences: Optional[NotificationPreferences] = None
    is_active: Optional[bool] = None


class Merchant(BaseModel):
    """Complete merchant model"""
    id: str
    name: str
    phone_number: str
    email: Optional[str] = None
    business_type: Optional[str] = None
    location: Optional[str] = None
    notification_preferences: Dict = Field(
        default_factory=lambda: {
            "sms": True,
            "voice": False,
            "high_value_voice_threshold": 100000
        }
    )
    total_orders: int = 0
    total_revenue: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    def should_receive_voice_alert(self, order_value: int) -> bool:
        """Check if merchant should receive voice alert for this order value"""
        prefs = self.notification_preferences
        return (
            prefs.get("voice", False) and 
            order_value >= prefs.get("high_value_voice_threshold", 100000)
        )
    
    def format_new_order_sms(self, order_id: str, total: int, items_count: int) -> str:
        """Format new order notification for merchant"""
        return (
            f"🛒 New Order #{order_id}\n"
            f"Items: {items_count}\n"
            f"Total: TSh{total:,}\n"
            f"Reply with order ID to view details."
        )
