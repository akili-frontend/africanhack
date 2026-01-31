"""
SMS Service - Two-way SMS with AI chatbot integration
"""
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import re

from data.store import store
from core.africastalking_client import at_client
from config import settings


class SMSService:
    """
    SMS service for sending and processing incoming messages
    Integrates with AI chatbot for intelligent responses
    """
    
    def __init__(self):
        self.order_pattern = re.compile(r'ORD-\d{8}-[A-Z0-9]{4}', re.IGNORECASE)
        self.buy_pattern = re.compile(r'BUY\s+(\d+)', re.IGNORECASE)
        self.track_pattern = re.compile(r'TRACK\s+(ORD-\d{8}-[A-Z0-9]{4})', re.IGNORECASE)
    
    def send_sms(self, phone_number: str, message: str) -> Dict:
        """
        Send SMS to a single recipient
        
        Args:
            phone_number: Recipient phone in international format
            message: Message content
        
        Returns:
            API response
        """
        return at_client.send_sms(message, [phone_number])
    
    def send_bulk_sms(self, recipients: List[str], message: str) -> Dict:
        """
        Send SMS to multiple recipients
        
        Args:
            recipients: List of phone numbers
            message: Message content
        
        Returns:
            API response
        """
        return at_client.send_bulk_sms(message, recipients)
    
    def process_incoming_sms(
        self,
        phone_number: str,
        message: str,
        chatbot_service=None
    ) -> str:
        """
        Process incoming SMS and generate response
        
        Handles:
        - BUY <code> - Quick order
        - TRACK <order_id> - Order tracking
        - HELP - Help menu
        - Order ID lookup
        - Natural language via AI chatbot
        
        Args:
            phone_number: Sender's phone number
            message: Incoming message text
            chatbot_service: Optional chatbot service for AI responses
        
        Returns:
            Response message to send back
        """
        message = message.strip()
        message_upper = message.upper()
        
        # Store incoming message in chat history
        store.add_chat_message(phone_number, "user", message)
        
        # Check for HELP command
        if message_upper in ["HELP", "MSAADA", "?"]:
            response = self._help_response()
            store.add_chat_message(phone_number, "assistant", response)
            return response
        
        # Check for BUY command
        buy_match = self.buy_pattern.match(message)
        if buy_match:
            product_code = buy_match.group(1)
            response = self._handle_quick_buy(phone_number, product_code)
            store.add_chat_message(phone_number, "assistant", response)
            return response
        
        # Check for TRACK command
        track_match = self.track_pattern.match(message)
        if track_match:
            order_id = track_match.group(1).upper()
            response = self._handle_order_tracking(order_id)
            store.add_chat_message(phone_number, "assistant", response)
            return response
        
        # Check if message is just an order ID
        order_match = self.order_pattern.search(message)
        if order_match:
            order_id = order_match.group(0).upper()
            response = self._handle_order_tracking(order_id)
            store.add_chat_message(phone_number, "assistant", response)
            return response
        
        # Check for product code (numeric)
        if message.isdigit() and len(message) <= 3:
            response = self._handle_product_inquiry(message)
            store.add_chat_message(phone_number, "assistant", response)
            return response
        
        # Check for MENU/PRODUCTS command
        if message_upper in ["MENU", "PRODUCTS", "BIDHAA", "ORODHA"]:
            response = self._send_product_menu()
            store.add_chat_message(phone_number, "assistant", response)
            return response
        
        # Use AI chatbot for natural language
        if chatbot_service:
            response = chatbot_service.process_message(phone_number, message)
            store.add_chat_message(phone_number, "assistant", response)
            return response
        
        # Default response
        response = (
            "Karibu! Welcome!\n\n"
            "Commands:\n"
            "MENU - View products\n"
            "BUY <code> - Order product\n"
            "TRACK <order_id> - Track order\n"
            "HELP - Get help\n\n"
            "Or dial *123# to browse"
        )
        store.add_chat_message(phone_number, "assistant", response)
        return response
    
    def _help_response(self) -> str:
        """Return help message"""
        return (
            "📱 Duka Kuu Help\n\n"
            "How to Order:\n"
            "1. Reply MENU to see products\n"
            "2. Reply BUY <code> to order\n"
            "   Example: BUY 11\n"
            "3. Pay via M-Pesa/Tigo Pesa\n\n"
            "Track Order:\n"
            "Reply TRACK <order_id>\n"
            "Example: TRACK ORD-20260131-AB12\n\n"
            "Or dial *123# for full menu\n"
            "📞 Support: +255123456789"
        )
    
    def _handle_quick_buy(self, phone_number: str, product_code: str) -> str:
        """Handle quick buy via SMS"""
        from services.order_service import order_service
        from utils.validators import normalize_phone_number
        
        product = store.get_product_by_shortcode(product_code)
        if not product:
            return (
                f"Product code '{product_code}' not found.\n"
                "Reply MENU to see available products."
            )
        
        if product.get("stock_quantity", 0) < 1:
            return f"Sorry, {product['name']} is out of stock."
        
        normalized_phone = normalize_phone_number(phone_number)
        
        # Create order with single item
        cart_items = [{"product_id": product["id"], "quantity": 1}]
        order, error = order_service.create_order_from_cart(
            customer_phone=normalized_phone,
            cart_items=cart_items,
            channel="SMS"
        )
        
        if error:
            return f"Error: {error}\nPlease try again or dial *123#"
        
        return (
            f"✅ Order Created!\n\n"
            f"Order: {order['id']}\n"
            f"Item: {product['name']}\n"
            f"Price: TSh{product['price']:,}\n\n"
            f"Pay here: {order['payment_link']}\n\n"
            f"Reply TRACK {order['id']} to check status"
        )
    
    def _handle_order_tracking(self, order_id: str) -> str:
        """Handle order tracking request"""
        from services.order_service import order_service
        
        tracking = order_service.get_order_tracking_info(order_id)
        if not tracking:
            return (
                f"Order {order_id} not found.\n"
                "Please check the Order ID and try again."
            )
        
        return tracking["sms_text"]
    
    def _handle_product_inquiry(self, product_code: str) -> str:
        """Handle product code inquiry"""
        product = store.get_product_by_shortcode(product_code)
        if not product:
            return (
                f"Product code '{product_code}' not found.\n"
                "Reply MENU to see available products."
            )
        
        stock_status = "In Stock" if product.get("stock_quantity", 0) > 0 else "Out of Stock"
        
        return (
            f"📦 {product['name']}\n"
            f"💰 Price: TSh{product['price']:,}\n"
            f"📊 Status: {stock_status}\n\n"
            f"To order, reply: BUY {product['short_code']}"
        )
    
    def _send_product_menu(self) -> str:
        """Send product menu"""
        categories = store.get_all("categories")
        active_categories = [c for c in categories if c.get("is_active", True)]
        
        lines = ["📋 Product Menu:\n"]
        
        for cat in active_categories[:4]:
            products = store.get_products_by_category(cat["id"])[:3]
            if products:
                lines.append(f"\n{cat['name']}:")
                for p in products:
                    lines.append(f"  {p['short_code']}. {p['name']} - TSh{p['price']:,}")
        
        lines.append("\nTo order: Reply BUY <code>")
        lines.append("Example: BUY 11")
        
        return "\n".join(lines)
    
    def send_order_confirmation(self, order: Dict) -> Dict:
        """Send order confirmation SMS to customer"""
        items_text = ", ".join([
            f"{i['product_name']} x{i['quantity']}"
            for i in order.get("items", [])
        ])
        
        message = (
            f"✅ Order Confirmed!\n\n"
            f"Order: {order['id']}\n"
            f"Items: {items_text}\n"
            f"Total: TSh{order['total_amount']:,}\n\n"
            f"Pay: {order.get('payment_link', 'See instructions')}\n\n"
            f"Track: Reply TRACK {order['id']}"
        )
        
        return self.send_sms(order["customer_phone"], message)
    
    def send_order_status_update(self, order: Dict, new_status: str) -> Dict:
        """Send order status update SMS"""
        status_messages = {
            "confirmed": "Your order has been confirmed and is being processed.",
            "paid": "Payment received! We're preparing your order.",
            "processing": "Your order is being prepared for shipping.",
            "shipped": "Your order is on the way! Delivery expected soon.",
            "delivered": "Your order has been delivered. Thank you for shopping!",
            "cancelled": "Your order has been cancelled. Contact us for questions."
        }
        
        message = (
            f"📦 Order Update\n\n"
            f"Order: {order['id']}\n"
            f"Status: {new_status.upper()}\n\n"
            f"{status_messages.get(new_status, '')}"
        )
        
        return self.send_sms(order["customer_phone"], message)


# Global instance
sms_service = SMSService()
