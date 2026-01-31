"""
Incentive models for airtime rewards and fraud control
"""
from datetime import datetime
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field


class IncentiveType(str, Enum):
    """Types of incentives"""
    AIRTIME = "airtime"
    DATA = "data"
    DISCOUNT = "discount"
    CASHBACK = "cashback"
    LOYALTY_POINTS = "loyalty_points"


class IncentiveTrigger(str, Enum):
    """What triggered the incentive"""
    FIRST_ORDER = "first_order"
    BULK_PURCHASE = "bulk_purchase"
    EXPENSIVE_ITEM = "expensive_item"
    HIGH_VALUE_ORDER = "high_value_order"
    REFERRAL = "referral"
    LOYALTY = "loyalty"


class IncentiveCreate(BaseModel):
    """Schema for creating an incentive"""
    customer_id: str
    customer_phone: str
    type: IncentiveType = IncentiveType.AIRTIME
    trigger: IncentiveTrigger
    amount: int = Field(..., gt=0, description="Amount in TZS")
    currency: str = "TZS"
    order_id: Optional[str] = None


class Incentive(BaseModel):
    """Complete incentive model"""
    id: str
    customer_id: str
    customer_phone: str
    type: IncentiveType = IncentiveType.AIRTIME
    trigger: IncentiveTrigger
    amount: int = Field(..., gt=0)
    currency: str = "TZS"
    order_id: Optional[str] = None
    status: str = Field(default="pending", description="pending, sent, failed")
    transaction_id: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    sent_at: Optional[datetime] = None
    
    def format_reward_sms(self) -> str:
        """Format reward notification SMS"""
        trigger_messages = {
            IncentiveTrigger.FIRST_ORDER: "for your first purchase",
            IncentiveTrigger.BULK_PURCHASE: "for your bulk order",
            IncentiveTrigger.EXPENSIVE_ITEM: "for your premium purchase",
            IncentiveTrigger.HIGH_VALUE_ORDER: "for your valuable order",
            IncentiveTrigger.REFERRAL: "for referring a friend",
            IncentiveTrigger.LOYALTY: "as a loyal customer reward",
        }
        reason = trigger_messages.get(self.trigger, "as a thank you")
        return (
            f"🎉 Hongera! You've received TSh{self.amount:,} airtime {reason}! "
            f"Asante for shopping with us."
        )


class FraudRecord(BaseModel):
    """Fraud tracking record for daily limits"""
    phone_number: str
    daily_airtime_total: int = 0
    daily_order_count: int = 0
    daily_incentive_count: int = 0
    last_reset_date: str
    is_suspicious: bool = False
    notes: Optional[str] = None
