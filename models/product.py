"""
Product and Category models
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Category(BaseModel):
    """Product category model"""
    id: str
    name: str
    short_code: str = Field(..., description="USSD-friendly short code (e.g., '1', '2')")
    description: Optional[str] = None
    is_active: bool = True


class ProductCreate(BaseModel):
    """Schema for creating a product"""
    short_code: str = Field(..., description="USSD-friendly code (e.g., '11', '12')")
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=200)
    price: int = Field(..., gt=0, description="Price in TZS")
    currency: str = Field(default="TZS")
    category_id: str
    merchant_id: str
    stock_quantity: int = Field(default=0, ge=0)
    is_active: bool = True


class ProductUpdate(BaseModel):
    """Schema for updating a product"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=200)
    price: Optional[int] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class Product(BaseModel):
    """Complete product model"""
    id: str
    short_code: str
    name: str
    description: Optional[str] = None
    price: int
    currency: str = "TZS"
    category_id: str
    merchant_id: str
    stock_quantity: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    def format_for_sms(self) -> str:
        """Format product for SMS display"""
        return f"{self.name} - TSh{self.price:,} (Code: {self.short_code})"
    
    def format_for_ussd(self) -> str:
        """Format product for USSD display (shorter)"""
        return f"{self.short_code}. {self.name} TSh{self.price:,}"
