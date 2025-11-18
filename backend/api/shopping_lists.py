"""
Shopping list API endpoints
"""

from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_household_id
from models import ShoppingList, ShoppingListItem
from schemas import (
    ShoppingListResponse, ShoppingListItemResponse, 
    ShoppingListItemCreate, ProductBase, ShoppingListGenerateRequest
)
from services import shopping_list as shopping_list_service

router = APIRouter()


@router.post("/generate", response_model=ShoppingListResponse)
def generate_shopping_list(
    request: ShoppingListGenerateRequest,
    db: Session = Depends(get_db),
    household_id: str = Depends(get_household_id)
):
    """
    Generate or update shopping list from selected recipes with optional serving adjustments.
    If addToExisting is true and a current list exists, adds to it instead of creating new.
    """
    if not request.recipes:
        raise HTTPException(status_code=400, detail="At least one recipe required")
    
    try:
        if request.add_to_existing:
            # Try to get the most recent uncompleted list
            shopping_list = shopping_list_service.add_recipes_to_current_list(
                request.recipes,
                db
            )
        else:
            shopping_list = shopping_list_service.generate_shopping_list_with_servings(
                request.recipes, 
                db
            )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    return _convert_shopping_list_to_response(shopping_list)


@router.get("/", response_model=List[ShoppingListResponse])
def list_shopping_lists(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get recent shopping lists ordered by creation date.
    """
    lists = shopping_list_service.get_recent_shopping_lists(db, limit)
    return [_convert_shopping_list_to_response(lst) for lst in lists]


@router.get("/{list_id}", response_model=ShoppingListResponse)
def get_shopping_list(list_id: UUID, db: Session = Depends(get_db)):
    """
    Get a specific shopping list by ID.
    """
    try:
        shopping_list = shopping_list_service.get_shopping_list(list_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    return _convert_shopping_list_to_response(shopping_list)


@router.post("/{list_id}/items", response_model=ShoppingListItemResponse)
def add_item_to_list(
    list_id: UUID,
    item: ShoppingListItemCreate,
    db: Session = Depends(get_db)
):
    """
    Add a manual item to a specific shopping list.
    If the product already exists, increases quantity.
    """
    try:
        new_item = shopping_list_service.add_manual_item(
            list_id, 
            item.product_id, 
            item.quantity, 
            db
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    return _convert_item_to_response(new_item)


@router.put("/{list_id}/items/{item_id}/check")
def toggle_item_check(
    list_id: UUID,
    item_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Toggle the checked status of an item in a shopping list.
    """
    try:
        item = shopping_list_service.toggle_item_checked(list_id, item_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    return {
        "status": "success",
        "checked": item.checked,
        "item_id": str(item.id)
    }


@router.delete("/{list_id}/items/{item_id}")
def delete_item_from_list(
    list_id: UUID,
    item_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Delete an item from a shopping list.
    """
    try:
        shopping_list_service.delete_item(list_id, item_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    return {
        "status": "success",
        "message": f"Item {item_id} deleted from list"
    }




def _convert_shopping_list_to_response(shopping_list: ShoppingList) -> ShoppingListResponse:
    """
    Convert SQLAlchemy ShoppingList to Pydantic response.
    """
    items = []
    total_items = 0
    checked_items = 0
    
    for item in shopping_list.items:
        items.append(_convert_item_to_response(item))
        total_items += 1
        if item.checked:
            checked_items += 1
    
    return ShoppingListResponse(
        id=shopping_list.id,
        created_at=shopping_list.created_at,
        completed_at=shopping_list.completed_at,
        items=items,
        total_items=total_items,
        checked_items=checked_items
    )


def _convert_item_to_response(item: ShoppingListItem) -> ShoppingListItemResponse:
    """
    Convert SQLAlchemy ShoppingListItem to Pydantic response.
    """
    product = None
    if item.product:
        product = ProductBase(
            id=item.product.id,
            name=item.product.name,
            price=item.product.price,
            price_per_unit=item.product.price_per_unit,
            unit=item.product.unit,
            image_url=item.product.image_url,
            category_name=item.product.category_name
        )
    
    return ShoppingListItemResponse(
        id=item.id,
        product_id=item.product_id,
        quantity=item.quantity,
        checked=item.checked,
        added_manually=item.added_manually,
        custom_name=item.custom_name,
        product=product
    )