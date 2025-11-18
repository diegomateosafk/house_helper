# House Helper Backend API

FastAPI backend for the House Helper meal planning and shopping list application.

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn main:app --reload --port 8000

# Access API documentation
http://localhost:8000/docs
```

## 📋 Development Plan

See [DEVELOPMENT_PLAN.md](./DEVELOPMENT_PLAN.md) for detailed implementation plan and design decisions.

## 🗄️ Database

Requires PostgreSQL running on port 5433 (via Docker):
```bash
docker start mercadona-db
```

## 📚 API Endpoints

### Products
- `GET /api/v1/products/search?q=query` - Search products
- `GET /api/v1/products/{id}` - Get product by ID

### Recipes
- `GET /api/v1/recipes` - List all recipes
- `POST /api/v1/recipes` - Create new recipe
- `GET /api/v1/recipes/{id}` - Get recipe by ID
- `PUT /api/v1/recipes/{id}` - Update recipe
- `DELETE /api/v1/recipes/{id}` - Delete recipe

### Shopping Lists
- `GET /api/v1/shopping-lists/generate?recipe_ids=id1,id2` - Generate from recipes
- `GET /api/v1/shopping-lists/current` - Get current shopping list
- `PUT /api/v1/shopping-lists/{id}/items/{item_id}/check` - Check/uncheck item
- `POST /api/v1/shopping-lists/items` - Add manual item
- `DELETE /api/v1/shopping-lists/current` - Clear current list

## 🧪 Testing

```bash
# Run tests
pytest

# Test with curl
curl "http://localhost:8000/api/v1/products/search?q=tomate"
```

## 🔧 Environment Variables

Create a `.env` file:
```env
DATABASE_URL=postgresql://admin:localdev123@localhost:5433/house_helper
```

## 📁 Structure

```
backend/
├── main.py                 # FastAPI app
├── config.py              # Configuration
├── database.py            # Database setup
├── models.py              # SQLAlchemy models
├── schemas.py             # Pydantic models
├── api/                   # API endpoints
│   ├── products.py
│   ├── recipes.py
│   └── shopping_lists.py
└── services/              # Business logic
    └── shopping_list.py
```