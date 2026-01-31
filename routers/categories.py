"""
Category management endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime

from data.store import store
from utils.id_generator import generate_id

router = APIRouter(prefix="/api/categories", tags=["Categories"])


@router.get("/", response_model=List[dict])
async def list_categories(active_only: bool = True):
    """
    List all product categories
    """
    categories = store.get_all("categories")
    if active_only:
        categories = [c for c in categories if c.get("is_active", True)]
    return categories


@router.get("/{category_id}")
async def get_category(category_id: str):
    """
    Get a single category by ID
    """
    category = store.get("categories", category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.get("/code/{short_code}")
async def get_category_by_code(short_code: str):
    """
    Get category by USSD short code
    """
    category = store.get_category_by_shortcode(short_code)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.post("/", status_code=201)
async def create_category(
    name: str,
    short_code: str,
    description: str = None
):
    """
    Create a new category
    """
    # Check if short code is unique
    existing = store.get_category_by_shortcode(short_code)
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Short code '{short_code}' already in use"
        )
    
    category_id = generate_id("CAT")
    category_data = {
        "id": category_id,
        "name": name,
        "short_code": short_code,
        "description": description,
        "is_active": True,
        "created_at": datetime.now().isoformat()
    }
    
    created = store.create("categories", category_id, category_data)
    return created


@router.put("/{category_id}")
async def update_category(
    category_id: str,
    name: str = None,
    description: str = None,
    is_active: bool = None
):
    """
    Update an existing category
    """
    existing = store.get("categories", category_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Category not found")
    
    update_data = {}
    if name is not None:
        update_data["name"] = name
    if description is not None:
        update_data["description"] = description
    if is_active is not None:
        update_data["is_active"] = is_active
    
    if update_data:
        update_data["updated_at"] = datetime.now().isoformat()
        updated = store.update("categories", category_id, update_data)
        return updated
    
    return existing


@router.delete("/{category_id}")
async def delete_category(category_id: str):
    """
    Delete a category (soft delete)
    """
    existing = store.get("categories", category_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Check if category has products
    products = store.get_products_by_category(category_id)
    if products:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete category with {len(products)} active products"
        )
    
    store.update("categories", category_id, {"is_active": False})
    return {"message": "Category deleted successfully"}


@router.get("/{category_id}/products")
async def get_category_products(category_id: str):
    """
    Get all products in a category
    """
    category = store.get("categories", category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    products = store.get_products_by_category(category_id)
    return {
        "category": category,
        "products": products,
        "count": len(products)
    }
