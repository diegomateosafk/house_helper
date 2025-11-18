"""
Household service for managing household operations
"""

import random
import string
from typing import Optional

from sqlalchemy.orm import Session
from models import Household


def generate_household_code(db: Session) -> str:
    """Generate a unique 8-character household code like K7X9-M2P4"""
    max_attempts = 10

    for _ in range(max_attempts):
        chars = string.ascii_uppercase + string.digits
        part1 = ''.join(random.choices(chars, k=4))
        part2 = ''.join(random.choices(chars, k=4))
        code = f"{part1}-{part2}"

        # Check if code already exists using ORM
        existing = db.query(Household).filter(Household.code == code).first()

        if not existing:
            return code

    raise ValueError("Could not generate unique household code")


def create_household(db: Session) -> dict:
    """Create a new household with a unique code"""
    code = generate_household_code(db)

    # Create household using ORM
    household = Household(code=code)
    db.add(household)
    db.commit()
    db.refresh(household)

    return {
        "id": str(household.id),
        "code": household.code,
        "created_at": household.created_at
    }


def get_household_by_code(code: str, db: Session) -> Optional[dict]:
    """Get household by code"""
    household = db.query(Household).filter(Household.code == code).first()

    if household:
        return {
            "id": str(household.id),
            "code": household.code,
            "created_at": household.created_at
        }
    return None


def join_household(code: str, db: Session) -> dict:
    """Join an existing household by code"""
    household = get_household_by_code(code, db)
    if not household:
        raise ValueError(f"Household with code '{code}' not found")

    return household