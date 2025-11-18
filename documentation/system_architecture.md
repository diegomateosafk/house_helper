# System Architecture

## Overall System Flow

```mermaid
graph TB
    subgraph "Data Sources"
        MERC[Mercadona API<br/>Public Product Data]
    end
    
    subgraph "Data Pipeline"
        SCRAPER[Python Scraper<br/>mercadona_scraper.py]
        JSON[JSON File<br/>~4,500 products]
    end
    
    subgraph "Database Layer"
        PG[(PostgreSQL<br/>Port 5433)]
        TABLES[Tables:<br/>• products<br/>• recipes<br/>• recipe_ingredients<br/>• shopping_lists<br/>• shopping_list_items]
        SEARCH[Spanish Search<br/>pg_trgm extension]
    end
    
    subgraph "Backend API"
        FASTAPI[FastAPI Server<br/>Port 8000]
        
        subgraph "API Endpoints"
            PRODUCTS[Products API<br/>/api/v1/products]
            RECIPES[Recipes API<br/>/api/v1/recipes]
            SHOPPING[Shopping Lists API<br/>/api/v1/shopping-lists]
        end
        
        subgraph "Service Layer"
            MODELS[SQLAlchemy Models]
            SERVICES[Business Logic]
            SCHEMAS[Pydantic Schemas]
        end
    end
    
    subgraph "Client Layer"
        CLIENT[Web Client<br/>Future: Mobile-first PWA]
        STATE[Client State<br/>• Current list ID<br/>• User session]
    end
    
    MERC -->|Weekly scrape| SCRAPER
    SCRAPER -->|Save| JSON
    JSON -->|Import| PG
    PG <--> SEARCH
    PG <--> TABLES
    
    FASTAPI <--> MODELS
    MODELS <--> PG
    SERVICES <--> MODELS
    SCHEMAS <--> SERVICES
    
    PRODUCTS <--> SERVICES
    RECIPES <--> SERVICES
    SHOPPING <--> SERVICES
    
    CLIENT <-->|REST API| FASTAPI
    CLIENT --> STATE
```

## Data Flow Sequences

### 1. Product Search Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Service
    participant DB
    participant PgSearch as PostgreSQL Search
    
    Client->>API: GET /api/v1/products/search?q=tomate
    API->>Service: search_products("tomate")
    Service->>DB: Execute search_products() function
    DB->>PgSearch: Trigram similarity search
    PgSearch-->>DB: Ranked results
    DB-->>Service: Product list with relevance
    Service-->>API: Format response
    API-->>Client: JSON with products
```

### 2. Recipe Creation Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Service
    participant DB
    
    Client->>API: POST /api/v1/recipes
    Note over API: Validate request schema
    API->>Service: create_recipe(data)
    Service->>DB: Check product IDs exist
    alt Invalid products
        DB-->>Service: Products not found
        Service-->>API: ValueError
        API-->>Client: 400 Bad Request
    else Valid products
        Service->>DB: INSERT recipe
        Service->>DB: INSERT recipe_ingredients
        DB-->>Service: Recipe created
        Service-->>API: Recipe object
        API-->>Client: 200 OK + Recipe JSON
    end
```

### 3. Shopping List Generation Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Service
    participant DB
    
    Client->>API: POST /api/v1/shopping-lists/generate?recipe_ids=id1,id2
    API->>Service: generate_shopping_list([id1, id2])
    Service->>DB: Get recipes with ingredients
    Service->>Service: Aggregate quantities by product
    Service->>DB: INSERT shopping_list
    Service->>DB: INSERT shopping_list_items
    DB-->>Service: List created with ID
    Service-->>API: ShoppingList object
    API-->>Client: 200 OK + List JSON
    Note over Client: Store list ID in session
```

### 4. Shopping List Check-off Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Service
    participant DB
    
    Note over Client: Retrieve list ID from session
    Client->>API: PUT /api/v1/shopping-lists/{list_id}/items/{item_id}/check
    API->>Service: toggle_item_checked(list_id, item_id)
    Service->>DB: UPDATE item SET checked = !checked
    DB-->>Service: Item updated
    Service-->>API: Item status
    API-->>Client: 200 OK + checked status
    Client->>Client: Update UI checkbox
```

## Component Responsibilities

### Scraper (Python)
- Fetches Mercadona product catalog
- Handles pagination and categories
- Saves to JSON for import
- Rate limiting (0.5s delay)

### Database (PostgreSQL)
- Stores all application data
- Spanish text search with trigrams
- Referential integrity via foreign keys
- No business logic (dumb storage)

### Backend API (FastAPI)
- REST API endpoints
- Request validation (Pydantic)
- Business logic in service layer
- Stateless design (no sessions)

### Client (Future)
- User interface
- Session management
- Tracks "current" shopping list
- Offline capability (future)

## Key Design Patterns

### 1. Repository Pattern
```
API Endpoint → Service Layer → Model → Database
```

### 2. Stateless Backend
- No user sessions in backend
- No "current" flags in database
- Client manages all state

### 3. Aggregation Pattern
Shopping list generation aggregates ingredients:
```
Recipe A: 500g tomatoes
Recipe B: 300g tomatoes
→ Shopping List: 800g tomatoes
```

### 4. Foreign Key References
Products are never duplicated, always referenced:
```
Recipe → RecipeIngredient → Product
ShoppingList → ShoppingListItem → Product
```

## API Endpoint Summary

```mermaid
graph LR
    subgraph "Products"
        PS[GET /search?q=...]
    end
    
    subgraph "Recipes"
        RC[POST /]
        RL[GET /]
        RG[GET /:id]
        RU[PUT /:id]
        RD[DELETE /:id]
    end
    
    subgraph "Shopping Lists"
        SG[POST /generate]
        SL[GET /]
        SO[GET /:id]
        SA[POST /:id/items]
        SC[PUT /:id/items/:item_id/check]
    end
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Scraper** | Python + Requests | Web scraping |
| **Database** | PostgreSQL 15 | Data storage |
| **Search** | pg_trgm extension | Spanish fuzzy search |
| **Container** | Docker | Database isolation |
| **Backend** | FastAPI | REST API |
| **ORM** | SQLAlchemy | Database abstraction |
| **Validation** | Pydantic | Schema validation |
| **Server** | Uvicorn | ASGI server |
| **Client** | TBD (HTML/JS/Alpine) | User interface |

## Future Enhancements

1. **Authentication** - Multi-user support with login
2. **Async Backend** - Convert from sync to async SQLAlchemy
3. **Offline Sync** - PWA with local storage
4. **Unit Conversion** - Support kg, L, units
5. **Recipe Scaling** - Auto-adjust quantities for servings
6. **Meal Planning** - Weekly meal calendar
7. **Nutritional Info** - If Mercadona provides data
8. **Price Tracking** - Historical price charts