"""
Notification Service - SMS and Voice alerts for merchants
"""
from datetime import datetime
from typing import Dict, List, Optional

from data.store import store
from core.africastalking_client import at_client
from config import settings


class NotificationService:
    """
    Notification service for merchant alerts
    Supports SMS and Voice call alerts for high-value orders
    """
    
    def __init__(self):
        pass
    
    def notify_new_order(self, order: Dict) -> Dict:
        """
        Notify merchant of new order
        
        - Always sends SMS for new orders
        - Sends voice call for high-value orders (above threshold)
        
        Args:
            order: Order dictionary
        
        Returns:
            Notification results
        """
        merchant = store.get("merchants", order.get("merchant_id"))
        if not merchant:
            return {"error": "Merchant not found"}
        
        results = {
            "order_id": order["id"],
            "merchant_id": merchant["id"],
            "notifications": []
        }
        
        prefs = merchant.get("notification_preferences", {})
        
        # SMS notification
        if prefs.get("sms", True):
            sms_result = self._send_order_sms(merchant, order)
            results["notifications"].append({
                "type": "sms",
                "result": sms_result
            })
        
        # Voice call for high-value orders
        high_value_threshold = prefs.get("high_value_voice_threshold", settings.HIGH_VALUE_ORDER_THRESHOLD)
        if prefs.get("voice", False) and order["total_amount"] >= high_value_threshold:
            voice_result = self._make_order_call(merchant, order)
            results["notifications"].append({
                "type": "voice",
                "result": voice_result
            })
        
        return results
    
    def notify_order_status_change(self, order: Dict, old_status: str, new_status: str) -> Dict:
        """
        Notify customer of order status change
        
        Args:
            order: Order dictionary
            old_status: Previous status
            new_status: New status
        
        Returns:
            Notification result
        """
        status_messages = {
            "confirmed": "✅ Order confirmed! We're processing your order.",
            "paid": "💰 Payment received! Preparing your order.",
            "processing": "📦 Your order is being prepared.",
            "shipped": "🚚 Your order is on the way!",
            "delivered": "✅ Order delivered! Thank you for shopping.",
            "cancelled": "❌ Your order has been cancelled."
        }
        
        message = (
            f"Order #{order['id']}\n\n"
            f"{status_messages.get(new_status, f'Status: {new_status.upper()}')}\n\n"
            f"Total: TSh{order['total_amount']:,}"
        )
        
        result = at_client.send_sms(message, [order["customer_phone"]])
        
        return {
            "type": "customer_notification",
            "status": new_status,
            "result": result
        }
    
    def notify_payment_received(self, order: Dict) -> Dict:
        """
        Notify customer that payment was received
        
        Args:
            order: Order dictionary
        
        Returns:
            Notification result
        """
        message = (
            f"💰 Payment Confirmed!\n\n"
            f"Order: {order['id']}\n"
            f"Amount: TSh{order['total_amount']:,}\n\n"
            f"Your order is being processed.\n"
            f"Track: Reply TRACK {order['id']}"
        )
        
        return at_client.send_sms(message, [order["customer_phone"]])
    
    def _send_order_sms(self, merchant: Dict, order: Dict) -> Dict:
        """Send SMS notification to merchant"""
        items_count = sum(i.get("quantity", 1) for i in order.get("items", []))
        
        message = (
            f"🛒 NEW ORDER!\n\n"
            f"Order: {order['id']}\n"
            f"Items: {items_count}\n"
            f"Total: TSh{order['total_amount']:,}\n"
            f"Channel: {order.get('channel', 'Unknown')}\n\n"
            f"Reply with order ID to view details."
        )
        
        return at_client.send_sms(message, [merchant["phone_number"]])
    
    def _make_order_call(self, merchant: Dict, order: Dict) -> Dict:
        """Make voice call to merchant for high-value order"""
        # In production, this would trigger a call with IVR
        # The callback would play a message about the new order
        
        result = at_client.make_call([merchant["phone_number"]])
        
        # Store call context for callback handling
        if result.get("success"):
            store.create("pending_calls", order["id"], {
                "order_id": order["id"],
                "merchant_id": merchant["id"],
                "merchant_phone": merchant["phone_number"],
                "call_type": "new_order_alert",
                "total_amount": order["total_amount"],
                "created_at": datetime.now().isoformat()
            })
        
        return result
    
    def send_bulk_merchant_notification(
        self,
        merchant_id: str,
        message: str
    ) -> Dict:
        """
        Send notification to a merchant
        
        Args:
            merchant_id: Merchant ID
            message: Notification message
        
        Returns:
            SMS result
        """
        merchant = store.get("merchants", merchant_id)
        if not merchant:
            return {"error": "Merchant not found"}
        
        return at_client.send_sms(message, [merchant["phone_number"]])
    
    def send_daily_summary(self, merchant_id: str) -> Dict:
        """
        Send daily order summary to merchant
        
        Args:
            merchant_id: Merchant ID
        
        Returns:
            SMS result
        """
        merchant = store.get("merchants", merchant_id)
        if not merchant:
            return {"error": "Merchant not found"}
        
        # Get today's orders
        orders = store.get_orders_by_merchant(merchant_id)
        today = datetime.now().date().isoformat()
        
        today_orders = [
            o for o in orders
            if o.get("created_at", "").startswith(today)
        ]
        
        total_revenue = sum(
            o.get("total_amount", 0)
            for o in today_orders
            if o.get("status") in ["paid", "processing", "shipped", "delivered"]
        )
        
        pending_count = len([o for o in today_orders if o.get("status") == "pending"])
        
        message = (
            f"📊 Daily Summary\n\n"
            f"Orders Today: {len(today_orders)}\n"
            f"Revenue: TSh{total_revenue:,}\n"
            f"Pending: {pending_count}\n\n"
            f"Dial *123# for details."
        )
        
        return at_client.send_sms(message, [merchant["phone_number"]])


# Global instance
notification_service = NotificationService()
