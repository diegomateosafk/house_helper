"""
Recipe API endpoints
"""

from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_household_id
from models import Recipe, RecipeIngredient, Product
from schemas import (
    RecipeCreate, RecipeUpdate, RecipeResponse, RecipeListResponse,
    RecipeIngredientResponse, ProductBase
)

router = APIRouter()


@router.post("/", response_model=RecipeResponse)
def create_recipe(
    recipe: RecipeCreate, 
    db: Session = Depends(get_db),
    household_id: str = Depends(get_household_id)
):
    """
    Create a new recipe with ingredients.
    Validates that all product IDs exist.
    """
    # Validate all product IDs exist
    product_ids = [ing.product_id for ing in recipe.ingredients]
    existing_products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    existing_ids = {p.id for p in existing_products}
    
    invalid_ids = set(product_ids) - existing_ids
    if invalid_ids:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid product IDs: {', '.join(invalid_ids)}"
        )
    
    # Create recipe
    db_recipe = Recipe(
        name=recipe.name,
        instructions=recipe.instructions,
        servings=recipe.servings if recipe.servings else 4,
        prep_time_minutes=recipe.prep_time_minutes,
        cook_time_minutes=recipe.cook_time_minutes,
        household_id=household_id
    )
    db.add(db_recipe)
    db.flush()  # Get the recipe ID without committing
    
    # Create ingredients
    for ing in recipe.ingredients:
        db_ingredient = RecipeIngredient(
            recipe_id=db_recipe.id,
            product_id=ing.product_id,
            quantity=ing.quantity,
            unit="g",  # Always grams for now
            notes=ing.notes
        )
        db.add(db_ingredient)
    
    db.commit()
    db.refresh(db_recipe)
    
    # Load with relationships for response
    recipe_with_ingredients = db.query(Recipe).filter(Recipe.id == db_recipe.id).first()
    
    return _convert_recipe_to_response(recipe_with_ingredients)


@router.get("/", response_model=RecipeListResponse)
def list_recipes(
    db: Session = Depends(get_db),
    household_id: str = Depends(get_household_id)
):
    """
    List all recipes with their ingredients.
    """
    recipes = db.query(Recipe).filter(Recipe.household_id == household_id).all()
    
    return RecipeListResponse(
        recipes=[_convert_recipe_to_response(r) for r in recipes],
        total=len(recipes)
    )


@router.get("/{recipe_id}", response_model=RecipeResponse)
def get_recipe(
    recipe_id: UUID,
    db: Session = Depends(get_db),
    household_id: str = Depends(get_household_id)
):
    """
    Get a single recipe by ID with all ingredients.
    """
    recipe = db.query(Recipe).filter(
        Recipe.id == recipe_id,
        Recipe.household_id == household_id
    ).first()
    
    if not recipe:
        raise HTTPException(status_code=404, detail=f"Recipe {recipe_id} not found")
    
    return _convert_recipe_to_response(recipe)


@router.put("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
    recipe_id: UUID,
    recipe_update: RecipeUpdate,
    db: Session = Depends(get_db),
    household_id: str = Depends(get_household_id)
):
    """
    Update a recipe. Can update name and/or replace all ingredients.
    """
    recipe = db.query(Recipe).filter(
        Recipe.id == recipe_id,
        Recipe.household_id == household_id
    ).first()
    
    if not recipe:
        raise HTTPException(status_code=404, detail=f"Recipe {recipe_id} not found")
    
    # Update fields if provided
    if recipe_update.name is not None:
        recipe.name = recipe_update.name
    if recipe_update.instructions is not None:
        recipe.instructions = recipe_update.instructions
    if recipe_update.servings is not None:
        recipe.servings = recipe_update.servings
    if recipe_update.prep_time_minutes is not None:
        recipe.prep_time_minutes = recipe_update.prep_time_minutes
    if recipe_update.cook_time_minutes is not None:
        recipe.cook_time_minutes = recipe_update.cook_time_minutes
    
    # Replace ingredients if provided
    if recipe_update.ingredients is not None:
        # Validate product IDs
        product_ids = [ing.product_id for ing in recipe_update.ingredients]
        existing_products = db.query(Product).filter(Product.id.in_(product_ids)).all()
        existing_ids = {p.id for p in existing_products}
        
        invalid_ids = set(product_ids) - existing_ids
        if invalid_ids:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid product IDs: {', '.join(invalid_ids)}"
            )
        
        # Delete existing ingredients
        db.query(RecipeIngredient).filter(
            RecipeIngredient.recipe_id == recipe_id
        ).delete()
        
        # Add new ingredients
        for ing in recipe_update.ingredients:
            db_ingredient = RecipeIngredient(
                recipe_id=recipe_id,
                product_id=ing.product_id,
                quantity=ing.quantity,
                unit="g",
                notes=ing.notes
            )
            db.add(db_ingredient)
    
    db.commit()
    db.refresh(recipe)
    
    return _convert_recipe_to_response(recipe)


@router.delete("/{recipe_id}")
def delete_recipe(
    recipe_id: UUID,
    db: Session = Depends(get_db),
    household_id: str = Depends(get_household_id)
):
    """
    Delete a recipe and all its ingredients.
    """
    recipe = db.query(Recipe).filter(
        Recipe.id == recipe_id,
        Recipe.household_id == household_id
    ).first()
    
    if not recipe:
        raise HTTPException(status_code=404, detail=f"Recipe {recipe_id} not found")
    
    db.delete(recipe)
    db.commit()
    
    return {"status": "success", "message": f"Recipe {recipe_id} deleted"}


def _convert_recipe_to_response(recipe: Recipe) -> RecipeResponse:
    """
    Convert SQLAlchemy Recipe model to Pydantic RecipeResponse.
    """
    ingredients = []
    for ing in recipe.ingredients:
        product = ProductBase(
            id=ing.product.id,
            name=ing.product.name,
            price=ing.product.price,
            price_per_unit=ing.product.price_per_unit,
            unit=ing.product.unit,
            image_url=ing.product.image_url,
            category_name=ing.product.category_name
        )
        
        ingredients.append(RecipeIngredientResponse(
            id=ing.id,
            product_id=ing.product_id,
            quantity=ing.quantity,
            notes=ing.notes,
            product=product
        ))
    
    return RecipeResponse(
        id=recipe.id,
        name=recipe.name,
        instructions=recipe.instructions,
        servings=recipe.servings,
        prep_time_minutes=recipe.prep_time_minutes,
        cook_time_minutes=recipe.cook_time_minutes,
        created_at=recipe.created_at,
        last_made=recipe.last_made,
        ingredients=ingredients
    )