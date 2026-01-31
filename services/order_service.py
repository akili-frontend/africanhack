"""
Order processing service
"""
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from data.store import store
from models.order import OrderStatus, OrderItem
from utils.id_generator import generate_order_id, generate_payment_link
from utils.validators import normalize_phone_number


class OrderService:
    """
    Service for order processing and management
    """
    
    def create_order_from_cart(
        self,
        customer_phone: str,
        cart_items: List[Dict],
        merchant_id: str = "M001",
        channel: str = "USSD",
        session_id: Optional[str] = None
    ) -> Tuple[Dict, Optional[str]]:
        """
        Create an order from cart items
        
        Args:
            customer_phone: Customer phone number
            cart_items: List of cart items with product details
            merchant_id: Merchant ID (default M001)
            channel: Order channel (USSD, SMS, VOICE)
            session_id: USSD session ID if applicable
        
        Returns:
            Tuple of (order_dict, error_message)
        """
        normalized_phone = normalize_phone_number(customer_phone)
        
        # Get or create customer
        customer = store.get_customer_by_phone(normalized_phone)
        if not customer:
            from utils.id_generator import generate_id
            customer_id = generate_id("C")
            customer = store.create("customers", customer_id, {
                "id": customer_id,
                "phone_number": normalized_phone,
                "preferred_language": "sw",
                "loyalty_points": 0,
                "total_orders": 0,
                "total_spent": 0,
                "first_order_completed": False,
                "is_blocked": False,
                "created_at": datetime.now().isoformat()
            })
        
        if customer.get("is_blocked"):
            return None, "Your account has been blocked. Please contact support."
        
        # Validate and build order items
        total_amount = 0
        validated_items = []
        
        for cart_item in cart_items:
            product = store.get("products", cart_item.get("product_id"))
            if not product:
                return None, f"Product {cart_item.get('product_id')} not found"
            
            quantity = cart_item.get("quantity", 1)
            if product.get("stock_quantity", 0) < quantity:
                return None, f"Sorry, {product['name']} is out of stock"
            
            item_total = product["price"] * quantity
            validated_items.append({
                "product_id": product["id"],
                "product_name": product["name"],
                "quantity": quantity,
                "unit_price": product["price"],
                "total_price": item_total
            })
            total_amount += item_total
        
        # Generate order
        order_id = generate_order_id()
        payment_link = generate_payment_link(order_id, total_amount, normalized_phone)
        
        order_data = {
            "id": order_id,
            "customer_id": customer["id"],
            "customer_phone": normalized_phone,
            "merchant_id": merchant_id,
            "items": validated_items,
            "total_amount": total_amount,
            "currency": "TZS",
            "status": OrderStatus.PENDING.value,
            "payment_link": payment_link,
            "channel": channel,
            "session_id": session_id,
            "created_at": datetime.now().isoformat()
        }
        
        created_order = store.create("orders", order_id, order_data)
        
        # Update stock
        for item in validated_items:
            product = store.get("products", item["product_id"])
            new_stock = product["stock_quantity"] - item["quantity"]
            store.update("products", item["product_id"], {"stock_quantity": new_stock})
        
        # Update customer stats
        store.update("customers", customer["id"], {
            "total_orders": customer.get("total_orders", 0) + 1,
            "last_order_at": datetime.now().isoformat()
        })
        
        return created_order, None
    
    def get_order_tracking_info(self, order_id: str) -> Optional[Dict]:
        """
        Get order tracking information
        
        Args:
            order_id: Order ID to track
        
        Returns:
            Tracking information dict or None
        """
        order = store.get("orders", order_id.upper())
        if not order:
            return None
        
        status_messages = {
            "pending": "Waiting for payment",
            "confirmed": "Order confirmed, awaiting processing",
            "paid": "Payment received, preparing order",
            "processing": "Your order is being prepared",
            "shipped": "Your order is on the way!",
            "delivered": "Order delivered successfully",
            "cancelled": "Order was cancelled"
        }
        
        status_progress = {
            "pending": "1/6",
            "confirmed": "2/6",
            "paid": "3/6",
            "processing": "4/6",
            "shipped": "5/6",
            "delivered": "6/6",
            "cancelled": "Cancelled"
        }
        
        status = order.get("status", "pending")
        
        return {
            "order_id": order["id"],
            "status": status,
            "status_message": status_messages.get(status, "Unknown"),
            "progress": status_progress.get(status, "Unknown"),
            "total_amount": order["total_amount"],
            "items_count": sum(i.get("quantity", 1) for i in order.get("items", [])),
            "created_at": order["created_at"],
            "ussd_text": f"Order {order['id']}\nStatus: {status_messages.get(status, status)}\nProgress: {status_progress.get(status)}\nTotal: TSh{order['total_amount']:,}",
            "sms_text": f"Order #{order['id']}: {status_messages.get(status, status)}. Total: TSh{order['total_amount']:,}"
        }
    
    def confirm_payment(
        self,
        order_id: str,
        payment_reference: str,
        payment_method: str = "MPESA"
    ) -> Tuple[Dict, Optional[str]]:
        """
        Confirm payment for an order
        
        Args:
            order_id: Order ID
            payment_reference: Payment transaction reference
            payment_method: Payment method used
        
        Returns:
            Tuple of (updated_order, error_message)
        """
        order = store.get("orders", order_id)
        if not order:
            return None, "Order not found"
        
        if order["status"] != "pending":
            return None, f"Order is already {order['status']}"
        
        updated = store.update("orders", order_id, {
            "status": OrderStatus.PAID.value,
            "payment_reference": payment_reference,
            "payment_method": payment_method,
            "paid_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        })
        
        # Update customer stats
        customer = store.get("customers", order["customer_id"])
        if customer:
            is_first = not customer.get("first_order_completed", False)
            store.update("customers", customer["id"], {
                "total_spent": customer.get("total_spent", 0) + order["total_amount"],
                "first_order_completed": True
            })
            updated["is_first_order"] = is_first
        
        return updated, None
    
    def get_customer_recent_orders(
        self,
        phone_number: str,
        limit: int = 5
    ) -> List[Dict]:
        """
        Get recent orders for a customer
        
        Args:
            phone_number: Customer phone number
            limit: Max orders to return
        
        Returns:
            List of recent orders
        """
        normalized = normalize_phone_number(phone_number)
        customer = store.get_customer_by_phone(normalized)
        
        if not customer:
            return []
        
        orders = store.get_orders_by_customer(customer["id"])
        orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return orders[:limit]


# Global instance
order_service = OrderService()
