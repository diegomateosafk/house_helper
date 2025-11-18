"""
Shopping list generation service
"""

from typing import List, Dict
from uuid import UUID
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import desc

from models import Recipe, ShoppingList, ShoppingListItem, Product
from schemas import RecipeWithServings


def generate_shopping_list(recipe_ids: List[UUID], db: Session) -> ShoppingList:
    """
    Generate a shopping list from selected recipes.
    Aggregates ingredients with the same product ID.
    """
    # Get all recipes with their ingredients
    recipes = db.query(Recipe).filter(Recipe.id.in_(recipe_ids)).all()
    
    if len(recipes) != len(recipe_ids):
        found_ids = {str(r.id) for r in recipes}
        missing_ids = [str(rid) for rid in recipe_ids if str(rid) not in found_ids]
        raise ValueError(f"Recipes not found: {', '.join(missing_ids)}")
    
    # Aggregate ingredients by product ID
    product_quantities: Dict[str, Decimal] = {}
    
    for recipe in recipes:
        for ingredient in recipe.ingredients:
            if ingredient.product_id in product_quantities:
                product_quantities[ingredient.product_id] += ingredient.quantity
            else:
                product_quantities[ingredient.product_id] = ingredient.quantity
    
    # Create new shopping list
    shopping_list = ShoppingList()
    db.add(shopping_list)
    db.flush()  # Get the ID without committing
    
    # Create shopping list items
    for product_id, quantity in product_quantities.items():
        item = ShoppingListItem(
            list_id=shopping_list.id,
            product_id=product_id,
            quantity=quantity,
            unit="g",  # Always grams for now
            checked=False,
            added_manually=False
        )
        db.add(item)
    
    db.commit()
    db.refresh(shopping_list)
    
    return shopping_list


def get_shopping_list(list_id: UUID, db: Session) -> ShoppingList:
    """
    Get a specific shopping list by ID.
    """
    shopping_list = db.query(ShoppingList).filter(ShoppingList.id == list_id).first()
    
    if not shopping_list:
        raise ValueError(f"Shopping list {list_id} not found")
    
    return shopping_list


def add_manual_item(list_id: UUID, product_id: str, quantity: Decimal, db: Session) -> ShoppingListItem:
    """
    Add a manual item to a shopping list.
    """
    # Verify the shopping list exists
    shopping_list = db.query(ShoppingList).filter(ShoppingList.id == list_id).first()
    if not shopping_list:
        raise ValueError(f"Shopping list {list_id} not found")
    
    # Verify the product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise ValueError(f"Product {product_id} not found")
    
    # Check if item already exists
    existing_item = db.query(ShoppingListItem).filter(
        ShoppingListItem.list_id == list_id,
        ShoppingListItem.product_id == product_id
    ).first()
    
    if existing_item:
        # Update quantity
        existing_item.quantity += quantity
        db.commit()
        db.refresh(existing_item)
        return existing_item
    else:
        # Create new item
        item = ShoppingListItem(
            list_id=list_id,
            product_id=product_id,
            quantity=quantity,
            unit="g",
            checked=False,
            added_manually=True
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item


def toggle_item_checked(list_id: UUID, item_id: UUID, db: Session) -> ShoppingListItem:
    """
    Toggle the checked status of a shopping list item.
    """
    item = db.query(ShoppingListItem).filter(
        ShoppingListItem.id == item_id,
        ShoppingListItem.list_id == list_id
    ).first()
    
    if not item:
        raise ValueError(f"Item {item_id} not found in list {list_id}")
    
    item.checked = not item.checked
    db.commit()
    db.refresh(item)
    
    return item


def get_recent_shopping_lists(db: Session, limit: int = 10) -> List[ShoppingList]:
    """
    Get recent shopping lists ordered by creation date.
    """
    return db.query(ShoppingList)\
        .order_by(ShoppingList.created_at.desc())\
        .limit(limit)\
        .all()


def delete_item(list_id: UUID, item_id: UUID, db: Session) -> None:
    """
    Delete an item from a shopping list.
    """
    item = db.query(ShoppingListItem).filter(
        ShoppingListItem.id == item_id,
        ShoppingListItem.list_id == list_id
    ).first()
    
    if not item:
        raise ValueError(f"Item {item_id} not found in list {list_id}")
    
    db.delete(item)
    db.commit()


def add_recipes_to_current_list(recipes_with_servings: List[RecipeWithServings], db: Session) -> ShoppingList:
    """
    Add recipes to the most recent uncompleted shopping list, or create new if none exists.
    """
    # Try to get the most recent uncompleted list
    current_list = db.query(ShoppingList)\
        .filter(ShoppingList.completed_at.is_(None))\
        .order_by(ShoppingList.created_at.desc())\
        .first()
    
    if not current_list:
        # No current list, create a new one
        return generate_shopping_list_with_servings(recipes_with_servings, db)
    
    # Get recipes
    recipe_ids = [r.recipe_id for r in recipes_with_servings]
    recipes = db.query(Recipe).filter(Recipe.id.in_(recipe_ids)).all()
    
    if len(recipes) != len(recipe_ids):
        found_ids = {str(r.id) for r in recipes}
        missing_ids = [str(rid) for rid in recipe_ids if str(rid) not in found_ids]
        raise ValueError(f"Recipes not found: {', '.join(missing_ids)}")
    
    # Create a map for serving adjustments
    servings_map = {r.recipe_id: r.servings for r in recipes_with_servings if r.servings}
    
    # Get existing items in the list
    existing_items = {item.product_id: item for item in current_list.items}
    
    # Process each recipe
    for recipe in recipes:
        # Get the serving multiplier
        target_servings = servings_map.get(recipe.id, recipe.servings)
        multiplier = Decimal(target_servings) / Decimal(recipe.servings)
        
        for ingredient in recipe.ingredients:
            adjusted_quantity = ingredient.quantity * multiplier
            
            if ingredient.product_id in existing_items:
                # Update existing item quantity
                existing_items[ingredient.product_id].quantity += adjusted_quantity
            else:
                # Add new item
                item = ShoppingListItem(
                    list_id=current_list.id,
                    product_id=ingredient.product_id,
                    quantity=adjusted_quantity,
                    unit="g",
                    checked=False,
                    added_manually=False
                )
                db.add(item)
    
    db.commit()
    db.refresh(current_list)
    
    return current_list


def generate_shopping_list_with_servings(recipes_with_servings: List[RecipeWithServings], db: Session) -> ShoppingList:
    """
    Generate a shopping list from selected recipes with serving adjustments.
    """
    # Get all recipes
    recipe_ids = [r.recipe_id for r in recipes_with_servings]
    recipes = db.query(Recipe).filter(Recipe.id.in_(recipe_ids)).all()
    
    if len(recipes) != len(recipe_ids):
        found_ids = {str(r.id) for r in recipes}
        missing_ids = [str(rid) for rid in recipe_ids if str(rid) not in found_ids]
        raise ValueError(f"Recipes not found: {', '.join(missing_ids)}")
    
    # Create a map for serving adjustments
    servings_map = {r.recipe_id: r.servings for r in recipes_with_servings if r.servings}
    
    # Aggregate ingredients by product ID with serving adjustments
    product_quantities: Dict[str, Decimal] = {}
    
    for recipe in recipes:
        # Get the serving multiplier
        target_servings = servings_map.get(recipe.id, recipe.servings)
        multiplier = Decimal(target_servings) / Decimal(recipe.servings)
        
        for ingredient in recipe.ingredients:
            adjusted_quantity = ingredient.quantity * multiplier
            if ingredient.product_id in product_quantities:
                product_quantities[ingredient.product_id] += adjusted_quantity
            else:
                product_quantities[ingredient.product_id] = adjusted_quantity
    
    # Create new shopping list
    shopping_list = ShoppingList()
    db.add(shopping_list)
    db.flush()
    
    # Create shopping list items
    for product_id, quantity in product_quantities.items():
        item = ShoppingListItem(
            list_id=shopping_list.id,
            product_id=product_id,
            quantity=quantity,
            unit="g",
            checked=False,
            added_manually=False
        )
        db.add(item)
    
    db.commit()
    db.refresh(shopping_list)
    
    return shopping_list