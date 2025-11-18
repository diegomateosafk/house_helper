# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

House Helper is a family meal planning and shopping app focused on Mercadona products. It's currently in development phase with planning complete and ready for backend/frontend implementation.

## Commands

### Dependency Management
```bash
# Install dependencies (using uv or pip)
uv pip install -r requirements.txt  # or pip install requests

# Project uses Python 3.13+
```

### Scraper Operations
```bash
# Run test scrape (10 products) and full scrape
uv run python scraping/mercadona_scraper.py

# Takes 5-10 minutes, scrapes ~4,500 products from Mercadona API
# Saves to scraping/data/mercadona_products.json
```

### Database Setup
```bash
# Start PostgreSQL Docker container
docker start mercadona-db  # or docker run if first time

# Setup database and import products
uv run python database/setup_database.py

# Test search functionality
uv run python database/test_db_search.py
```

## Architecture

### Current Structure
- **Planning**: Complete product requirements, database schema, and technical decisions in `plan/`
- **Scraping**: `scraping/mercadona_scraper.py` fetches ~4,500 products from Mercadona's public API
  - No authentication required
  - Handles category traversal and product parsing
  - Saves to `scraping/data/mercadona_products.json`
- **Database**: PostgreSQL with Docker, setup scripts, and Spanish search in `database/`
  - Tables created and products imported
  - Spanish text search with trigram indexes
  - Connection on port 5433

### Planned Architecture (from planning docs)

**Backend Stack** (To be implemented):
- FastAPI for REST API
- PostgreSQL with Spanish-optimized search using pg_trgm
- SQLAlchemy ORM + Alembic migrations
- Service layer pattern for future scaling

**Frontend Stack** (To be implemented):
- Mobile-first web app
- HTML/JS with Alpine.js for reactivity
- Tailwind CSS for styling
- No build step initially

**Database Schema** (Defined in db_plan.md):
- `products`: Mercadona catalog (~5,000 items)
- `recipes`: User recipes linked to products
- `recipe_ingredients`: Product quantities for recipes
- `shopping_lists` & `shopping_list_items`: Generated lists

**API Endpoints** (Planned):
- `/api/products/search?q=` - Spanish product search
- `/api/recipes/*` - Recipe CRUD operations
- `/api/shopping-lists/generate` - Generate from selected recipes

### Key Technical Decisions

1. **Product Data Strategy**: Reference products by Mercadona ID, don't embed product data in recipes
2. **Image Handling**: Use Mercadona CDN URLs directly (no local storage)
3. **Search**: PostgreSQL with trigram indexes for Spanish fuzzy matching
4. **No Authentication**: Single-user PoC, no auth needed initially

## Development Workflow

### Phase 1 (Current): Setup & Data
- ✅ Scraper ready
- ⏳ Next: PostgreSQL setup and data import

### Phase 2: Backend API
- Implement FastAPI endpoints
- Product search with Spanish support
- Recipe and shopping list management

### Phase 3: Frontend
- Mobile-first interface
- Product search autocomplete
- Shopping list with check-off functionality

### Phase 4: Polish & Deploy
- PWA manifest for installability
- Deploy to VPS with Docker Compose

## Important Notes

- **Spanish Language**: All product searches and data are in Spanish
- **Postal Code**: Scraper uses Madrid postal code (28012) by default
- **Rate Limiting**: Scraper includes 0.5s delay between category requests
- **Data Updates**: Plan for weekly re-scraping to update prices
- **No Build Step**: Frontend uses vanilla JS initially for simplicity