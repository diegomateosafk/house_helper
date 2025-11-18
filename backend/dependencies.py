"""
Common dependencies for API endpoints
"""

from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from services.household import get_household_by_code

def get_household_id(
    household_code: Optional[str] = Header(None, alias="X-Household-Code"),
    db: Session = Depends(get_db)
) -> str:
    """
    Extract and validate household ID from request headers.
    Returns the household UUID for use in queries.
    """
    if not household_code:
        raise HTTPException(
            status_code=400,
            detail="Household code required. Please set up or join a household first."
        )
    
    household = get_household_by_code(household_code.upper(), db)
    if not household:
        raise HTTPException(
            status_code=404,
            detail=f"Household with code '{household_code}' not found"
        )
    
    return household["id"]