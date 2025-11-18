# Additional Details - Technical Decisions

## Tech Stack (Decided)

### Backend
- **Python** with **FastAPI** (modern, async, auto-docs)
- **PostgreSQL** from start (no local storage phase)
- **SQLAlchemy** for ORM
- **Alembic** for migrations

### Frontend
- **Mobile-first web app** (PWA-ready)
- **Simple HTML/JS** with **Alpine.js** (lightweight reactivity)
- **Tailwind CSS** (utility-first, mobile-friendly)
- **No build step** initially (keep it simple)
- **Future**: Native apps via PWA wrappers or React Native

### Deployment (PoC)
- Local development first
- Single VPS when ready (DigitalOcean/Hetzner)
- Docker compose for easy setup

## API Design

```python
# Product endpoints (read-only)
GET /api/products/search?q=tomate  # Search products
GET /api/products/{id}              # Get single product

# Recipe endpoints
GET  /api/recipes                   # List all recipes
POST /api/recipes                   # Create recipe
GET  /api/recipes/{id}              # Get single recipe
PUT  /api/recipes/{id}              # Update recipe
DELETE /api/recipes/{id}            # Delete recipe

# Shopping list endpoints
POST /api/shopping-lists/generate   # Generate from selected recipes
GET  /api/shopping-lists/current    # Get current list
PUT  /api/shopping-lists/{id}/items/{item_id}/check  # Check off item
POST /api/shopping-lists/items      # Add manual item
```

## Development Phases

### Phase 1: Database & Scraping (Day 1)
1. Setup PostgreSQL
2. Run Mercadona scraper
3. Import ~5,000 products
4. Test Spanish search queries

### Phase 2: Backend API (Day 2)
1. FastAPI setup
2. Product search endpoint
3. Recipe CRUD endpoints
4. Shopping list generation

### Phase 3: Basic Frontend (Day 3-4)
1. Recipe list page (mobile-first)
2. Add recipe form with product search
3. Shopping list view
4. Check off items with touch gestures

### Phase 4: Polish (Day 5)
1. PWA manifest (installable)
2. Error handling
3. Loading states
4. Deploy to VPS
5. Test "Add to Home Screen" flow

## UI/UX Approach

**Decision: Build first, design later**
- Start with functional HTML forms
- Add Tailwind for basic styling
- Iterate based on actual usage
- No mockups needed for PoC

## Data Management

### Scraping Strategy
```python
# One-time scrape for PoC
python mercadona_scraper.py
# Saves to products.json
# Import to PostgreSQL

# Future: Weekly cron job
# 0 2 * * 1 /usr/bin/python /app/scraper.py
```

### Image Handling Strategy

**PoC Approach: Use Mercadona CDN URLs directly**
```sql
-- Store original URL from Mercadona
image_url = "https://prod-mercadona.imgix.net/images/..."
```

**Reasons:**
- Zero storage cost (no 5GB of images)
- No bandwidth usage
- Always up-to-date
- Simplest implementation

**Future options if needed:**
1. Download & serve locally (full control, offline)
2. Cache proxy (download on first request)
3. CDN service (Cloudflare Images)

For now, hotlinking from Mercadona works fine and keeps things simple.

### Sample Recipes (I'll provide)
1. **Pollo al Limón** - Simple, common ingredients
2. **Pasta Carbonara** - Tests duplicate ingredients (eggs, cheese)
3. **Ensalada Mixta** - Fresh products, different units

## Error Handling

**PoC Approach: Fail fast, fix later**
- Log errors to console
- Basic try/catch in API
- User-friendly messages in UI
- No complex recovery logic

## Testing Strategy

**PoC Level:**
- Manual testing during development
- Real Mercadona data from day 1
- Test with 3-5 real recipes
- No unit tests initially

**Future:**
- Add pytest for API
- Integration tests for scraper
- UI testing with Playwright

## Not in PoC Scope

1. **Authentication** - Single user, no login
2. **Data backup** - PostgreSQL on VPS is enough
3. **Offline support** - Requires internet
4. **PWA features** - Just a web app
5. **Nutritional data** - Just products and prices
6. **Receipt scanning** - Manual entry only
7. **Multi-language** - Spanish only
8. **Analytics** - No tracking

## Open Technical Questions

1. **Product updates** - How to handle price changes?
   - For now: Overwrite on each scrape
   
2. **Product matching** - What if product disappears?
   - For now: Keep product_id reference, show "Not available"
   
3. **Quantity units** - How to handle kg vs units?
   - For now: Free text field, no conversion

4. **Search performance** - Need caching?
   - For now: PostgreSQL is fast enough for 5k products

## Success Criteria for PoC

✅ **Working = Success**
- Can add recipes with real products
- Can generate shopping list
- Can check off items while shopping
- Search finds products in Spanish
- Data persists between sessions

## Next Steps After PoC

1. User feedback session
2. Add user accounts & multi-device sync
3. Implement weekly scraping
4. Share with partner feature
5. Add meal planning calendar
6. **App Store deployment** (when ready):
   - Android: TWA wrapper for Play Store ($25)
   - iOS: PWA or React Native for App Store ($99/year)