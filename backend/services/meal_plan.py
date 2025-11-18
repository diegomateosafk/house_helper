"""
Meal planning service
"""

from typing import List, Optional
from datetime import date, timedelta
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_

from models import MealPlan, Recipe, RecipeIngredient
from schemas import MealPlanCreate, MealPlanUpdate


def get_meal_plans_for_date_range(
    start_date: date, 
    end_date: date, 
    db: Session
) -> List[MealPlan]:
    """
    Get all meal plans within a date range.
    """
    from sqlalchemy.orm import joinedload
    
    return db.query(MealPlan)\
        .options(
            joinedload(MealPlan.recipe)
            .joinedload(Recipe.ingredients)
            .joinedload(RecipeIngredient.product)
        )\
        .filter(and_(
            MealPlan.date >= start_date,
            MealPlan.date <= end_date
        ))\
        .order_by(MealPlan.date, MealPlan.meal_order)\
        .all()


def get_meal_plans_for_week(
    week_start: date,
    db: Session
) -> List[MealPlan]:
    """
    Get meal plans for a specific week (Monday to Sunday).
    """
    # Ensure week_start is a Monday
    days_since_monday = week_start.weekday()
    if days_since_monday != 0:
        week_start = week_start - timedelta(days=days_since_monday)
    
    week_end = week_start + timedelta(days=6)
    return get_meal_plans_for_date_range(week_start, week_end, db)


def create_meal_plan(
    meal_plan_data: MealPlanCreate,
    db: Session
) -> MealPlan:
    """
    Create a new meal plan entry.
    """
    # Verify recipe exists
    recipe = db.query(Recipe).filter(Recipe.id == meal_plan_data.recipe_id).first()
    if not recipe:
        raise ValueError(f"Recipe {meal_plan_data.recipe_id} not found")
    
    # Check if we already have 3 meals for this day
    existing_count = db.query(MealPlan)\
        .filter(MealPlan.date == meal_plan_data.date)\
        .count()
    
    if existing_count >= 3:
        raise ValueError(f"Cannot add more than 3 recipes per day")
    
    # Check for duplicate recipe on same day
    duplicate = db.query(MealPlan)\
        .filter(and_(
            MealPlan.date == meal_plan_data.date,
            MealPlan.recipe_id == meal_plan_data.recipe_id
        ))\
        .first()
    
    if duplicate:
        raise ValueError(f"Recipe already planned for {meal_plan_data.date}")
    
    # Create meal plan
    meal_plan = MealPlan(
        date=meal_plan_data.date,
        recipe_id=meal_plan_data.recipe_id,
        meal_order=meal_plan_data.meal_order or existing_count
    )
    
    db.add(meal_plan)
    db.commit()
    db.refresh(meal_plan)
    
    return meal_plan


def update_meal_plan(
    meal_plan_id: UUID,
    update_data: MealPlanUpdate,
    db: Session
) -> MealPlan:
    """
    Update a meal plan (mainly for changing date or order).
    """
    meal_plan = db.query(MealPlan).filter(MealPlan.id == meal_plan_id).first()
    if not meal_plan:
        raise ValueError(f"Meal plan {meal_plan_id} not found")
    
    # If changing date, check for conflicts
    if update_data.date and update_data.date != meal_plan.date:
        # Check if we already have 3 meals for the new date
        existing_count = db.query(MealPlan)\
            .filter(MealPlan.date == update_data.date)\
            .count()
        
        if existing_count >= 3:
            raise ValueError(f"Cannot add more than 3 recipes per day")
        
        # Check for duplicate recipe on new date
        duplicate = db.query(MealPlan)\
            .filter(and_(
                MealPlan.date == update_data.date,
                MealPlan.recipe_id == meal_plan.recipe_id
            ))\
            .first()
        
        if duplicate:
            raise ValueError(f"Recipe already planned for {update_data.date}")
        
        meal_plan.date = update_data.date
    
    if update_data.meal_order is not None:
        meal_plan.meal_order = update_data.meal_order
    
    if update_data.recipe_id:
        # Verify recipe exists
        recipe = db.query(Recipe).filter(Recipe.id == update_data.recipe_id).first()
        if not recipe:
            raise ValueError(f"Recipe {update_data.recipe_id} not found")
        
        # Check for duplicate on same date
        duplicate = db.query(MealPlan)\
            .filter(and_(
                MealPlan.date == meal_plan.date,
                MealPlan.recipe_id == update_data.recipe_id,
                MealPlan.id != meal_plan_id
            ))\
            .first()
        
        if duplicate:
            raise ValueError(f"Recipe already planned for {meal_plan.date}")
        
        meal_plan.recipe_id = update_data.recipe_id
    
    db.commit()
    db.refresh(meal_plan)
    
    return meal_plan


def delete_meal_plan(
    meal_plan_id: UUID,
    db: Session
) -> None:
    """
    Delete a meal plan.
    """
    meal_plan = db.query(MealPlan).filter(MealPlan.id == meal_plan_id).first()
    if not meal_plan:
        raise ValueError(f"Meal plan {meal_plan_id} not found")
    
    db.delete(meal_plan)
    db.commit()


def reorder_meals_for_day(
    target_date: date,
    meal_orders: List[tuple[UUID, int]],  # List of (meal_plan_id, new_order)
    db: Session
) -> List[MealPlan]:
    """
    Reorder meals within a specific day.
    """
    # Get all meals for the day
    meals = db.query(MealPlan)\
        .filter(MealPlan.date == target_date)\
        .all()
    
    # Create a map of meal_id to meal
    meal_map = {meal.id: meal for meal in meals}
    
    # Update orders
    for meal_id, new_order in meal_orders:
        if meal_id in meal_map:
            meal_map[meal_id].meal_order = new_order
    
    db.commit()
    
    # Return updated meals
    return db.query(MealPlan)\
        .filter(MealPlan.date == target_date)\
        .order_by(MealPlan.meal_order)\
        .all()


def copy_week_meal_plan(
    source_week_start: date,
    target_week_start: date,
    db: Session
) -> List[MealPlan]:
    """
    Copy meal plans from one week to another.
    """
    # Get source week meals
    source_meals = get_meal_plans_for_week(source_week_start, db)
    
    if not source_meals:
        raise ValueError(f"No meal plans found for week starting {source_week_start}")
    
    # Calculate day offset
    day_offset = (target_week_start - source_week_start).days
    
    # Create new meal plans
    new_meals = []
    for meal in source_meals:
        new_date = meal.date + timedelta(days=day_offset)
        
        # Check if recipe already exists on new date
        duplicate = db.query(MealPlan)\
            .filter(and_(
                MealPlan.date == new_date,
                MealPlan.recipe_id == meal.recipe_id
            ))\
            .first()
        
        if not duplicate:
            new_meal = MealPlan(
                date=new_date,
                recipe_id=meal.recipe_id,
                meal_order=meal.meal_order
            )
            db.add(new_meal)
            new_meals.append(new_meal)
    
    db.commit()
    
    # Refresh and return all new meals
    for meal in new_meals:
        db.refresh(meal)
    
    return new_meals