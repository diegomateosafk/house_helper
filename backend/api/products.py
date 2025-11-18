"""
Product API endpoints
"""

import time
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db
from schemas import ProductResponse, ProductSearchResponse, ProductSearchResult, SearchMetadata
import config

router = APIRouter()


@router.get("/search", response_model=ProductSearchResult)
def search_products(
    q: str = Query(..., min_length=1, max_length=100, description="Search query"),
    limit: int = Query(config.DEFAULT_LIMIT, ge=1, le=config.MAX_LIMIT, description="Maximum results"),
    db: Session = Depends(get_db)
):
    """
    Search products by name.
    Uses PostgreSQL full-text search optimized for Spanish.
    """
    start_time = time.time()
    
    # Call the PostgreSQL search function
    result = db.execute(
        text("SELECT * FROM search_products(:query) LIMIT :limit"),
        {"query": q, "limit": limit}
    )
    
    products = []
    for row in result:
        products.append(ProductSearchResponse(
            id=row.id,
            name=row.name,
            price=row.price,
            image_url=row.image_url,
            relevance=row.relevance
        ))
    
    search_time_ms = (time.time() - start_time) * 1000
    
    return ProductSearchResult(
        status="success",
        data=products,
        meta=SearchMetadata(
            query=q,
            count=len(products),
            search_time_ms=round(search_time_ms, 2)
        )
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: str, db: Session = Depends(get_db)):
    """
    Get a single product by ID.
    """
    result = db.execute(
        text("""
            SELECT id, name, price, price_per_unit, unit, image_url, 
                   category_name, last_updated
            FROM products 
            WHERE id = :product_id
        """),
        {"product_id": product_id}
    )
    
    product = result.fetchone()
    
    if not product:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
    
    return ProductResponse(
        id=product.id,
        name=product.name,
        price=product.price,
        price_per_unit=product.price_per_unit,
        unit=product.unit,
        image_url=product.image_url,
        category_name=product.category_name,
        last_updated=product.last_updated
    )