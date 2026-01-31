"""
Recommendation Service - Post-purchase category marketing
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random

from data.store import store
from core.africastalking_client import at_client
from config import settings
from utils.id_generator import generate_id


class RecommendationService:
    """
    Post-purchase recommendation engine
    
    After a successful purchase, sends SMS with 2-3 similar products
    from the same category the customer just purchased.
    """
    
    def __init__(self):
        self.delay_minutes = settings.RECOMMENDATION_DELAY_MINUTES
        self.max_recommendations = settings.MAX_RECOMMENDATIONS_PER_MESSAGE
    
    def create_recommendation(self, order: Dict) -> Optional[Dict]:
        """
        Create recommendation based on purchased items
        
        Args:
            order: Completed order dictionary
        
        Returns:
            Recommendation record if created
        """
        if not order.get("items"):
            return None
        
        customer_phone = order.get("customer_phone")
        
        # Get the first item's category (primary purchase category)
        first_item = order["items"][0]
        product = store.get("products", first_item["product_id"])
        
        if not product:
            return None
        
        category_id = product.get("category_id")
        category = store.get("categories", category_id)
        
        if not category:
            return None
        
        # Get similar products from the same category (excluding purchased ones)
        purchased_ids = [i["product_id"] for i in order["items"]]
        similar_products = self._get_similar_products(category_id, purchased_ids)
        
        if not similar_products:
            return None
        
        # Create recommendation record
        rec_id = generate_id("REC")
        recommendation = {
            "id": rec_id,
            "customer_phone": customer_phone,
            "category_id": category_id,
            "category_name": category["name"],
            "purchased_product_id": first_item["product_id"],
            "order_id": order["id"],
            "recommended_products": similar_products[:self.max_recommendations],
            "sent": False,
            "created_at": datetime.now().isoformat(),
            "scheduled_send_at": (
                datetime.now() + timedelta(minutes=self.delay_minutes)
            ).isoformat()
        }
        
        store.create("recommendations", rec_id, recommendation)
        return recommendation
    
    def _get_similar_products(
        self,
        category_id: str,
        exclude_ids: List[str]
    ) -> List[Dict]:
        """Get similar products from category, excluding already purchased"""
        products = store.get_products_by_category(category_id)
        
        # Filter out purchased products and out-of-stock
        similar = [
            {
                "id": p["id"],
                "name": p["name"],
                "price": p["price"],
                "short_code": p["short_code"]
            }
            for p in products
            if p["id"] not in exclude_ids and p.get("stock_quantity", 0) > 0
        ]
        
        # Shuffle for variety
        random.shuffle(similar)
        
        return similar[:self.max_recommendations]
    
    def send_recommendation(self, recommendation: Dict) -> Dict:
        """
        Send recommendation SMS to customer
        
        Args:
            recommendation: Recommendation record
        
        Returns:
            Send result
        """
        if recommendation.get("sent"):
            return {"success": False, "error": "Already sent"}
        
        products = recommendation.get("recommended_products", [])
        if not products:
            return {"success": False, "error": "No products to recommend"}
        
        # Format message
        message = self._format_recommendation_sms(
            recommendation["category_name"],
            products
        )
        
        # Send SMS
        result = at_client.send_sms(message, [recommendation["customer_phone"]])
        
        if result.get("success"):
            store.update("recommendations", recommendation["id"], {
                "sent": True,
                "sent_at": datetime.now().isoformat()
            })
            return {"success": True, "recommendation_id": recommendation["id"]}
        else:
            return {"success": False, "error": result.get("error")}
    
    def _format_recommendation_sms(
        self,
        category_name: str,
        products: List[Dict]
    ) -> str:
        """Format recommendation SMS message"""
        lines = [f"🛍️ More from {category_name}:\n"]
        
        for p in products:
            lines.append(f"• {p['name']} - TSh{p['price']:,}")
            lines.append(f"  Code: {p['short_code']}")
        
        lines.append(f"\n📱 Reply BUY <code> to order")
        lines.append("or dial *123# to browse")
        
        return "\n".join(lines)
    
    def send_pending_recommendations(self) -> List[Dict]:
        """
        Send all pending recommendations that are due
        
        This should be called periodically (e.g., every 5 minutes)
        
        Returns:
            List of send results
        """
        now = datetime.now().isoformat()
        recommendations = store.get_all("recommendations")
        
        results = []
        for rec in recommendations:
            if rec.get("sent"):
                continue
            
            scheduled_time = rec.get("scheduled_send_at", "")
            if scheduled_time and scheduled_time <= now:
                result = self.send_recommendation(rec)
                results.append({
                    "recommendation_id": rec["id"],
                    "customer_phone": rec["customer_phone"],
                    **result
                })
        
        return results
    
    def get_customer_recommendations(self, phone_number: str) -> List[Dict]:
        """Get recommendation history for a customer"""
        recommendations = store.find("recommendations", {"customer_phone": phone_number})
        return sorted(recommendations, key=lambda x: x.get("created_at", ""), reverse=True)


# Global instance
recommendation_service = RecommendationService()
