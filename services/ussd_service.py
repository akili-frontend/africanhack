"""
USSD Service - Session management and menu navigation
Complete commerce flow with order tracking
"""
from datetime import datetime
from typing import Dict, Optional, Tuple
from data.store import store
from models.ussd import USSDRequest, USSDSession, USSDMenus, CartItem
from services.order_service import order_service
from utils.validators import normalize_phone_number
from config import settings


class USSDService:
    """
    USSD session and menu management service
    Handles complete shopping flow including order tracking
    """
    
    def __init__(self):
        self.default_merchant = "M001"
    
    def process_request(self, request: USSDRequest) -> str:
        """
        Main entry point - process USSD request and return response
        
        Args:
            request: USSDRequest with session info and user input
        
        Returns:
            USSD response string (CON or END prefix)
        """
        # Get or create session
        session = self._get_or_create_session(request)
        
        # Parse navigation
        parts = request.get_input_parts()
        
        # Route to appropriate handler
        if len(parts) == 0:
            return self._main_menu(session)
        
        return self._navigate(session, parts)
    
    def _get_or_create_session(self, request: USSDRequest) -> Dict:
        """Get existing session or create new one"""
        session = store.get_ussd_session(request.sessionId)
        
        if not session:
            session = {
                "session_id": request.sessionId,
                "phone_number": normalize_phone_number(request.phoneNumber),
                "service_code": request.serviceCode,
                "current_menu": USSDMenus.MAIN,
                "current_category": None,
                "cart": [],
                "pending_product": None,
                "pending_order_id": None,
                "navigation_stack": [],
                "started_at": datetime.now().isoformat(),
                "last_activity": datetime.now().isoformat()
            }
            store.save_ussd_session(request.sessionId, session)
        
        return session
    
    def _save_session(self, session: Dict):
        """Save session state"""
        session["last_activity"] = datetime.now().isoformat()
        store.save_ussd_session(session["session_id"], session)
    
    def _navigate(self, session: Dict, parts: list) -> str:
        """Navigate through menu based on input sequence"""
        depth = len(parts)
        current_input = parts[-1] if parts else ""
        
        # Main menu selections
        if depth == 1:
            if current_input == "1":
                return self._categories_menu(session)
            elif current_input == "2":
                return self._cart_menu(session)
            elif current_input == "3":
                return self._order_tracking_prompt(session)
            elif current_input == "4":
                return self._my_orders_menu(session)
            elif current_input == "5":
                return self._help_menu(session)
            elif current_input == "0":
                return "END Asante! Thank you for visiting. Dial *123# anytime."
            else:
                return self._main_menu(session, error="Invalid choice")
        
        # Category browsing
        if depth == 2 and parts[0] == "1":
            return self._handle_category_selection(session, current_input)
        
        # Product selection within category
        if depth == 3 and parts[0] == "1":
            return self._handle_product_selection(session, current_input)
        
        # Add to cart confirmation
        if depth == 4 and parts[0] == "1":
            return self._handle_add_to_cart(session, current_input, parts)
        
        # Cart operations
        if parts[0] == "2":
            return self._handle_cart_operations(session, parts)
        
        # Order tracking
        if parts[0] == "3":
            return self._handle_order_tracking(session, parts)
        
        # My orders
        if parts[0] == "4":
            return self._handle_my_orders(session, parts)
        
        return self._main_menu(session, error="Invalid selection")
    
    # ==================== Menu Handlers ====================
    
    def _main_menu(self, session: Dict, error: str = None) -> str:
        """Display main menu"""
        cart_count = len(session.get("cart", []))
        cart_text = f" ({cart_count})" if cart_count > 0 else ""
        
        response = "CON "
        if error:
            response += f"{error}\n"
        
        response += "Welcome to Duka Kuu\n"
        response += "1. Browse Products\n"
        response += f"2. My Cart{cart_text}\n"
        response += "3. Track Order\n"
        response += "4. My Orders\n"
        response += "5. Help\n"
        response += "0. Exit"
        
        return response
    
    def _categories_menu(self, session: Dict) -> str:
        """Display product categories"""
        categories = store.get_all("categories")
        active_categories = [c for c in categories if c.get("is_active", True)]
        
        if not active_categories:
            return "END No categories available. Please try again later."
        
        response = "CON Select Category:\n"
        for cat in active_categories:
            response += f"{cat['short_code']}. {cat['name']}\n"
        response += "0. Back"
        
        return response
    
    def _handle_category_selection(self, session: Dict, category_code: str) -> str:
        """Handle category selection - show products"""
        if category_code == "0":
            return self._main_menu(session)
        
        category = store.get_category_by_shortcode(category_code)
        if not category:
            return self._categories_menu(session) + "\nInvalid category"
        
        session["current_category"] = category["id"]
        self._save_session(session)
        
        products = store.get_products_by_category(category["id"])
        if not products:
            return f"END No products in {category['name']}. Check back soon!"
        
        # Send SMS with full product list if more than 5 products
        if len(products) > 5:
            self._send_products_sms(session["phone_number"], products, category["name"])
            response = f"CON {category['name']} (SMS sent with full list)\n"
        else:
            response = f"CON {category['name']}:\n"
        
        # Show first 5 products
        for p in products[:5]:
            response += f"{p['short_code']}. {p['name']} TSh{p['price']:,}\n"
        
        if len(products) > 5:
            response += f"...and {len(products) - 5} more (check SMS)\n"
        
        response += "0. Back"
        return response
    
    def _handle_product_selection(self, session: Dict, product_code: str) -> str:
        """Handle product selection - show details"""
        if product_code == "0":
            return self._categories_menu(session)
        
        product = store.get_product_by_shortcode(product_code)
        if not product:
            return "CON Product not found. Please enter valid code.\n0. Back"
        
        session["pending_product"] = product
        self._save_session(session)
        
        stock_status = "In Stock" if product.get("stock_quantity", 0) > 0 else "Out of Stock"
        
        response = f"CON {product['name']}\n"
        response += f"Price: TSh{product['price']:,}\n"
        response += f"Status: {stock_status}\n"
        response += "1. Add to Cart\n"
        response += "2. Add Multiple\n"
        response += "0. Back"
        
        return response
    
    def _handle_add_to_cart(self, session: Dict, action: str, parts: list) -> str:
        """Handle adding product to cart"""
        product = session.get("pending_product")
        if not product:
            return self._main_menu(session, error="Session expired")
        
        if action == "0":
            return self._handle_category_selection(session, parts[1])
        
        if action == "1":
            # Add 1 to cart
            return self._add_product_to_cart(session, product, 1)
        
        if action == "2":
            # Prompt for quantity
            return f"CON Enter quantity for {product['name']}:"
        
        # If numeric, treat as quantity
        if action.isdigit():
            quantity = int(action)
            if quantity < 1 or quantity > 99:
                return "CON Invalid quantity. Enter 1-99:\n0. Cancel"
            return self._add_product_to_cart(session, product, quantity)
        
        return "CON Invalid choice\n1. Add to Cart\n0. Back"
    
    def _add_product_to_cart(self, session: Dict, product: Dict, quantity: int) -> str:
        """Add product to cart and return confirmation"""
        cart = session.get("cart", [])
        
        # Check if product already in cart
        for item in cart:
            if item.get("product_id") == product["id"]:
                item["quantity"] += quantity
                item["total_price"] = item["unit_price"] * item["quantity"]
                self._save_session(session)
                
                total = sum(i.get("total_price", 0) for i in cart)
                return (
                    f"CON Updated! {product['name']} x{item['quantity']}\n"
                    f"Cart Total: TSh{total:,}\n"
                    f"1. Continue Shopping\n"
                    f"2. View Cart\n"
                    f"0. Main Menu"
                )
        
        # Add new item
        cart_item = {
            "product_id": product["id"],
            "product_name": product["name"],
            "short_code": product["short_code"],
            "quantity": quantity,
            "unit_price": product["price"],
            "total_price": product["price"] * quantity
        }
        cart.append(cart_item)
        session["cart"] = cart
        session["pending_product"] = None
        self._save_session(session)
        
        total = sum(i.get("total_price", 0) for i in cart)
        
        return (
            f"CON Added! {product['name']} x{quantity}\n"
            f"Cart Total: TSh{total:,}\n"
            f"1. Continue Shopping\n"
            f"2. View Cart\n"
            f"0. Main Menu"
        )
    
    def _cart_menu(self, session: Dict) -> str:
        """Display cart contents"""
        cart = session.get("cart", [])
        
        if not cart:
            return "CON Your cart is empty.\n1. Browse Products\n0. Main Menu"
        
        total = sum(i.get("total_price", 0) for i in cart)
        items_count = sum(i.get("quantity", 1) for i in cart)
        
        response = f"CON Cart ({items_count} items):\n"
        for item in cart[:4]:  # Show first 4 items
            response += f"- {item['product_name']} x{item['quantity']} = TSh{item['total_price']:,}\n"
        
        if len(cart) > 4:
            response += f"... +{len(cart) - 4} more items\n"
        
        response += f"Total: TSh{total:,}\n"
        response += "1. Checkout\n"
        response += "2. Clear Cart\n"
        response += "0. Back"
        
        return response
    
    def _handle_cart_operations(self, session: Dict, parts: list) -> str:
        """Handle cart operations (checkout, clear)"""
        if len(parts) < 2:
            return self._cart_menu(session)
        
        action = parts[1]
        
        if action == "0":
            return self._main_menu(session)
        
        if action == "1":
            # Checkout
            return self._checkout_menu(session, parts)
        
        if action == "2":
            # Clear cart
            session["cart"] = []
            self._save_session(session)
            return "CON Cart cleared!\n1. Browse Products\n0. Main Menu"
        
        return self._cart_menu(session)
    
    def _checkout_menu(self, session: Dict, parts: list) -> str:
        """Handle checkout flow"""
        cart = session.get("cart", [])
        if not cart:
            return "CON Your cart is empty.\n1. Browse Products\n0. Main Menu"
        
        total = sum(i.get("total_price", 0) for i in cart)
        
        if len(parts) == 2:
            # Show payment options
            response = f"CON Order Total: TSh{total:,}\n"
            response += "Select Payment:\n"
            response += "1. M-Pesa\n"
            response += "2. Tigo Pesa\n"
            response += "3. Airtel Money\n"
            response += "4. Pay Later (Link via SMS)\n"
            response += "0. Back"
            return response
        
        if len(parts) >= 3:
            payment_method = parts[2]
            
            if payment_method == "0":
                return self._cart_menu(session)
            
            # Create order
            return self._create_order(session, payment_method)
        
        return self._cart_menu(session)
    
    def _create_order(self, session: Dict, payment_option: str) -> str:
        """Create order and process payment"""
        cart = session.get("cart", [])
        
        payment_methods = {
            "1": "MPESA",
            "2": "TIGOPESA",
            "3": "AIRTELMONEY",
            "4": "PAY_LATER"
        }
        
        payment_method = payment_methods.get(payment_option, "PAY_LATER")
        
        # Convert cart to order items
        cart_items = [
            {"product_id": item["product_id"], "quantity": item["quantity"]}
            for item in cart
        ]
        
        order, error = order_service.create_order_from_cart(
            customer_phone=session["phone_number"],
            cart_items=cart_items,
            merchant_id=self.default_merchant,
            channel="USSD",
            session_id=session["session_id"]
        )
        
        if error:
            return f"END Error: {error}\nPlease try again."
        
        # Clear cart
        session["cart"] = []
        session["pending_order_id"] = order["id"]
        self._save_session(session)
        
        if payment_method == "PAY_LATER":
            # Send payment link via SMS
            self._send_payment_sms(session["phone_number"], order)
            return (
                f"END Order Created: {order['id']}\n"
                f"Total: TSh{order['total_amount']:,}\n\n"
                f"Payment link sent to your phone via SMS.\n"
                f"Track order: Dial *123# > Track Order"
            )
        else:
            # For mobile money, would trigger STK push
            return (
                f"END Order: {order['id']}\n"
                f"Total: TSh{order['total_amount']:,}\n\n"
                f"Complete payment via {payment_method}.\n"
                f"You will receive confirmation SMS.\n"
                f"Track order: Dial *123# > Track Order"
            )
    
    def _order_tracking_prompt(self, session: Dict) -> str:
        """Prompt for order ID to track"""
        return "CON Enter Order ID:\n(e.g., ORD-20260131-AB12)\n\n0. Main Menu"
    
    def _handle_order_tracking(self, session: Dict, parts: list) -> str:
        """Handle order tracking flow"""
        if len(parts) < 2:
            return self._order_tracking_prompt(session)
        
        order_id = parts[1].upper()
        
        if order_id == "0":
            return self._main_menu(session)
        
        tracking = order_service.get_order_tracking_info(order_id)
        
        if not tracking:
            return (
                "CON Order not found.\n"
                "Check Order ID and try again.\n\n"
                "1. Try Again\n"
                "0. Main Menu"
            )
        
        return f"END {tracking['ussd_text']}"
    
    def _my_orders_menu(self, session: Dict) -> str:
        """Show customer's recent orders"""
        orders = order_service.get_customer_recent_orders(session["phone_number"], limit=5)
        
        if not orders:
            return "CON No orders found.\n1. Browse Products\n0. Main Menu"
        
        response = "CON Recent Orders:\n"
        for i, order in enumerate(orders, 1):
            status = order.get("status", "unknown").upper()
            response += f"{i}. {order['id']} - {status}\n"
        
        response += "\nEnter order # for details\n0. Main Menu"
        return response
    
    def _handle_my_orders(self, session: Dict, parts: list) -> str:
        """Handle my orders selection"""
        if len(parts) < 2:
            return self._my_orders_menu(session)
        
        selection = parts[1]
        
        if selection == "0":
            return self._main_menu(session)
        
        if selection.isdigit():
            idx = int(selection) - 1
            orders = order_service.get_customer_recent_orders(session["phone_number"], limit=5)
            
            if 0 <= idx < len(orders):
                order = orders[idx]
                tracking = order_service.get_order_tracking_info(order["id"])
                return f"END {tracking['ussd_text']}"
        
        return self._my_orders_menu(session)
    
    def _help_menu(self, session: Dict) -> str:
        """Display help menu"""
        return (
            "END Need help?\n\n"
            "📞 Call: +255123456789\n"
            "📱 SMS: Send HELP to 12345\n"
            "🌐 Web: www.dukakuu.co.tz\n\n"
            "Dial *123# to shop anytime!"
        )
    
    # ==================== SMS Helpers ====================
    
    def _send_products_sms(self, phone: str, products: list, category_name: str):
        """Send product list via SMS (stub - implement with AT client)"""
        # This would use the Africa's Talking SMS API
        # For now, just log the intent
        message_lines = [f"{category_name} Products:"]
        for p in products[:10]:
            message_lines.append(f"{p['short_code']}. {p['name']} - TSh{p['price']:,}")
        message_lines.append("\nReply with code to order!")
        
        # Would call: at_client.send_sms(message, [phone])
        print(f"[SMS] To {phone}: {chr(10).join(message_lines)}")
    
    def _send_payment_sms(self, phone: str, order: Dict):
        """Send payment link via SMS (stub - implement with AT client)"""
        message = (
            f"Order #{order['id']}\n"
            f"Total: TSh{order['total_amount']:,}\n"
            f"Pay here: {order['payment_link']}\n"
            f"Or dial *123# > Track Order"
        )
        
        # Would call: at_client.send_sms(message, [phone])
        print(f"[SMS] To {phone}: {message}")


# Global instance
ussd_service = USSDService()
