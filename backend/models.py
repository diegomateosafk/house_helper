"""
SQLAlchemy ORM models
"""

from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import (
    Column, String, Text, Integer, Numeric, Boolean, DateTime, Date,
    ForeignKey, UniqueConstraint, text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from database import Base


class Household(Base):
    """Household model for multi-user support"""
    __tablename__ = "households"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    code = Column(String(20), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    recipes = relationship("Recipe", back_populates="household")
    shopping_lists = relationship("ShoppingList", back_populates="household")
    meal_plans = relationship("MealPlan", back_populates="household")


class Product(Base):
    """Product model (read-only, already exists in DB)"""
    __tablename__ = "products"
    
    id = Column(String, primary_key=True)
    name = Column(Text, nullable=False)
    name_lower = Column(Text, nullable=False)
    price = Column(Numeric(10, 2))
    price_per_unit = Column(Numeric(10, 3))
    unit = Column(Numeric(10, 2))
    image_url = Column(Text)
    category_name = Column(Text)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    recipe_ingredients = relationship("RecipeIngredient", back_populates="product")
    shopping_list_items = relationship("ShoppingListItem", back_populates="product")


class Recipe(Base):
    """Recipe model"""
    __tablename__ = "recipes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(Text, nullable=False)
    instructions = Column(Text)  # Step-by-step cooking instructions
    servings = Column(Integer, default=4)  # Number of servings this recipe makes
    prep_time_minutes = Column(Integer)  # Preparation time in minutes
    cook_time_minutes = Column(Integer)  # Cooking time in minutes
    created_at = Column(DateTime, default=datetime.utcnow)
    last_made = Column(DateTime)
    local_id = Column(Text, unique=True)
    household_id = Column(UUID(as_uuid=True), ForeignKey("households.id"), nullable=False)

    # Relationships
    household = relationship("Household", back_populates="recipes")
    ingredients = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan"
    )


class RecipeIngredient(Base):
    """Recipe ingredient model"""
    __tablename__ = "recipe_ingredients"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    recipe_id = Column(UUID(as_uuid=True), ForeignKey("recipes.id"), nullable=False)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False)
    unit = Column(String, default="g")  # Always grams for now
    notes = Column(Text)
    
    # Unique constraint to prevent duplicate products in same recipe
    __table_args__ = (
        UniqueConstraint('recipe_id', 'product_id'),
    )
    
    # Relationships
    recipe = relationship("Recipe", back_populates="ingredients")
    product = relationship("Product", back_populates="recipe_ingredients")


class ShoppingList(Base):
    """Shopping list model"""
    __tablename__ = "shopping_lists"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    local_id = Column(Text, unique=True)
    household_id = Column(UUID(as_uuid=True), ForeignKey("households.id"), nullable=False)

    # Relationships
    household = relationship("Household", back_populates="shopping_lists")
    items = relationship(
        "ShoppingListItem",
        back_populates="shopping_list",
        cascade="all, delete-orphan"
    )


class ShoppingListItem(Base):
    """Shopping list item model"""
    __tablename__ = "shopping_list_items"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    list_id = Column(UUID(as_uuid=True), ForeignKey("shopping_lists.id"), nullable=False)
    product_id = Column(String, ForeignKey("products.id"))
    quantity = Column(Numeric(10, 2), nullable=False)
    unit = Column(String, default="g")
    checked = Column(Boolean, default=False)
    added_manually = Column(Boolean, default=False)
    custom_name = Column(Text)  # For manual items without product match
    
    # Unique constraint
    __table_args__ = (
        UniqueConstraint('list_id', 'product_id', 'custom_name'),
    )
    
    # Relationships
    shopping_list = relationship("ShoppingList", back_populates="items")
    product = relationship("Product", back_populates="shopping_list_items")


class MealPlan(Base):
    """Meal plan model"""
    __tablename__ = "meal_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    date = Column(Date, nullable=False)
    recipe_id = Column(UUID(as_uuid=True), ForeignKey("recipes.id"), nullable=False)
    meal_order = Column(Integer, default=0)  # For ordering meals within a day
    created_at = Column(DateTime, default=datetime.utcnow)
    household_id = Column(UUID(as_uuid=True), ForeignKey("households.id"), nullable=False)

    # Unique constraint to prevent duplicate recipe on same day
    __table_args__ = (
        UniqueConstraint('date', 'recipe_id'),
    )

    # Relationships
    household = relationship("Household", back_populates="meal_plans")
    recipe = relationship("Recipe", backref="meal_plans")