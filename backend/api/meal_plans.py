"""
Meal planning API endpoints
"""

from typing import List, Optional
from datetime import date, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas import (
    MealPlanCreate, MealPlanUpdate, MealPlanResponse, 
    MealPlanWeekResponse, MealPlanCopyRequest, SuccessResponse
)
from services import meal_plan as meal_plan_service


router = APIRouter(tags=["meal-plans"])


@router.get("/week", response_model=MealPlanWeekResponse)
def get_week_meal_plans(
    week_start: Optional[date] = Query(None, description="Start of week (Monday). Defaults to current week."),
    db: Session = Depends(get_db)
):
    """
    Get meal plans for a specific week.
    If no week_start provided, returns current week.
    """
    if not week_start:
        # Get current Monday
        today = date.today()
        days_since_monday = today.weekday()
        week_start = today - timedelta(days=days_since_monday)
    
    # Ensure week_start is a Monday
    if week_start.weekday() != 0:
        days_since_monday = week_start.weekday()
        week_start = week_start - timedelta(days=days_since_monday)
    
    week_end = week_start + timedelta(days=6)
    
    meal_plans = meal_plan_service.get_meal_plans_for_week(week_start, db)
    
    return MealPlanWeekResponse(
        week_start=week_start,
        week_end=week_end,
        meal_plans=meal_plans
    )


@router.get("/range", response_model=List[MealPlanResponse])
def get_meal_plans_by_range(
    start_date: date = Query(..., description="Start date"),
    end_date: date = Query(..., description="End date"),
    db: Session = Depends(get_db)
):
    """
    Get meal plans within a date range.
    """
    if end_date < start_date:
        raise HTTPException(status_code=400, detail="End date must be after start date")
    
    # Limit to 3 weeks max
    if (end_date - start_date).days > 21:
        raise HTTPException(status_code=400, detail="Date range cannot exceed 21 days")
    
    meal_plans = meal_plan_service.get_meal_plans_for_date_range(
        start_date, end_date, db
    )
    
    return meal_plans


@router.post("/", response_model=MealPlanResponse, status_code=201)
def create_meal_plan(
    meal_plan: MealPlanCreate,
    db: Session = Depends(get_db)
):
    """
    Add a recipe to the meal plan for a specific date.
    Maximum 3 recipes per day.
    """
    try:
        new_meal_plan = meal_plan_service.create_meal_plan(meal_plan, db)
        return new_meal_plan
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{meal_plan_id}", response_model=MealPlanResponse)
def update_meal_plan(
    meal_plan_id: UUID,
    update_data: MealPlanUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a meal plan (change date, recipe, or order).
    Used for drag & drop functionality.
    """
    try:
        updated_meal_plan = meal_plan_service.update_meal_plan(
            meal_plan_id, update_data, db
        )
        return updated_meal_plan
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{meal_plan_id}", response_model=SuccessResponse)
def delete_meal_plan(
    meal_plan_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Remove a recipe from the meal plan.
    """
    try:
        meal_plan_service.delete_meal_plan(meal_plan_id, db)
        return SuccessResponse(message="Meal plan deleted successfully")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/reorder", response_model=List[MealPlanResponse])
def reorder_day_meals(
    target_date: date = Query(..., description="Date to reorder meals for"),
    meal_orders: List[dict] = [...],  # [{"meal_plan_id": UUID, "order": int}, ...]
    db: Session = Depends(get_db)
):
    """
    Reorder meals within a specific day.
    """
    # Convert to tuples
    order_tuples = [(UUID(item["meal_plan_id"]), item["order"]) for item in meal_orders]
    
    updated_meals = meal_plan_service.reorder_meals_for_day(
        target_date, order_tuples, db
    )
    
    return updated_meals


@router.post("/copy-week", response_model=List[MealPlanResponse], status_code=201)
def copy_week_meal_plan(
    copy_request: MealPlanCopyRequest,
    db: Session = Depends(get_db)
):
    """
    Copy meal plans from one week to another.
    Useful for repeating favorite weeks.
    """
    try:
        new_meal_plans = meal_plan_service.copy_week_meal_plan(
            copy_request.source_week_start,
            copy_request.target_week_start,
            db
        )
        return new_meal_plans
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/upcoming", response_model=List[MealPlanResponse])
def get_upcoming_meal_plans(
    days: int = Query(7, ge=1, le=21, description="Number of days to look ahead"),
    db: Session = Depends(get_db)
):
    """
    Get upcoming meal plans for the next N days.
    """
    start_date = date.today()
    end_date = start_date + timedelta(days=days - 1)
    
    meal_plans = meal_plan_service.get_meal_plans_for_date_range(
        start_date, end_date, db
    )
    
    return meal_plans