"""
AI Chatbot Service - OpenAI-powered conversational commerce via SMS
"""
from datetime import datetime
from typing import Dict, List, Optional
import json
import os

from openai import OpenAI

from data.store import store
from config import settings


class ChatbotService:
    """
    OpenAI-powered chatbot for SMS conversations
    Handles product inquiries, order tracking, and general support
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with store context"""
        return """You are a helpful shopping assistant for Duka Kuu, a retail store in Tanzania.

Your role is to:
1. Help customers find products and answer questions
2. Assist with placing orders
3. Provide order tracking information
4. Answer general support questions

Important guidelines:
- Keep responses SHORT (under 160 characters when possible for SMS)
- Use simple, clear language
- Include prices in TZS (Tanzanian Shillings)
- Be friendly and helpful (use "Karibu" for welcome)
- If customer wants to buy, tell them to reply "BUY <product_code>"
- If customer wants to track order, tell them to reply "TRACK <order_id>"
- For complex orders, suggest dialing *123# for USSD menu

Available commands to mention:
- MENU - View products
- BUY <code> - Quick order (e.g., BUY 11)
- TRACK <order_id> - Track order
- HELP - Get assistance

You have access to these tools to look up information:
- get_products: Get available products
- get_product_by_code: Get specific product details
- track_order: Get order status
- get_customer_orders: Get customer's recent orders

Always be concise - SMS messages are limited!"""
    
    def process_message(self, phone_number: str, message: str) -> str:
        """
        Process incoming message and generate AI response
        
        Args:
            phone_number: Customer's phone number
            message: Incoming message text
        
        Returns:
            AI-generated response (SMS-friendly length)
        """
        # Get chat history for context
        history = store.get_chat_history(phone_number, limit=5)
        
        # Build messages array
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add relevant context
        context = self._get_context(phone_number, message)
        if context:
            messages.append({
                "role": "system",
                "content": f"Context:\n{context}"
            })
        
        # Add chat history
        for msg in history:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=200,  # Keep responses short for SMS
                temperature=0.7
            )
            
            reply = response.choices[0].message.content.strip()
            
            # Ensure response isn't too long for SMS
            if len(reply) > 450:
                reply = reply[:447] + "..."
            
            return reply
            
        except Exception as e:
            print(f"Chatbot error: {e}")
            return (
                "Samahani! I'm having trouble right now.\n"
                "Please dial *123# or reply HELP."
            )
    
    def _get_context(self, phone_number: str, message: str) -> str:
        """Get relevant context for the conversation"""
        context_parts = []
        
        # Check if asking about products
        message_lower = message.lower()
        if any(word in message_lower for word in ["product", "buy", "price", "bidhaa", "bei", "available"]):
            products = self._get_products_context()
            context_parts.append(f"Available products:\n{products}")
        
        # Check if asking about orders
        if any(word in message_lower for word in ["order", "track", "status", "delivery", "agizo"]):
            orders = self._get_customer_orders_context(phone_number)
            if orders:
                context_parts.append(f"Customer's recent orders:\n{orders}")
        
        # Check for specific product code mention
        import re
        code_match = re.search(r'\b(\d{2})\b', message)
        if code_match:
            code = code_match.group(1)
            product = store.get_product_by_shortcode(code)
            if product:
                context_parts.append(
                    f"Product {code}: {product['name']} - TSh{product['price']:,} "
                    f"({'In Stock' if product.get('stock_quantity', 0) > 0 else 'Out of Stock'})"
                )
        
        return "\n\n".join(context_parts)
    
    def _get_products_context(self) -> str:
        """Get products summary for context"""
        categories = store.get_all("categories")
        lines = []
        
        for cat in categories[:4]:
            if not cat.get("is_active"):
                continue
            products = store.get_products_by_category(cat["id"])[:3]
            if products:
                lines.append(f"{cat['name']}:")
                for p in products:
                    stock = "In Stock" if p.get("stock_quantity", 0) > 0 else "Out of Stock"
                    lines.append(f"  Code {p['short_code']}: {p['name']} - TSh{p['price']:,} ({stock})")
        
        return "\n".join(lines)
    
    def _get_customer_orders_context(self, phone_number: str) -> str:
        """Get customer's recent orders for context"""
        from utils.validators import normalize_phone_number
        
        normalized = normalize_phone_number(phone_number)
        customer = store.get_customer_by_phone(normalized)
        
        if not customer:
            return ""
        
        orders = store.get_orders_by_customer(customer["id"])
        if not orders:
            return "No orders found for this customer."
        
        # Get last 3 orders
        orders = sorted(orders, key=lambda x: x.get("created_at", ""), reverse=True)[:3]
        
        lines = []
        for order in orders:
            lines.append(f"- {order['id']}: {order['status'].upper()}, TSh{order['total_amount']:,}")
        
        return "\n".join(lines)
    
    def handle_product_question(self, product_code: str) -> str:
        """Handle specific product question"""
        product = store.get_product_by_shortcode(product_code)
        if not product:
            return f"Product code {product_code} not found. Reply MENU to see products."
        
        stock = "Available" if product.get("stock_quantity", 0) > 0 else "Out of Stock"
        
        return (
            f"📦 {product['name']}\n"
            f"💰 TSh{product['price']:,}\n"
            f"📊 {stock}\n\n"
            f"To buy, reply: BUY {product['short_code']}"
        )
    
    def handle_order_question(self, order_id: str) -> str:
        """Handle order tracking question"""
        from services.order_service import order_service
        
        tracking = order_service.get_order_tracking_info(order_id)
        if not tracking:
            return f"Order {order_id} not found. Check the ID and try again."
        
        return tracking["sms_text"]


# Global instance
chatbot_service = ChatbotService()
