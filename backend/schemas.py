"""
Pydantic models for request/response validation
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ========== Product Schemas ==========

class ProductBase(BaseModel):
    """Base product model"""
    id: str
    name: str
    price: Optional[Decimal] = None
    price_per_unit: Optional[Decimal] = None
    unit: Optional[Decimal] = None
    image_url: Optional[str] = None
    category_name: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class ProductSearchResponse(ProductBase):
    """Product search result"""
    relevance: int = Field(description="Search relevance score 0-100")


class ProductResponse(ProductBase):
    """Full product response"""
    last_updated: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ========== Recipe Ingredient Schemas ==========

class RecipeIngredientBase(BaseModel):
    """Base recipe ingredient model"""
    product_id: str
    quantity: Decimal = Field(gt=0, description="Quantity in grams")
    notes: Optional[str] = None


class RecipeIngredientCreate(RecipeIngredientBase):
    """Create recipe ingredient request"""
    pass


class RecipeIngredientResponse(RecipeIngredientBase):
    """Recipe ingredient response with product details"""
    id: UUID
    product: ProductBase
    
    model_config = ConfigDict(from_attributes=True)


# ========== Recipe Schemas ==========

class RecipeBase(BaseModel):
    """Base recipe model"""
    name: str = Field(min_length=1, max_length=200)
    instructions: Optional[str] = None
    servings: Optional[int] = Field(None, ge=1, le=50)
    prep_time_minutes: Optional[int] = Field(None, ge=0, le=1440)
    cook_time_minutes: Optional[int] = Field(None, ge=0, le=1440)


class RecipeCreate(RecipeBase):
    """Create recipe request"""
    ingredients: List[RecipeIngredientCreate] = Field(min_length=1)


class RecipeUpdate(BaseModel):
    """Update recipe request"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    instructions: Optional[str] = None
    servings: Optional[int] = Field(None, ge=1, le=50)
    prep_time_minutes: Optional[int] = Field(None, ge=0, le=1440)
    cook_time_minutes: Optional[int] = Field(None, ge=0, le=1440)
    ingredients: Optional[List[RecipeIngredientCreate]] = None


class RecipeResponse(RecipeBase):
    """Recipe response"""
    id: UUID
    created_at: datetime
    last_made: Optional[datetime] = None
    ingredients: List[RecipeIngredientResponse]
    servings: int  # Always has a value (default 4)
    
    model_config = ConfigDict(from_attributes=True)


class RecipeListResponse(BaseModel):
    """Recipe list response"""
    recipes: List[RecipeResponse]
    total: int


# ========== Shopping List Item Schemas ==========

class ShoppingListItemBase(BaseModel):
    """Base shopping list item model"""
    product_id: Optional[str] = None
    quantity: Decimal = Field(gt=0)
    checked: bool = False
    added_manually: bool = False
    custom_name: Optional[str] = None


class ShoppingListItemCreate(BaseModel):
    """Add manual item to shopping list"""
    product_id: str
    quantity: Decimal = Field(gt=0, description="Quantity in grams")


class ShoppingListItemResponse(ShoppingListItemBase):
    """Shopping list item response"""
    id: UUID
    product: Optional[ProductBase] = None
    
    model_config = ConfigDict(from_attributes=True)


# ========== Shopping List Schemas ==========

class ShoppingListBase(BaseModel):
    """Base shopping list model"""
    pass


class RecipeWithServings(BaseModel):
    """Recipe with optional serving adjustment"""
    recipe_id: UUID
    servings: Optional[int] = None  # If provided, will scale ingredients
    
class ShoppingListGenerateRequest(BaseModel):
    """Generate shopping list request"""
    recipes: List[RecipeWithServings] = Field(min_length=1)
    add_to_existing: bool = False  # If true, adds to current list instead of creating new


class ShoppingListResponse(ShoppingListBase):
    """Shopping list response"""
    id: UUID
    created_at: datetime
    completed_at: Optional[datetime] = None
    items: List[ShoppingListItemResponse]
    total_items: int
    checked_items: int
    
    model_config = ConfigDict(from_attributes=True)
    
    @property
    def progress_percentage(self) -> float:
        """Calculate completion percentage"""
        if self.total_items == 0:
            return 0.0
        return (self.checked_items / self.total_items) * 100


# ========== Common Response Schemas ==========

class SuccessResponse(BaseModel):
    """Generic success response"""
    status: str = "success"
    message: str


class ErrorResponse(BaseModel):
    """Generic error response"""
    status: str = "error"
    message: str
    code: Optional[str] = None


class SearchMetadata(BaseModel):
    """Search metadata"""
    query: str
    count: int
    search_time_ms: float


class ProductSearchResult(BaseModel):
    """Product search result with metadata"""
    status: str = "success"
    data: List[ProductSearchResponse]
    meta: SearchMetadata


# ========== Meal Plan Schemas ==========

class MealPlanBase(BaseModel):
    """Base meal plan model"""
    date: date
    recipe_id: UUID
    meal_order: Optional[int] = Field(None, ge=0, le=2)


class MealPlanCreate(MealPlanBase):
    """Create meal plan request"""
    pass


class MealPlanUpdate(BaseModel):
    """Update meal plan request"""
    date: Optional[date] = None
    recipe_id: Optional[UUID] = None
    meal_order: Optional[int] = Field(None, ge=0, le=2)


class MealPlanResponse(MealPlanBase):
    """Meal plan response"""
    id: UUID
    created_at: datetime
    recipe: RecipeResponse
    
    model_config = ConfigDict(from_attributes=True)


class MealPlanWeekResponse(BaseModel):
    """Week of meal plans response"""
    week_start: date
    week_end: date
    meal_plans: List[MealPlanResponse]
    
    
class MealPlanCopyRequest(BaseModel):
    """Copy week meal plan request"""
    source_week_start: date
    target_week_start: date