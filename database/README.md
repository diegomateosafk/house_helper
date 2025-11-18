# Database Setup & Management

This folder contains all database-related files for the House Helper project, including schemas, setup scripts, and tests.

## 🐳 Quick Start

### 1. Start PostgreSQL with Docker

```bash
# Start PostgreSQL container on port 5433
docker run -d \
  --name mercadona-db \
  -e POSTGRES_DB=house_helper \
  -e POSTGRES_USER=admin \
  -e POSTGRES_PASSWORD=localdev123 \
  -p 5433:5432 \
  postgres:16
```

### 2. Setup Database & Import Products

```bash
# From project root
uv run python database/setup_database.py
```

This will:
- Create all tables
- Enable PostgreSQL extensions (UUID, trigram search)
- Import 4,448 Mercadona products
- Set up Spanish text search
- Test the search functionality

### 3. Test Search Functionality

```bash
# Run comprehensive search tests
uv run python database/test_db_search.py
```

## 📊 Database Schema

### Products Table
```sql
CREATE TABLE products (
    id TEXT PRIMARY KEY,           -- Mercadona product ID
    name TEXT NOT NULL,             -- Product display name
    name_lower TEXT NOT NULL,       -- Lowercase for search
    price DECIMAL(10,2),           -- Price in euros
    price_per_unit DECIMAL(10,3),  -- Price per kg/L
    unit DECIMAL(10,2),            -- Package size
    image_url TEXT,                -- Mercadona CDN URL
    category_name TEXT,            -- Product category
    last_updated TIMESTAMP         -- Last update time
);
```

### Recipes Table
```sql
CREATE TABLE recipes (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TIMESTAMP,
    last_made TIMESTAMP,
    local_id TEXT UNIQUE  -- For browser sync
);
```

### Recipe Ingredients Table
```sql
CREATE TABLE recipe_ingredients (
    id UUID PRIMARY KEY,
    recipe_id UUID REFERENCES recipes(id),
    product_id TEXT REFERENCES products(id),
    quantity DECIMAL(10,2),
    unit TEXT,              -- 'units', 'kg', 'g', 'L', 'ml'
    notes TEXT,             -- Optional notes
    UNIQUE(recipe_id, product_id)
);
```

### Shopping Lists Table
```sql
CREATE TABLE shopping_lists (
    id UUID PRIMARY KEY,
    created_at TIMESTAMP,
    completed_at TIMESTAMP,
    local_id TEXT UNIQUE
);
```

### Shopping List Items Table
```sql
CREATE TABLE shopping_list_items (
    id UUID PRIMARY KEY,
    list_id UUID REFERENCES shopping_lists(id),
    product_id TEXT REFERENCES products(id),
    quantity DECIMAL(10,2),
    unit TEXT,
    checked BOOLEAN DEFAULT FALSE,
    added_manually BOOLEAN DEFAULT FALSE,
    custom_name TEXT,  -- For manual items
    UNIQUE(list_id, product_id, custom_name)
);
```

## 🔍 Search Function

The database includes a Spanish-optimized search function:

```sql
SELECT * FROM search_products('tomate');
```

Returns products with relevance scoring:
- 100: Exact match
- 80: Starts with query
- 60: Contains all tokens in order
- 40: Contains query as substring
- 20: Fuzzy match

## 🛠️ Docker Management

### View Container Status
```bash
docker ps | grep mercadona-db
```

### Stop Database
```bash
docker stop mercadona-db
```

### Restart Database
```bash
docker start mercadona-db
```

### Remove Container (keeps data volume)
```bash
docker rm mercadona-db
```

### View Logs
```bash
docker logs mercadona-db
```

## 🔌 Connection Details

| Parameter | Value |
|-----------|-------|
| Host | localhost |
| Port | 5433 |
| Database | house_helper |
| Username | admin |
| Password | localdev123 |

### Python Connection Example
```python
import psycopg2

conn = psycopg2.connect(
    host='localhost',
    port=5433,
    database='house_helper',
    user='admin',
    password='localdev123'
)
```

### Connection URL
```
postgresql://admin:localdev123@localhost:5433/house_helper
```

## 📁 Files in This Directory

- `setup_database.py` - Initial database setup and product import
- `test_db_search.py` - Comprehensive search testing
- `README.md` - This documentation

## 🔄 Updating Product Data

To refresh product data from Mercadona:

1. Run the scraper to get latest products:
```bash
uv run python code/mercadona_scraper.py
```

2. Re-import to database:
```bash
uv run python database/setup_database.py
```

The import uses `ON CONFLICT DO UPDATE` so it's safe to run multiple times.

## 🧪 Testing

The `test_db_search.py` script tests:
- Spanish search queries (tomate, aceite, yogur, etc.)
- Multi-word searches (aceite oliva, yogur griego)
- Partial matches (choc → chocolate)
- Special characters (café, jamón, 0,4º)
- Performance comparisons
- Database statistics

## ⚠️ Troubleshooting

### Port Already in Use
If port 5433 is taken, use a different port:
```bash
docker run -d --name mercadona-db -p 5434:5432 ...
```
Then update the port in Python scripts.

### Connection Refused
Check if container is running:
```bash
docker ps | grep mercadona-db
```

If not, start it:
```bash
docker start mercadona-db
```

## 📊 Database Statistics

After import, you'll have:
- **4,448** products
- **26** categories
- **Spanish text search** with trigram indexes
- Average query time: **< 10ms**

## 🚀 Next Steps

With the database ready, you can:
1. Build the FastAPI backend (`/api` endpoints)
2. Create recipe management features
3. Implement shopping list generation
4. Build the frontend interface