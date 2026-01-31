"""
Africa Commerce Platform - Main Application

A complete retail, customer service, marketing, and business management platform
optimized for African markets with SMS, USSD, Voice, and AI chatbot integration.

Built for Tanzania market with TZS currency and mobile money support.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import uvicorn
import os

load_dotenv()

from config import settings
from data.store import store

# Import routers
from routers.products import router as products_router
from routers.categories import router as categories_router
from routers.orders import router as orders_router
from routers.customers import router as customers_router
from routers.merchants import router as merchants_router
from routers.ussd import router as ussd_router
from routers.sms import router as sms_router
from routers.voice import router as voice_router
from routers.incentives import router as incentives_router
from routers.campaigns import router as campaigns_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown events"""
    # Startup
    print("=" * 60)
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"📍 Tanzania Market - Currency: {settings.DEFAULT_CURRENCY}")
    print(f"📱 USSD Code: {settings.USSD_SERVICE_CODE}")
    print("=" * 60)
    print("\n📊 Sample data loaded:")
    print(f"   - Categories: {len(store.get_all('categories'))}")
    print(f"   - Products: {len(store.get_all('products'))}")
    print(f"   - Merchants: {len(store.get_all('merchants'))}")
    print(f"   - Customers: {len(store.get_all('customers'))}")
    print("\n" + "=" * 60)
    
    yield
    
    # Shutdown
    print("\n👋 Shutting down Africa Commerce Platform...")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
## Africa Commerce Platform

A multi-channel commerce platform built for African markets, featuring:

### Channels
- **USSD** - Complete shopping flow for feature phones
- **SMS** - Two-way messaging with AI chatbot
- **Voice** - IVR and merchant call alerts
- **Mobile Money** - M-Pesa, Tigo Pesa, Airtel Money integration

### Features
- 📦 Product management with USSD-friendly codes
- 🛒 Order management with unique IDs
- 👥 Customer and merchant management
- 🔔 Automated notifications and alerts
- 🎁 Smart incentives with airtime rewards
- 📊 Marketing campaigns and recommendations
- 🤖 AI-powered chatbot for customer support

### Currency
All prices in Tanzanian Shillings (TZS)
    """,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


# Include routers
app.include_router(products_router)
app.include_router(categories_router)
app.include_router(orders_router)
app.include_router(customers_router)
app.include_router(merchants_router)
app.include_router(ussd_router)
app.include_router(sms_router)
app.include_router(voice_router)
app.include_router(incentives_router)
app.include_router(campaigns_router)


# ==================== Root Endpoints ====================

@app.get("/", tags=["Root"])
async def root():
    """API root - service info"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "currency": settings.DEFAULT_CURRENCY,
        "ussd_code": settings.USSD_SERVICE_CODE,
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "products": "/api/products",
            "orders": "/api/orders",
            "customers": "/api/customers",
            "merchants": "/api/merchants",
            "categories": "/api/categories",
            "ussd": "/ussd",
            "sms": "/sms/callback",
            "voice": "/voice/callback",
            "incentives": "/api/incentives",
            "campaigns": "/api/campaigns"
        }
    }


@app.get("/health", tags=["Root"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/stats", tags=["Root"])
async def get_stats():
    """Get platform statistics"""
    orders = store.get_all("orders")
    customers = store.get_all("customers")
    products = store.get_all("products")
    incentives = store.get_all("incentives")
    
    total_revenue = sum(
        o.get("total_amount", 0)
        for o in orders
        if o.get("status") in ["paid", "processing", "shipped", "delivered"]
    )
    
    total_airtime_sent = sum(
        i.get("amount", 0)
        for i in incentives
        if i.get("status") == "sent"
    )
    
    return {
        "orders": {
            "total": len(orders),
            "pending": len([o for o in orders if o.get("status") == "pending"]),
            "paid": len([o for o in orders if o.get("status") == "paid"]),
            "delivered": len([o for o in orders if o.get("status") == "delivered"])
        },
        "customers": {
            "total": len(customers),
            "active": len([c for c in customers if c.get("total_orders", 0) > 0])
        },
        "products": {
            "total": len(products),
            "active": len([p for p in products if p.get("is_active", True)]),
            "low_stock": len([p for p in products if p.get("stock_quantity", 0) < 5])
        },
        "revenue": {
            "total": total_revenue,
            "currency": settings.DEFAULT_CURRENCY
        },
        "incentives": {
            "total_sent": len([i for i in incentives if i.get("status") == "sent"]),
            "total_airtime": total_airtime_sent
        }
    }


@app.get("/debug/data", tags=["Debug"])
async def debug_data():
    """Debug endpoint - view all data (development only)"""
    if not settings.DEBUG:
        return {"error": "Debug mode disabled"}
    
    return store.export_all()


# ==================== Webhook Simulation Endpoints ====================

@app.post("/simulate/payment", tags=["Simulation"])
async def simulate_payment(order_id: str, payment_reference: str = "SIM123456"):
    """
    Simulate payment confirmation for testing
    
    In production, this would be triggered by mobile money callback
    """
    from services.order_service import order_service
    from services.notification_service import notification_service
    from services.incentive_service import incentive_service
    from services.recommendation_service import recommendation_service
    
    # Confirm payment
    order, error = order_service.confirm_payment(
        order_id=order_id,
        payment_reference=payment_reference,
        payment_method="MPESA"
    )
    
    if error:
        return {"success": False, "error": error}
    
    # Notify customer
    notification_service.notify_payment_received(order)
    
    # Process incentives
    incentives = incentive_service.process_order_incentives(order)
    
    # Create recommendation
    recommendation = recommendation_service.create_recommendation(order)
    
    return {
        "success": True,
        "order_id": order_id,
        "status": order["status"],
        "incentives_sent": len(incentives),
        "recommendation_scheduled": recommendation is not None
    }


# ==================== Run Application ====================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
