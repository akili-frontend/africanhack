"""
Product management endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime

from data.store import store
from models.product import Product, ProductCreate, ProductUpdate
from utils.id_generator import generate_product_id

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get("/", response_model=List[dict])
async def list_products(
    category_id: Optional[str] = Query(None, description="Filter by category"),
    merchant_id: Optional[str] = Query(None, description="Filter by merchant"),
    active_only: bool = Query(True, description="Only return active products")
):
    """
    List all products with optional filters
    """
    products = store.get_all("products")
    
    if category_id:
        products = [p for p in products if p.get("category_id") == category_id]
    
    if merchant_id:
        products = [p for p in products if p.get("merchant_id") == merchant_id]
    
    if active_only:
        products = [p for p in products if p.get("is_active", True)]
    
    return products


@router.get("/{product_id}")
async def get_product(product_id: str):
    """
    Get a single product by ID
    """
    product = store.get("products", product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/code/{short_code}")
async def get_product_by_code(short_code: str):
    """
    Get product by USSD short code
    """
    product = store.get_product_by_shortcode(short_code)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/", status_code=201)
async def create_product(product: ProductCreate):
    """
    Create a new product
    """
    # Check if short code is unique
    existing = store.get_product_by_shortcode(product.short_code)
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Short code '{product.short_code}' already in use"
        )
    
    # Verify category exists
    category = store.get("categories", product.category_id)
    if not category:
        raise HTTPException(status_code=400, detail="Category not found")
    
    # Verify merchant exists
    merchant = store.get("merchants", product.merchant_id)
    if not merchant:
        raise HTTPException(status_code=400, detail="Merchant not found")
    
    product_id = generate_product_id()
    product_data = {
        "id": product_id,
        **product.model_dump(),
        "created_at": datetime.now().isoformat()
    }
    
    created = store.create("products", product_id, product_data)
    return created


@router.put("/{product_id}")
async def update_product(product_id: str, product: ProductUpdate):
    """
    Update an existing product
    """
    existing = store.get("products", product_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now().isoformat()
    
    updated = store.update("products", product_id, update_data)
    return updated


@router.delete("/{product_id}")
async def delete_product(product_id: str):
    """
    Delete a product (soft delete by setting inactive)
    """
    existing = store.get("products", product_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    
    store.update("products", product_id, {"is_active": False})
    return {"message": "Product deleted successfully"}


@router.patch("/{product_id}/stock")
async def update_stock(product_id: str, quantity: int):
    """
    Update product stock quantity
    """
    existing = store.get("products", product_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if quantity < 0:
        raise HTTPException(status_code=400, detail="Stock cannot be negative")
    
    updated = store.update("products", product_id, {
        "stock_quantity": quantity,
        "updated_at": datetime.now().isoformat()
    })
    return updated


@router.get("/category/{category_id}/sms-list")
async def get_products_sms_format(category_id: str):
    """
    Get products in SMS-friendly format for a category
    """
    products = store.get_products_by_category(category_id)
    if not products:
        return {"message": "No products in this category", "sms_text": ""}
    
    category = store.get("categories", category_id)
    category_name = category.get("name", "Products") if category else "Products"
    
    lines = [f"{category_name}:"]
    for p in products[:10]:  # Limit to 10 products for SMS
        lines.append(f"{p['short_code']}. {p['name']} - TSh{p['price']:,}")
    
    lines.append("\nReply with code to order")
    
    return {
        "category": category_name,
        "products": products,
        "sms_text": "\n".join(lines)
    }
