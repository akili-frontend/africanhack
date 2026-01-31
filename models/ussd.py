"""
USSD session and request models
"""
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class USSDRequest(BaseModel):
    """Incoming USSD request from Africa's Talking"""
    sessionId: str
    serviceCode: str
    phoneNumber: str
    text: str = ""
    
    def get_input_parts(self) -> List[str]:
        """Split USSD text into navigation parts"""
        if not self.text:
            return []
        return self.text.split("*")
    
    def get_current_input(self) -> str:
        """Get the most recent user input"""
        parts = self.get_input_parts()
        return parts[-1] if parts else ""
    
    def get_navigation_depth(self) -> int:
        """Get current menu depth"""
        return len(self.get_input_parts())


class CartItem(BaseModel):
    """Item in USSD shopping cart"""
    product_id: str
    product_name: str
    short_code: str
    quantity: int = 1
    unit_price: int
    
    @property
    def total_price(self) -> int:
        return self.quantity * self.unit_price


class USSDSession(BaseModel):
    """USSD session state management"""
    session_id: str
    phone_number: str
    service_code: str
    current_menu: str = "MAIN"
    current_category: Optional[str] = None
    cart: List[CartItem] = Field(default_factory=list)
    pending_product: Optional[Dict] = None
    pending_order_id: Optional[str] = None
    navigation_stack: List[str] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    
    def add_to_cart(self, product: Dict, quantity: int = 1) -> CartItem:
        """Add product to cart"""
        # Check if product already in cart
        for item in self.cart:
            if item.product_id == product["id"]:
                item.quantity += quantity
                return item
        
        # Add new item
        cart_item = CartItem(
            product_id=product["id"],
            product_name=product["name"],
            short_code=product["short_code"],
            quantity=quantity,
            unit_price=product["price"]
        )
        self.cart.append(cart_item)
        return cart_item
    
    def get_cart_total(self) -> int:
        """Calculate cart total"""
        return sum(item.total_price for item in self.cart)
    
    def get_cart_item_count(self) -> int:
        """Get total items in cart"""
        return sum(item.quantity for item in self.cart)
    
    def clear_cart(self):
        """Clear shopping cart"""
        self.cart = []
    
    def format_cart_summary(self) -> str:
        """Format cart for USSD display"""
        if not self.cart:
            return "Cart is empty"
        
        lines = []
        for item in self.cart:
            lines.append(f"{item.product_name} x{item.quantity} = TSh{item.total_price:,}")
        lines.append(f"Total: TSh{self.get_cart_total():,}")
        return "\n".join(lines)


class USSDMenus:
    """USSD menu constants"""
    MAIN = "MAIN"
    CATEGORIES = "CATEGORIES"
    PRODUCTS = "PRODUCTS"
    PRODUCT_DETAIL = "PRODUCT_DETAIL"
    CART = "CART"
    CHECKOUT = "CHECKOUT"
    PAYMENT = "PAYMENT"
    ORDER_TRACKING = "ORDER_TRACKING"
    TRACK_INPUT = "TRACK_INPUT"
    ACCOUNT = "ACCOUNT"
    HELP = "HELP"
