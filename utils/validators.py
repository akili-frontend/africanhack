"""
Validation utilities for phone numbers and other inputs
"""
import re
from typing import Optional, Tuple


# Tanzania phone number patterns
TZ_PHONE_PATTERNS = {
    "vodacom": r"^(?:\+?255)?7[456]\d{7}$",  # 074x, 075x, 076x
    "airtel": r"^(?:\+?255)?7[89]\d{7}$",     # 078x, 079x
    "tigo": r"^(?:\+?255)?7[1267]\d{7}$",     # 071x, 072x, 076x, 077x
    "halotel": r"^(?:\+?255)?62\d{7}$",       # 062x
    "ttcl": r"^(?:\+?255)?73\d{7}$",          # 073x
}


def validate_phone_number(phone: str) -> Tuple[bool, Optional[str]]:
    """
    Validate Tanzania phone number
    
    Args:
        phone: Phone number to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone:
        return False, "Phone number is required"
    
    # Remove spaces and dashes
    cleaned = re.sub(r'[\s\-]', '', phone)
    
    # Check if it matches any Tanzania pattern
    for provider, pattern in TZ_PHONE_PATTERNS.items():
        if re.match(pattern, cleaned):
            return True, None
    
    # Generic international format check
    if re.match(r'^\+255\d{9}$', cleaned):
        return True, None
    
    return False, "Invalid Tanzania phone number format"


def normalize_phone_number(phone: str) -> str:
    """
    Normalize phone number to international format (+255...)
    
    Args:
        phone: Phone number in any format
    
    Returns:
        Phone number in international format
    """
    if not phone:
        return phone
    
    # Remove spaces, dashes, parentheses
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Already in international format
    if cleaned.startswith('+255'):
        return cleaned
    
    # Has country code without +
    if cleaned.startswith('255'):
        return f"+{cleaned}"
    
    # Local format starting with 0
    if cleaned.startswith('0'):
        return f"+255{cleaned[1:]}"
    
    # Just the number without prefix
    if len(cleaned) == 9:
        return f"+255{cleaned}"
    
    return cleaned


def validate_ussd_input(text: str, valid_options: list) -> Tuple[bool, Optional[str]]:
    """
    Validate USSD menu input
    
    Args:
        text: User input
        valid_options: List of valid option strings
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not text:
        return False, "Input is required"
    
    if text not in valid_options:
        return False, f"Invalid option. Please enter one of: {', '.join(valid_options)}"
    
    return True, None


def validate_order_id(order_id: str) -> Tuple[bool, Optional[str]]:
    """
    Validate order ID format
    
    Args:
        order_id: Order ID to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not order_id:
        return False, "Order ID is required"
    
    # Expected format: ORD-YYYYMMDD-XXXX
    pattern = r'^ORD-\d{8}-[A-Z0-9]{4}$'
    if re.match(pattern, order_id.upper()):
        return True, None
    
    return False, "Invalid order ID format. Expected: ORD-YYYYMMDD-XXXX"


def sanitize_sms_message(message: str, max_length: int = 160) -> str:
    """
    Sanitize and truncate SMS message
    
    Args:
        message: Raw message
        max_length: Maximum allowed length
    
    Returns:
        Sanitized message
    """
    if not message:
        return ""
    
    # Remove control characters
    cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', message)
    
    # Truncate if needed
    if len(cleaned) > max_length:
        return cleaned[:max_length-3] + "..."
    
    return cleaned
