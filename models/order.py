"""
Order models and statuses
"""
from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field


class OrderStatus(str, Enum):
    """Order status enum"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PAID = "paid"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class OrderItem(BaseModel):
    """Single item in an order"""
    product_id: str
    product_name: str
    quantity: int = Field(..., gt=0)
    unit_price: int = Field(..., gt=0)
    total_price: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    """Schema for creating an order"""
    customer_id: str
    merchant_id: str
    items: List[OrderItem]
    delivery_address: Optional[str] = None
    channel: str = Field(default="USSD", description="USSD, SMS, or VOICE")
    payment_method: Optional[str] = None


class OrderUpdate(BaseModel):
    """Schema for updating an order"""
    status: Optional[OrderStatus] = None
    payment_reference: Optional[str] = None
    payment_method: Optional[str] = None
    delivery_address: Optional[str] = None


class Order(BaseModel):
    """Complete order model"""
    id: str = Field(..., description="Unique order ID (e.g., ORD-20260131-0001)")
    customer_id: str
    customer_phone: str
    merchant_id: str
    items: List[OrderItem]
    total_amount: int = Field(..., gt=0, description="Total in TZS")
    currency: str = "TZS"
    status: OrderStatus = OrderStatus.PENDING
    payment_method: Optional[str] = None
    payment_reference: Optional[str] = None
    payment_link: Optional[str] = None
    delivery_address: Optional[str] = None
    channel: str = "USSD"
    session_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    def format_for_sms(self) -> str:
        """Format order for SMS notification"""
        items_text = ", ".join([f"{i.product_name} x{i.quantity}" for i in self.items])
        return (
            f"Order #{self.id}\n"
            f"Items: {items_text}\n"
            f"Total: TSh{self.total_amount:,}\n"
            f"Status: {self.status.value.upper()}"
        )
    
    def format_status_sms(self) -> str:
        """Format order status update for SMS"""
        status_messages = {
            OrderStatus.PENDING: "Your order is pending payment",
            OrderStatus.CONFIRMED: "Your order has been confirmed",
            OrderStatus.PAID: "Payment received! Processing your order",
            OrderStatus.PROCESSING: "Your order is being prepared",
            OrderStatus.SHIPPED: "Your order is on the way!",
            OrderStatus.DELIVERED: "Your order has been delivered",
            OrderStatus.CANCELLED: "Your order has been cancelled",
        }
        return f"Order #{self.id}: {status_messages.get(self.status, self.status.value)}"
