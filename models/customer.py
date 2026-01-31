"""
Customer models
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CustomerCreate(BaseModel):
    """Schema for creating a customer"""
    phone_number: str = Field(..., description="International format: +255...")
    name: Optional[str] = None
    preferred_language: str = Field(default="sw", description="sw=Swahili, en=English")
    location: Optional[str] = None


class CustomerUpdate(BaseModel):
    """Schema for updating a customer"""
    name: Optional[str] = None
    preferred_language: Optional[str] = None
    location: Optional[str] = None
    is_blocked: Optional[bool] = None


class Customer(BaseModel):
    """Complete customer model"""
    id: str
    phone_number: str = Field(..., description="International format: +255...")
    name: Optional[str] = None
    preferred_language: str = "sw"
    location: Optional[str] = None
    loyalty_points: int = 0
    total_orders: int = 0
    total_spent: int = 0
    first_order_completed: bool = False
    last_order_at: Optional[datetime] = None
    is_blocked: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    def is_first_time_buyer(self) -> bool:
        """Check if customer hasn't completed first order"""
        return not self.first_order_completed
    
    def format_welcome_sms(self) -> str:
        """Format welcome message for new customer"""
        name = self.name or "Valued Customer"
        return (
            f"Karibu {name}! Welcome to our store. "
            f"Dial *123# to shop or reply to this message for help."
        )
