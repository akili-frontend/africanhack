"""
API Routers for Africa Commerce Platform
"""
from .products import router as products_router
from .orders import router as orders_router
from .customers import router as customers_router
from .merchants import router as merchants_router
from .categories import router as categories_router

__all__ = [
    "products_router",
    "orders_router",
    "customers_router",
    "merchants_router",
    "categories_router",
]
