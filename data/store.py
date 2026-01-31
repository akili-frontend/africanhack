"""
In-memory JSON data store for Africa Commerce Platform
Thread-safe storage with sample data for Tanzania market
"""
import json
from datetime import datetime, date
from typing import Dict, List, Optional, Any
from threading import Lock
import copy


class DataStore:
    """
    Thread-safe in-memory data store
    All data persisted in memory as JSON-serializable dictionaries
    """
    
    def __init__(self):
        self._lock = Lock()
        self._data: Dict[str, Dict[str, Any]] = {
            "products": {},
            "categories": {},
            "orders": {},
            "customers": {},
            "merchants": {},
            "incentives": {},
            "campaigns": {},
            "ussd_sessions": {},
            "chat_history": {},
            "fraud_tracking": {},
        }
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with sample Tanzania market data"""
        
        # Sample Categories
        self._data["categories"] = {
            "CAT001": {
                "id": "CAT001",
                "name": "Electronics",
                "short_code": "1",
                "description": "Phones, chargers, accessories",
                "is_active": True
            },
            "CAT002": {
                "id": "CAT002",
                "name": "Clothing",
                "short_code": "2",
                "description": "Men and women fashion",
                "is_active": True
            },
            "CAT003": {
                "id": "CAT003",
                "name": "Home & Kitchen",
                "short_code": "3",
                "description": "Household items and appliances",
                "is_active": True
            },
            "CAT004": {
                "id": "CAT004",
                "name": "Food & Groceries",
                "short_code": "4",
                "description": "Fresh produce and packaged foods",
                "is_active": True
            },
        }
        
        # Sample Products (TZS prices)
        self._data["products"] = {
            "P001": {
                "id": "P001",
                "short_code": "11",
                "name": "Phone Charger",
                "description": "Fast USB charger for all phones",
                "price": 15000,
                "currency": "TZS",
                "category_id": "CAT001",
                "merchant_id": "M001",
                "stock_quantity": 50,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P002": {
                "id": "P002",
                "short_code": "12",
                "name": "Bluetooth Earphones",
                "description": "Wireless earphones with mic",
                "price": 35000,
                "currency": "TZS",
                "category_id": "CAT001",
                "merchant_id": "M001",
                "stock_quantity": 30,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P003": {
                "id": "P003",
                "short_code": "13",
                "name": "Smartphone Case",
                "description": "Protective case for smartphones",
                "price": 8000,
                "currency": "TZS",
                "category_id": "CAT001",
                "merchant_id": "M001",
                "stock_quantity": 100,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P004": {
                "id": "P004",
                "short_code": "14",
                "name": "Smart Watch",
                "description": "Fitness tracker with notifications",
                "price": 75000,
                "currency": "TZS",
                "category_id": "CAT001",
                "merchant_id": "M001",
                "stock_quantity": 15,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P005": {
                "id": "P005",
                "short_code": "21",
                "name": "Men's T-Shirt",
                "description": "Cotton t-shirt, various colors",
                "price": 12000,
                "currency": "TZS",
                "category_id": "CAT002",
                "merchant_id": "M001",
                "stock_quantity": 80,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P006": {
                "id": "P006",
                "short_code": "22",
                "name": "Women's Kitenge Dress",
                "description": "Traditional African print dress",
                "price": 45000,
                "currency": "TZS",
                "category_id": "CAT002",
                "merchant_id": "M001",
                "stock_quantity": 25,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P007": {
                "id": "P007",
                "short_code": "31",
                "name": "Electric Kettle",
                "description": "1.5L fast boiling kettle",
                "price": 28000,
                "currency": "TZS",
                "category_id": "CAT003",
                "merchant_id": "M001",
                "stock_quantity": 20,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P008": {
                "id": "P008",
                "short_code": "32",
                "name": "Cooking Pot Set",
                "description": "3-piece stainless steel pots",
                "price": 55000,
                "currency": "TZS",
                "category_id": "CAT003",
                "merchant_id": "M001",
                "stock_quantity": 15,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P009": {
                "id": "P009",
                "short_code": "41",
                "name": "Rice (5kg)",
                "description": "Premium Tanzania rice",
                "price": 18000,
                "currency": "TZS",
                "category_id": "CAT004",
                "merchant_id": "M001",
                "stock_quantity": 100,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
            "P010": {
                "id": "P010",
                "short_code": "42",
                "name": "Cooking Oil (5L)",
                "description": "Vegetable cooking oil",
                "price": 32000,
                "currency": "TZS",
                "category_id": "CAT004",
                "merchant_id": "M001",
                "stock_quantity": 50,
                "is_active": True,
                "created_at": datetime.now().isoformat()
            },
        }
        
        # Sample Merchant
        self._data["merchants"] = {
            "M001": {
                "id": "M001",
                "name": "Duka Kuu Tanzania",
                "phone_number": "+255712345678",
                "email": "dukakuu@example.com",
                "business_type": "General Retail",
                "location": "Dar es Salaam",
                "notification_preferences": {
                    "sms": True,
                    "voice": True,
                    "high_value_voice_threshold": 100000
                },
                "is_active": True,
                "created_at": datetime.now().isoformat()
            }
        }
        
        # Sample Customer
        self._data["customers"] = {
            "C001": {
                "id": "C001",
                "phone_number": "+255787654321",
                "name": "Juma Hassan",
                "preferred_language": "sw",
                "location": "Arusha",
                "loyalty_points": 0,
                "total_orders": 0,
                "total_spent": 0,
                "first_order_completed": False,
                "is_blocked": False,
                "created_at": datetime.now().isoformat()
            }
        }
    
    # Generic CRUD Operations
    def get(self, collection: str, item_id: str) -> Optional[Dict]:
        """Get single item by ID"""
        with self._lock:
            item = self._data.get(collection, {}).get(item_id)
            return copy.deepcopy(item) if item else None
    
    def get_all(self, collection: str) -> List[Dict]:
        """Get all items in a collection"""
        with self._lock:
            return copy.deepcopy(list(self._data.get(collection, {}).values()))
    
    def create(self, collection: str, item_id: str, data: Dict) -> Dict:
        """Create new item"""
        with self._lock:
            if collection not in self._data:
                self._data[collection] = {}
            self._data[collection][item_id] = copy.deepcopy(data)
            return copy.deepcopy(data)
    
    def update(self, collection: str, item_id: str, data: Dict) -> Optional[Dict]:
        """Update existing item"""
        with self._lock:
            if collection in self._data and item_id in self._data[collection]:
                self._data[collection][item_id].update(data)
                return copy.deepcopy(self._data[collection][item_id])
            return None
    
    def delete(self, collection: str, item_id: str) -> bool:
        """Delete item by ID"""
        with self._lock:
            if collection in self._data and item_id in self._data[collection]:
                del self._data[collection][item_id]
                return True
            return False
    
    def find(self, collection: str, filters: Dict) -> List[Dict]:
        """Find items matching filters"""
        with self._lock:
            results = []
            for item in self._data.get(collection, {}).values():
                match = all(item.get(k) == v for k, v in filters.items())
                if match:
                    results.append(copy.deepcopy(item))
            return results
    
    def find_one(self, collection: str, filters: Dict) -> Optional[Dict]:
        """Find first item matching filters"""
        results = self.find(collection, filters)
        return results[0] if results else None
    
    # Specialized Queries
    def get_products_by_category(self, category_id: str) -> List[Dict]:
        """Get all products in a category"""
        return self.find("products", {"category_id": category_id, "is_active": True})
    
    def get_product_by_shortcode(self, short_code: str) -> Optional[Dict]:
        """Get product by USSD short code"""
        return self.find_one("products", {"short_code": short_code, "is_active": True})
    
    def get_category_by_shortcode(self, short_code: str) -> Optional[Dict]:
        """Get category by USSD short code"""
        return self.find_one("categories", {"short_code": short_code, "is_active": True})
    
    def get_customer_by_phone(self, phone_number: str) -> Optional[Dict]:
        """Get customer by phone number"""
        return self.find_one("customers", {"phone_number": phone_number})
    
    def get_orders_by_customer(self, customer_id: str) -> List[Dict]:
        """Get all orders for a customer"""
        return self.find("orders", {"customer_id": customer_id})
    
    def get_orders_by_merchant(self, merchant_id: str) -> List[Dict]:
        """Get all orders for a merchant"""
        return self.find("orders", {"merchant_id": merchant_id})
    
    # USSD Session Management
    def get_ussd_session(self, session_id: str) -> Optional[Dict]:
        """Get USSD session data"""
        return self.get("ussd_sessions", session_id)
    
    def save_ussd_session(self, session_id: str, data: Dict) -> Dict:
        """Save or update USSD session"""
        with self._lock:
            if "ussd_sessions" not in self._data:
                self._data["ussd_sessions"] = {}
            self._data["ussd_sessions"][session_id] = copy.deepcopy(data)
            return copy.deepcopy(data)
    
    def delete_ussd_session(self, session_id: str) -> bool:
        """Delete USSD session"""
        return self.delete("ussd_sessions", session_id)
    
    # Chat History for AI Context
    def get_chat_history(self, phone_number: str, limit: int = 5) -> List[Dict]:
        """Get recent chat history for a phone number"""
        with self._lock:
            history = self._data.get("chat_history", {}).get(phone_number, [])
            return copy.deepcopy(history[-limit:])
    
    def add_chat_message(self, phone_number: str, role: str, content: str):
        """Add message to chat history"""
        with self._lock:
            if "chat_history" not in self._data:
                self._data["chat_history"] = {}
            if phone_number not in self._data["chat_history"]:
                self._data["chat_history"][phone_number] = []
            
            self._data["chat_history"][phone_number].append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })
            
            # Keep only last 10 messages
            if len(self._data["chat_history"][phone_number]) > 10:
                self._data["chat_history"][phone_number] = \
                    self._data["chat_history"][phone_number][-10:]
    
    # Fraud Tracking
    def get_fraud_record(self, phone_number: str) -> Optional[Dict]:
        """Get fraud tracking record for customer"""
        return self.get("fraud_tracking", phone_number)
    
    def update_fraud_record(self, phone_number: str, data: Dict) -> Dict:
        """Update fraud tracking record"""
        with self._lock:
            today = date.today().isoformat()
            if "fraud_tracking" not in self._data:
                self._data["fraud_tracking"] = {}
            
            existing = self._data["fraud_tracking"].get(phone_number, {})
            
            # Reset daily counters if new day
            if existing.get("last_reset_date") != today:
                existing = {
                    "phone_number": phone_number,
                    "daily_airtime_total": 0,
                    "daily_order_count": 0,
                    "daily_incentive_count": 0,
                    "last_reset_date": today
                }
            
            existing.update(data)
            self._data["fraud_tracking"][phone_number] = existing
            return copy.deepcopy(existing)
    
    def export_all(self) -> Dict:
        """Export all data as JSON (for debugging)"""
        with self._lock:
            return copy.deepcopy(self._data)


# Global store instance
store = DataStore()
