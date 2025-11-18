# Database Tables Documentation

## Overview
PostgreSQL database running on Docker (port 5433) with Spanish text search capabilities using pg_trgm extension.

## Tables

### 1. `products` (Read-Only)
**Purpose:** Mercadona product catalog (~4,500 items) scraped from their public API

| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| `id` | STRING | Mercadona product ID | PRIMARY KEY |
| `name` | TEXT | Product name in Spanish | NOT NULL |
| `name_lower` | TEXT | Lowercase name for search | NOT NULL |
| `price` | NUMERIC(10,2) | Price in euros | |
| `price_per_unit` | NUMERIC(10,3) | Price per unit (€/kg, €/L) | |
| `unit` | NUMERIC(10,2) | Unit size | |
| `image_url` | TEXT | URL to product image on Mercadona CDN | |
| `category_name` | TEXT | Product category | |
| `last_updated` | TIMESTAMP | When product was last scraped | DEFAULT: now() |

**Notes:**
- Never modified by the application (only by scraper)
- Uses trigram index on `name_lower` for fuzzy Spanish search
- Referenced by recipes and shopping lists via foreign keys

---

### 2. `recipes`
**Purpose:** User-created recipes with cooking instructions

| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| `id` | UUID | Unique recipe identifier | PRIMARY KEY, auto-generated |
| `name` | TEXT | Recipe name | NOT NULL |
| `instructions` | TEXT | Step-by-step cooking instructions | |
| `servings` | INTEGER | Number of people this recipe serves | DEFAULT: 4 |
| `prep_time_minutes` | INTEGER | Preparation time in minutes | |
| `cook_time_minutes` | INTEGER | Cooking time in minutes | |
| `created_at` | TIMESTAMP | When recipe was created | DEFAULT: now() |
| `last_made` | TIMESTAMP | Last time recipe was cooked | |
| `local_id` | TEXT | Client-side ID for offline sync | UNIQUE |

**Relationships:**
- Has many `recipe_ingredients` (cascade delete)

---

### 3. `recipe_ingredients`
**Purpose:** Junction table linking recipes to products with quantities

| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| `id` | UUID | Unique identifier | PRIMARY KEY, auto-generated |
| `recipe_id` | UUID | Reference to recipe | FOREIGN KEY → recipes.id, NOT NULL |
| `product_id` | STRING | Reference to product | FOREIGN KEY → products.id, NOT NULL |
| `quantity` | NUMERIC(10,2) | Amount needed in grams | NOT NULL |
| `unit` | STRING | Unit of measurement | DEFAULT: 'g' |
| `notes` | TEXT | Optional notes (e.g., "diced", "optional") | |

**Constraints:**
- UNIQUE(recipe_id, product_id) - No duplicate products in same recipe
- Cascade delete when parent recipe is deleted

---

### 4. `shopping_lists`
**Purpose:** Shopping lists generated from recipes or manually created

| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| `id` | UUID | Unique list identifier | PRIMARY KEY, auto-generated |
| `created_at` | TIMESTAMP | When list was created | DEFAULT: now() |
| `completed_at` | TIMESTAMP | When all items were checked | |
| `local_id` | TEXT | Client-side ID for offline sync | UNIQUE |

**Notes:**
- No `is_current` field - client manages which list is active
- Stateless backend design for multi-user support

**Relationships:**
- Has many `shopping_list_items` (cascade delete)

---

### 5. `shopping_list_items`
**Purpose:** Items in a shopping list with check-off status

| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| `id` | UUID | Unique item identifier | PRIMARY KEY, auto-generated |
| `list_id` | UUID | Reference to shopping list | FOREIGN KEY → shopping_lists.id, NOT NULL |
| `product_id` | STRING | Reference to product | FOREIGN KEY → products.id |
| `quantity` | NUMERIC(10,2) | Amount to buy in grams | NOT NULL |
| `unit` | STRING | Unit of measurement | DEFAULT: 'g' |
| `checked` | BOOLEAN | Whether item has been purchased | DEFAULT: false |
| `added_manually` | BOOLEAN | True if added manually vs from recipe | DEFAULT: false |
| `custom_name` | TEXT | For manual items without product match | |

**Constraints:**
- UNIQUE(list_id, product_id, custom_name) - No duplicate items in same list
- Cascade delete when parent list is deleted

---

## Database Functions

### `search_products(query TEXT)`
PostgreSQL function that performs Spanish fuzzy text search on products:
- Uses trigram similarity for typo tolerance
- Orders by relevance score
- Returns products with similarity > 0.1

**Example:**
```sql
SELECT * FROM search_products('tomate') LIMIT 10;
```

---

## Indexes

1. **Trigram index on products.name_lower**
   - Enables fast fuzzy Spanish text search
   - Handles typos and partial matches

2. **Primary key indexes** on all id columns

3. **Foreign key indexes** for efficient joins

---

## Design Decisions

1. **No Soft Deletes:** Hard deletes only - simpler for PoC
2. **UUID Primary Keys:** For recipes and lists (future offline sync)
3. **String IDs for Products:** Preserve Mercadona's product IDs
4. **Grams Only:** All quantities in grams - no unit conversion complexity
5. **Stateless Lists:** No "current" flag - client tracks active list
6. **Cascade Deletes:** Deleting recipe/list removes all child records