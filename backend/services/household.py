"""
Household service for managing household operations
"""

import random
import string
from uuid import uuid4
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import text

def generate_household_code(db: Session) -> str:
    """Generate a unique 8-character household code like K7X9-M2P4"""
    max_attempts = 10
    
    for _ in range(max_attempts):
        chars = string.ascii_uppercase + string.digits
        part1 = ''.join(random.choices(chars, k=4))
        part2 = ''.join(random.choices(chars, k=4))
        code = f"{part1}-{part2}"
        
        # Check if code already exists
        result = db.execute(
            text("SELECT id FROM households WHERE code = :code"),
            {"code": code}
        ).first()
        
        if not result:
            return code
    
    raise ValueError("Could not generate unique household code")

def create_household(db: Session) -> dict:
    """Create a new household with a unique code"""
    household_id = str(uuid4())
    code = generate_household_code(db)
    
    db.execute(
        text("INSERT INTO households (id, code) VALUES (:id, :code)"),
        {"id": household_id, "code": code}
    )
    db.commit()
    
    return {
        "id": household_id,
        "code": code
    }

def get_household_by_code(code: str, db: Session) -> Optional[dict]:
    """Get household by code"""
    result = db.execute(
        text("SELECT id, code, created_at FROM households WHERE code = :code"),
        {"code": code}
    ).first()
    
    if result:
        return {
            "id": str(result.id),
            "code": result.code,
            "created_at": result.created_at
        }
    return None

def join_household(code: str, db: Session) -> dict:
    """Join an existing household by code"""
    household = get_household_by_code(code, db)
    if not household:
        raise ValueError(f"Household with code '{code}' not found")
    
    return household