# Backend Development Plan

## 📋 Agreed Design Decisions

### Architecture
- **Framework**: FastAPI with sync functions (easy async migration later)
- **Database**: PostgreSQL with SQLAlchemy ORM for CRUD, raw SQL for search
- **API Versioning**: `/api/v1/` prefix from start
- **Connection Pool**: SQLAlchemy connection pool (Option A)
- **Schema Management**: Manual (no Alembic for now)

### Business Logic
- **Recipe Ingredients**: Only products from database (no custom items)
- **Validation**: Validate all product IDs exist when creating recipes
- **Units**: Use grams only (no unit conversion for now)
- **Shopping Lists**: Current list only (no history)
- **Search**: Use existing PostgreSQL function, no caching layer yet

### API Endpoints

#### Products (Read-only)
```
GET /api/v1/products/search?q=tomate&limit=20
GET /api/v1/products/{id}
```

#### Recipes (CRUD)
```
GET    /api/v1/recipes                 # List all recipes
POST   /api/v1/recipes                 # Create recipe
GET    /api/v1/recipes/{id}            # Get single recipe
PUT    /api/v1/recipes/{id}            # Update recipe
DELETE /api/v1/recipes/{id}            # Delete recipe
```

#### Shopping Lists
```
GET    /api/v1/shopping-lists/generate?recipe_ids=uuid1,uuid2  # Generate from recipes
GET    /api/v1/shopping-lists/current                          # Get current list
PUT    /api/v1/shopping-lists/{id}/items/{item_id}/check      # Check off item
POST   /api/v1/shopping-lists/items                           # Add manual item
DELETE /api/v1/shopping-lists/current                         # Clear current list
```

## 🏗️ Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration and settings
├── database.py            # Database connection and session management
├── models.py              # SQLAlchemy ORM models
├── schemas.py             # Pydantic models for request/response
├── api/
│   ├── __init__.py
│   ├── products.py        # Product search endpoints
│   ├── recipes.py         # Recipe CRUD endpoints
│   └── shopping_lists.py  # Shopping list endpoints
├── services/
│   ├── __init__.py
│   └── shopping_list.py   # Business logic for list generation
├── requirements.txt       # Python dependencies
└── DEVELOPMENT_PLAN.md    # This file
```

## 📦 Dependencies

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.10
pydantic==2.5.2
python-dotenv==1.0.0
```

## 🗄️ Database Models

### Products (Read-only from existing table)
```python
class Product:
    id: str (PK)
    name: str
    price: Decimal
    price_per_unit: Decimal
    unit: Decimal
    image_url: str
    category_name: str
```

### Recipes
```python
class Recipe:
    id: UUID (PK)
    name: str
    created_at: datetime
    last_made: datetime (nullable)
    
class RecipeIngredient:
    id: UUID (PK)
    recipe_id: UUID (FK)
    product_id: str (FK)
    quantity: Decimal
    unit: str = "g"  # Always grams for now
    notes: str (nullable)
```

### Shopping Lists
```python
class ShoppingList:
    id: UUID (PK)
    created_at: datetime
    completed_at: datetime (nullable)
    is_current: bool  # Only one can be current
    
class ShoppingListItem:
    id: UUID (PK)
    list_id: UUID (FK)
    product_id: str (FK)
    quantity: Decimal
    unit: str = "g"
    checked: bool = False
    added_manually: bool = False
```

## 📐 Pydantic Schemas

### Request Models
```python
RecipeCreateRequest:
    name: str
    ingredients: List[RecipeIngredientRequest]
    
RecipeIngredientRequest:
    product_id: str
    quantity: Decimal
    notes: Optional[str]

ShoppingListItemAddRequest:
    product_id: str
    quantity: Decimal
```

### Response Models
```python
ProductSearchResponse:
    id: str
    name: str
    price: Decimal
    image_url: str
    relevance: int

RecipeResponse:
    id: UUID
    name: str
    created_at: datetime
    ingredients: List[RecipeIngredientResponse]
    
ShoppingListResponse:
    id: UUID
    created_at: datetime
    items: List[ShoppingListItemResponse]
    total_items: int
    checked_items: int
```

## 🔄 Implementation Order

### Phase 1: Foundation (Day 1 Morning)
1. ✅ Create folder structure
2. ⏳ Set up `config.py` with database connection
3. ⏳ Create `database.py` with SQLAlchemy setup
4. ⏳ Define `models.py` with all SQLAlchemy models
5. ⏳ Create `schemas.py` with Pydantic models
6. ⏳ Set up `main.py` with basic FastAPI app

### Phase 2: Product Search (Day 1 Afternoon)
1. ⏳ Implement `GET /api/v1/products/search`
2. ⏳ Implement `GET /api/v1/products/{id}`
3. ⏳ Test with curl/Postman
4. ⏳ Add error handling

### Phase 3: Recipe CRUD (Day 2 Morning)
1. ⏳ Implement recipe creation with ingredient validation
2. ⏳ Implement recipe listing and retrieval
3. ⏳ Implement recipe update and deletion
4. ⏳ Test full CRUD flow

### Phase 4: Shopping List Generation (Day 2 Afternoon)
1. ⏳ Create shopping list generation service
2. ⏳ Implement ingredient aggregation logic
3. ⏳ Implement check-off functionality
4. ⏳ Add manual item addition
5. ⏳ Test complete shopping flow

### Phase 5: Polish & Testing (Day 3)
1. ⏳ Add comprehensive error handling
2. ⏳ Add request validation
3. ⏳ Create integration tests
4. ⏳ Add CORS configuration
5. ⏳ Create API documentation

## 🧪 Testing Strategy

### Manual Testing
```bash
# Product search
curl "http://localhost:8000/api/v1/products/search?q=tomate"

# Create recipe
curl -X POST "http://localhost:8000/api/v1/recipes" \
  -H "Content-Type: application/json" \
  -d '{"name": "Pasta Carbonara", "ingredients": [...]}'

# Generate shopping list
curl "http://localhost:8000/api/v1/shopping-lists/generate?recipe_ids=uuid1,uuid2"
```

### Automated Tests
- Unit tests for services (shopping list generation)
- Integration tests for endpoints
- Use pytest with test database

## 🚀 Running the Backend

```bash
# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn main:app --reload --port 8000

# Access API docs
http://localhost:8000/docs
```

## 🔄 Future Migration to Async

When needed, the migration path is:
1. Replace `psycopg2` with `asyncpg`
2. Update SQLAlchemy to use async session
3. Add `async/await` to all endpoint functions
4. Update service layer to be async
5. Estimated effort: 2-4 hours

## 📝 Notes

- Start with sync for simplicity
- Single user, no authentication needed for PoC
- Focus on core functionality first
- Keep business logic in services, not endpoints
- Use dependency injection for database sessions
- Return consistent response format across all endpoints