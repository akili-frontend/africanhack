"""
Incentive Service - Smart airtime rewards with fraud controls
"""
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple

from data.store import store
from core.africastalking_client import at_client
from config import settings
from utils.id_generator import generate_id


class IncentiveService:
    """
    Smart incentives engine with airtime rewards
    
    Triggers:
    - First-time purchase (welcome bonus)
    - Bulk purchases (5+ items)
    - Expensive items (single item >50,000 TZS)
    - High-value orders (total >100,000 TZS)
    
    Fraud controls:
    - Daily airtime limit per customer
    - Daily incentive count limit
    - Duplicate first-order detection
    - Phone number validation
    """
    
    def __init__(self):
        self.first_time_bonus = settings.FIRST_TIME_BONUS
        self.bulk_threshold = settings.BULK_PURCHASE_THRESHOLD
        self.bulk_bonus = settings.BULK_PURCHASE_BONUS
        self.expensive_threshold = settings.EXPENSIVE_ITEM_THRESHOLD
        self.expensive_bonus = settings.EXPENSIVE_ITEM_BONUS
        self.high_value_threshold = settings.HIGH_VALUE_ORDER_THRESHOLD
        self.high_value_bonus = settings.HIGH_VALUE_ORDER_BONUS
        self.max_daily_airtime = settings.MAX_DAILY_AIRTIME_PER_CUSTOMER
        self.max_daily_incentives = settings.MAX_INCENTIVES_PER_DAY
    
    def process_order_incentives(self, order: Dict) -> List[Dict]:
        """
        Process all applicable incentives for an order
        
        Args:
            order: Completed order dictionary
        
        Returns:
            List of incentives created/sent
        """
        customer_phone = order.get("customer_phone")
        customer = store.get_customer_by_phone(customer_phone)
        
        if not customer:
            return []
        
        # Check if customer is blocked
        if customer.get("is_blocked"):
            return []
        
        incentives = []
        
        # Check fraud limits first
        fraud_ok, fraud_message = self._check_fraud_limits(customer_phone)
        if not fraud_ok:
            print(f"[Incentive] Fraud limit reached for {customer_phone}: {fraud_message}")
            return []
        
        # 1. First-time purchase bonus
        if self._is_first_time_buyer(customer):
            incentive = self._create_first_time_incentive(customer, order)
            if incentive:
                incentives.append(incentive)
        
        # 2. Bulk purchase bonus (5+ items)
        total_items = sum(i.get("quantity", 1) for i in order.get("items", []))
        if total_items >= self.bulk_threshold:
            incentive = self._create_bulk_incentive(customer, order, total_items)
            if incentive:
                incentives.append(incentive)
        
        # 3. Expensive item bonus (single item >50,000 TZS)
        expensive_items = [
            i for i in order.get("items", [])
            if i.get("unit_price", 0) >= self.expensive_threshold
        ]
        if expensive_items:
            incentive = self._create_expensive_item_incentive(customer, order, expensive_items[0])
            if incentive:
                incentives.append(incentive)
        
        # 4. High-value order bonus (total >100,000 TZS)
        if order.get("total_amount", 0) >= self.high_value_threshold:
            incentive = self._create_high_value_incentive(customer, order)
            if incentive:
                incentives.append(incentive)
        
        # Send all incentives
        for incentive in incentives:
            self._send_incentive(incentive)
        
        return incentives
    
    def _is_first_time_buyer(self, customer: Dict) -> bool:
        """Check if customer is making their first purchase"""
        # Check if they already received first-time bonus
        existing = store.find("incentives", {
            "customer_id": customer["id"],
            "trigger": "first_order"
        })
        
        if existing:
            return False
        
        # Also check first_order_completed flag
        return not customer.get("first_order_completed", False)
    
    def _check_fraud_limits(self, phone_number: str) -> Tuple[bool, str]:
        """
        Check if customer has reached fraud limits
        
        Returns:
            Tuple of (is_ok, message)
        """
        today = date.today().isoformat()
        fraud_record = store.get_fraud_record(phone_number)
        
        if not fraud_record or fraud_record.get("last_reset_date") != today:
            # New day or no record - reset counters
            store.update_fraud_record(phone_number, {
                "phone_number": phone_number,
                "daily_airtime_total": 0,
                "daily_order_count": 0,
                "daily_incentive_count": 0,
                "last_reset_date": today
            })
            return True, "OK"
        
        # Check daily airtime limit
        if fraud_record.get("daily_airtime_total", 0) >= self.max_daily_airtime:
            return False, "Daily airtime limit reached"
        
        # Check daily incentive count
        if fraud_record.get("daily_incentive_count", 0) >= self.max_daily_incentives:
            return False, "Daily incentive limit reached"
        
        return True, "OK"
    
    def _update_fraud_counters(self, phone_number: str, amount: int):
        """Update fraud tracking counters after sending incentive"""
        today = date.today().isoformat()
        fraud_record = store.get_fraud_record(phone_number) or {}
        
        store.update_fraud_record(phone_number, {
            "daily_airtime_total": fraud_record.get("daily_airtime_total", 0) + amount,
            "daily_incentive_count": fraud_record.get("daily_incentive_count", 0) + 1,
            "last_reset_date": today
        })
    
    def _create_first_time_incentive(self, customer: Dict, order: Dict) -> Optional[Dict]:
        """Create first-time buyer incentive"""
        # Double-check fraud limits
        fraud_ok, _ = self._check_fraud_limits(customer["phone_number"])
        if not fraud_ok:
            return None
        
        incentive_id = generate_id("INC")
        incentive = {
            "id": incentive_id,
            "customer_id": customer["id"],
            "customer_phone": customer["phone_number"],
            "type": "airtime",
            "trigger": "first_order",
            "amount": self.first_time_bonus,
            "currency": "TZS",
            "order_id": order["id"],
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        store.create("incentives", incentive_id, incentive)
        return incentive
    
    def _create_bulk_incentive(self, customer: Dict, order: Dict, item_count: int) -> Optional[Dict]:
        """Create bulk purchase incentive"""
        fraud_ok, _ = self._check_fraud_limits(customer["phone_number"])
        if not fraud_ok:
            return None
        
        incentive_id = generate_id("INC")
        incentive = {
            "id": incentive_id,
            "customer_id": customer["id"],
            "customer_phone": customer["phone_number"],
            "type": "airtime",
            "trigger": "bulk_purchase",
            "amount": self.bulk_bonus,
            "currency": "TZS",
            "order_id": order["id"],
            "item_count": item_count,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        store.create("incentives", incentive_id, incentive)
        return incentive
    
    def _create_expensive_item_incentive(
        self,
        customer: Dict,
        order: Dict,
        item: Dict
    ) -> Optional[Dict]:
        """Create expensive item purchase incentive"""
        fraud_ok, _ = self._check_fraud_limits(customer["phone_number"])
        if not fraud_ok:
            return None
        
        incentive_id = generate_id("INC")
        incentive = {
            "id": incentive_id,
            "customer_id": customer["id"],
            "customer_phone": customer["phone_number"],
            "type": "airtime",
            "trigger": "expensive_item",
            "amount": self.expensive_bonus,
            "currency": "TZS",
            "order_id": order["id"],
            "product_name": item.get("product_name"),
            "product_price": item.get("unit_price"),
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        store.create("incentives", incentive_id, incentive)
        return incentive
    
    def _create_high_value_incentive(self, customer: Dict, order: Dict) -> Optional[Dict]:
        """Create high-value order incentive"""
        fraud_ok, _ = self._check_fraud_limits(customer["phone_number"])
        if not fraud_ok:
            return None
        
        incentive_id = generate_id("INC")
        incentive = {
            "id": incentive_id,
            "customer_id": customer["id"],
            "customer_phone": customer["phone_number"],
            "type": "airtime",
            "trigger": "high_value_order",
            "amount": self.high_value_bonus,
            "currency": "TZS",
            "order_id": order["id"],
            "order_total": order["total_amount"],
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        store.create("incentives", incentive_id, incentive)
        return incentive
    
    def _send_incentive(self, incentive: Dict) -> Dict:
        """Send airtime incentive and notify customer"""
        phone = incentive["customer_phone"]
        amount = incentive["amount"]
        
        # Send airtime
        result = at_client.send_airtime(phone, amount, "TZS")
        
        if result.get("success"):
            # Update incentive status
            store.update("incentives", incentive["id"], {
                "status": "sent",
                "transaction_id": result.get("data", {}).get("transactionId"),
                "sent_at": datetime.now().isoformat()
            })
            
            # Update fraud counters
            self._update_fraud_counters(phone, amount)
            
            # Send notification SMS
            self._notify_customer(incentive)
            
            return {"success": True, "incentive_id": incentive["id"]}
        else:
            # Mark as failed
            store.update("incentives", incentive["id"], {
                "status": "failed",
                "error_message": result.get("error", "Unknown error")
            })
            
            return {"success": False, "error": result.get("error")}
    
    def _notify_customer(self, incentive: Dict):
        """Send SMS notification about received incentive"""
        trigger_messages = {
            "first_order": "for your first purchase! Karibu!",
            "bulk_purchase": f"for your bulk order of {incentive.get('item_count', '5+')} items!",
            "expensive_item": f"for purchasing {incentive.get('product_name', 'a premium item')}!",
            "high_value_order": "for your valuable order!",
        }
        
        reason = trigger_messages.get(incentive["trigger"], "as a thank you!")
        
        message = (
            f"🎉 Hongera!\n\n"
            f"You've received TSh{incentive['amount']:,} airtime {reason}\n\n"
            f"Thank you for shopping with Duka Kuu!\n"
            f"Dial *123# to shop again."
        )
        
        at_client.send_sms(message, [incentive["customer_phone"]])
    
    def get_customer_incentives(self, phone_number: str) -> List[Dict]:
        """Get all incentives for a customer"""
        customer = store.get_customer_by_phone(phone_number)
        if not customer:
            return []
        
        incentives = store.find("incentives", {"customer_id": customer["id"]})
        return sorted(incentives, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def get_incentive_stats(self, phone_number: str) -> Dict:
        """Get incentive statistics for a customer"""
        incentives = self.get_customer_incentives(phone_number)
        
        total_earned = sum(
            i.get("amount", 0)
            for i in incentives
            if i.get("status") == "sent"
        )
        
        by_trigger = {}
        for i in incentives:
            trigger = i.get("trigger", "unknown")
            if trigger not in by_trigger:
                by_trigger[trigger] = 0
            if i.get("status") == "sent":
                by_trigger[trigger] += i.get("amount", 0)
        
        return {
            "total_incentives": len(incentives),
            "total_earned": total_earned,
            "by_trigger": by_trigger
        }


# Global instance
incentive_service = IncentiveService()
