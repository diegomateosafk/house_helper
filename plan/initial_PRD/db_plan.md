# Database Plan

## Overview
PostgreSQL database with Spanish-optimized search for Mercadona products and user recipes.

## Core Tables

### 1. Products Table
Stores Mercadona product catalog (scraped data).

```sql
CREATE TABLE products (
  id TEXT PRIMARY KEY,              -- Mercadona product ID from API
  name TEXT NOT NULL,                -- Full product name as displayed
  name_lower TEXT NOT NULL,          -- Pre-computed lowercase for search
  price DECIMAL(10,2),               -- Current price in euros
  image_url TEXT,                    -- Product image from Mercadona
  
  -- Fields pending confirmation from scraper:
  -- brand TEXT,                    -- If easily extractable
  -- category TEXT,                 -- If provided by API
  -- unit_price TEXT,               -- e.g., "3.06 €/kg"
  -- unit_size TEXT,                -- e.g., "1kg", "6 units"
  
  last_updated TIMESTAMP DEFAULT NOW()
);

-- Indexes for search
CREATE INDEX idx_name_lower ON products(name_lower);
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_name_trgm ON products USING gin(name_lower gin_trgm_ops);
```

**Available from Mercadona API (confirmed):**
- `id` - Product ID
- `display_name` - Product name
- `price_instructions.unit_price` - Price
- `thumbnail` - Image URL
- `price_instructions.reference_price` - Price per unit (€/kg, €/L)
- `price_instructions.unit_size` - Package size

### 2. Recipes Table
User's personal recipes.

```sql
CREATE TABLE recipes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  last_made TIMESTAMP,
  
  -- Local storage sync
  local_id TEXT UNIQUE  -- For syncing with browser localStorage
);
```

### 3. Recipe Ingredients Table
Links recipes to Mercadona products with quantities.

```sql
CREATE TABLE recipe_ingredients (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
  product_id TEXT REFERENCES products(id),
  quantity DECIMAL(10,2),
  unit TEXT,  -- 'units', 'kg', 'g', 'L', 'ml'
  notes TEXT, -- Optional: "diced", "optional", etc.
  
  UNIQUE(recipe_id, product_id)
);
```

### 4. Shopping Lists Table
Generated shopping lists from selected recipes.

```sql
CREATE TABLE shopping_lists (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP,
  
  -- Local storage sync
  local_id TEXT UNIQUE
);
```

### 5. Shopping List Items Table
Items in each shopping list (combined from recipes + manual additions).

```sql
CREATE TABLE shopping_list_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  list_id UUID REFERENCES shopping_lists(id) ON DELETE CASCADE,
  product_id TEXT REFERENCES products(id),
  quantity DECIMAL(10,2),
  unit TEXT,
  checked BOOLEAN DEFAULT FALSE,
  added_manually BOOLEAN DEFAULT FALSE,
  
  -- For manual items without product match
  custom_name TEXT,
  
  UNIQUE(list_id, product_id, custom_name)
);
```

## Search Implementation

### Spanish Search Strategy

```sql
-- Search function for products
CREATE OR REPLACE FUNCTION search_products(search_query TEXT)
RETURNS TABLE (
  id TEXT,
  name TEXT,
  price DECIMAL,
  image_url TEXT,
  relevance INTEGER
) AS $$
BEGIN
  RETURN QUERY
  WITH search_tokens AS (
    SELECT LOWER(search_query) as query,
           string_to_array(LOWER(search_query), ' ') as tokens
  )
  SELECT 
    p.id,
    p.name,
    p.price,
    p.image_url,
    CASE
      -- Exact match
      WHEN p.name_lower = search_tokens.query THEN 100
      -- Starts with query
      WHEN p.name_lower LIKE search_tokens.query || '%' THEN 80
      -- Contains all tokens in order
      WHEN p.name_lower LIKE '%' || array_to_string(search_tokens.tokens, '%') || '%' THEN 60
      -- Contains query as substring
      WHEN p.name_lower LIKE '%' || search_tokens.query || '%' THEN 40
      -- Fuzzy match (if needed later)
      ELSE 20
    END as relevance
  FROM products p, search_tokens
  WHERE 
    p.name_lower LIKE '%' || search_tokens.query || '%'
    OR p.name_lower LIKE '%' || array_to_string(search_tokens.tokens, '%') || '%'
  ORDER BY relevance DESC, p.name
  LIMIT 20;
END;
$$ LANGUAGE plpgsql;
```

### Example Searches
```
"yogur"     → Yogur griego, Yogur natural, Yogur DANONE
"tomate"    → Tomate pera, Tomate frito, Tomate cherry  
"aceite ol" → Aceite de oliva virgen extra, Aceite de oliva
"pollo"     → Pechuga de pollo, Muslos de pollo
```

## Data Import Flow

1. **Initial Import**
   - Run scraper to get all products
   - Insert into products table
   - Create search indexes

2. **Weekly Updates**
   - Re-run scraper
   - Update prices and availability
   - Add any new products

3. **Search Preprocessing**
   ```sql
   -- On insert/update, compute search fields
   UPDATE products SET name_lower = LOWER(name);
   ```

## Performance Considerations

- ~5,000 products = small dataset
- All searches will be sub-10ms with proper indexes
- No need for caching initially
- PostgreSQL on small VPS will handle this easily

## Migration Strategy

### Phase 1: MVP (Local Storage Only)
- No backend database initially
- All data in browser localStorage
- Product search hits simple API endpoint

### Phase 2: Add PostgreSQL
- Move recipes to database
- Keep products in PostgreSQL
- Add user accounts

### Phase 3: Sync
- Sync between devices
- Shared household access
- Conflict resolution

## Scaling Strategy

### Current: Monolith Database
All tables in one PostgreSQL database for MVP (single user).

### Future: Logical Separation
```
Product Data (Shared, Cacheable)
├── products table (5k rows, updates weekly)
├── Read-heavy, rarely changes
└── Can be cached aggressively

User Data (Per-User)
├── recipes (user-specific)
├── shopping_lists (user-specific)
├── Write-heavy, frequent updates
└── Needs different scaling strategy
```

### Key Design Principles

1. **Reference, Don't Embed**
   ```sql
   -- GOOD: Store product reference
   recipe_ingredients.product_id = "mercadona_123"
   
   -- BAD: Store product data
   recipe_ingredients.product_name = "Tomate pera"
   recipe_ingredients.product_price = 2.50
   ```

2. **Service Layer Abstraction**
   ```javascript
   // Design for future split
   ProductService.search()     // Today: PostgreSQL, Tomorrow: Elasticsearch
   RecipeService.getUserRecipes()  // Today: Same DB, Tomorrow: User DB
   ```

3. **Migration Path**
   - **Phase 1**: Single DB, single user (MVP)
   - **Phase 2**: Add user_id, multi-user in same DB
   - **Phase 3**: Move products to cached service/CDN
   - **Phase 4**: Shard user data by region if needed

### Why This Works
- Product IDs are stable (won't change)
- Products rarely update (weekly scrape is enough)
- User data is isolated (each user's recipes are independent)
- Can split databases later without changing app logic

## Open Questions

1. **Product categories** - Does Mercadona API provide categories?
2. **Brand extraction** - Is brand in product name or separate field?
3. **Product availability** - Track in-stock status?
4. **Price history** - Store historical prices?
5. **Nutritional data** - Available from API?