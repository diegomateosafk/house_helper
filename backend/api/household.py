"""
Household API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from services import household as household_service

router = APIRouter(tags=["household"])

@router.post("/create")
def create_household(db: Session = Depends(get_db)):
    """
    Create a new household and return its code.
    Use this when setting up a new household.
    """
    try:
        household = household_service.create_household(db)
        return {
            "household_id": household["id"],
            "code": household["code"],
            "message": "Household created successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/join")
def join_household(code: str, db: Session = Depends(get_db)):
    """
    Join an existing household using its code.
    Use this when joining a household created by someone else.
    """
    try:
        household = household_service.join_household(code.upper(), db)
        return {
            "household_id": household["id"],
            "code": household["code"],
            "message": "Successfully joined household"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/current")
def get_current_household(
    household_code: Optional[str] = Header(None, alias="X-Household-Code"),
    db: Session = Depends(get_db)
):
    """
    Get information about the current household.
    Requires the household code in the X-Household-Code header.
    """
    if not household_code:
        raise HTTPException(
            status_code=400, 
            detail="Household code required in X-Household-Code header"
        )
    
    household = household_service.get_household_by_code(household_code.upper(), db)
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")
    
    return household