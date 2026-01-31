"""
ID generation utilities
"""
import uuid
from datetime import datetime
import random
import string


def generate_id(prefix: str = "") -> str:
    """
    Generate a unique ID with optional prefix
    
    Args:
        prefix: Optional prefix (e.g., 'C' for customer, 'P' for product)
    
    Returns:
        Unique ID string
    """
    unique_part = uuid.uuid4().hex[:8].upper()
    if prefix:
        return f"{prefix}{unique_part}"
    return unique_part


def generate_order_id() -> str:
    """
    Generate unique order ID in format: ORD-YYYYMMDD-XXXX
    
    Returns:
        Unique order ID (e.g., ORD-20260131-A1B2)
    """
    date_part = datetime.now().strftime("%Y%m%d")
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"ORD-{date_part}-{random_part}"


def generate_product_id() -> str:
    """
    Generate unique product ID
    
    Returns:
        Product ID (e.g., P001, P002)
    """
    return generate_id("P")


def generate_customer_id() -> str:
    """
    Generate unique customer ID
    
    Returns:
        Customer ID (e.g., C001)
    """
    return generate_id("C")


def generate_merchant_id() -> str:
    """
    Generate unique merchant ID
    
    Returns:
        Merchant ID (e.g., M001)
    """
    return generate_id("M")


def generate_campaign_id() -> str:
    """
    Generate unique campaign ID
    
    Returns:
        Campaign ID (e.g., CAMP-XXXX)
    """
    return generate_id("CAMP")


def generate_incentive_id() -> str:
    """
    Generate unique incentive ID
    
    Returns:
        Incentive ID (e.g., INC-XXXX)
    """
    return generate_id("INC")


def generate_payment_link(order_id: str, amount: int, phone: str) -> str:
    """
    Generate mobile money payment link/reference
    
    Args:
        order_id: Order ID
        amount: Payment amount
        phone: Customer phone number
    
    Returns:
        Payment reference URL (simulated)
    """
    # In production, this would integrate with actual payment provider
    ref = uuid.uuid4().hex[:12].upper()
    return f"https://pay.example.com/{ref}?order={order_id}&amount={amount}"
