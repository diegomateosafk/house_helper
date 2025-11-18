# House Helper - Meal Planning & Shopping List App

A personal household management app focused on meal planning and smart grocery shopping at Mercadona.

## 🚀 Getting Started

### Prerequisites
- Python 3.13+ with `uv` package manager
- Docker (for PostgreSQL database)
- ~10 minutes for initial setup

### Step 1: Install Dependencies
```bash
# From project root
cd house_helper
uv sync

# Or if you prefer pip:
pip install -r backend/requirements.txt
```

### Step 2: Configure Environment Variables
```bash
# Copy the example environment file
cp .env.example .env

# The default values work for local development:
# DATABASE_URL=postgresql://mercadona:mercadona123@localhost:5433/mercadona_db
```

### Step 3: Start PostgreSQL Database
```bash
# Check if container exists
docker ps -a | grep mercadona-db

# If it doesn't exist, create it (use credentials from .env):
docker run -d \
  --name mercadona-db \
  -e POSTGRES_USER=mercadona \
  -e POSTGRES_PASSWORD=mercadona123 \
  -e POSTGRES_DB=mercadona_db \
  -p 5433:5432 \
  postgres:15

# If it exists but is stopped:
docker start mercadona-db
```

### Step 4: Scrape Mercadona Products
```bash
# This will scrape ~4,500 products (takes 5-10 minutes)
uv run python scraping/mercadona_scraper.py
```

### Step 5: Setup Database & Import Products
```bash
# Create tables and import products
uv run python database/setup_database.py

# Add multi-household support
uv run python database/add_household_support.py

# Test that search works
uv run python database/test_db_search.py
```

### Step 6: Start the Backend API
```bash
cd backend
uv run uvicorn main:app --reload

# API will be available at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Step 7: Start the Frontend
```bash
# In a new terminal
cd frontend
python3 serve.py

# Open http://localhost:3000 in your browser
```

## 📱 Using the App

1. **Create Recipes** (Recipes tab)
   - Click "➕ Nueva Receta"
   - Search and add Mercadona products
   - Set quantities in grams
   - Save recipe

2. **Generate Shopping List**
   - Select recipes with checkboxes
   - Click "🛒 Generar Lista"
   - Switches to Shopping tab automatically

3. **Shop at Mercadona**
   - Check off items as you shop
   - Add extra items with search
   - Progress bar shows completion

## Project Structure

```
house_helper/
├── backend/              # FastAPI backend
│   ├── main.py          # API entry point
│   ├── api/             # API endpoints
│   ├── models.py        # SQLAlchemy models
│   └── schemas.py       # Pydantic schemas
├── frontend/            # Web interface
│   ├── index.html       # Main app
│   ├── app.js          # Alpine.js logic
│   └── serve.py        # Dev server
├── database/            # Database setup
│   └── setup_database.py
├── scraping/            # Mercadona scraper
│   ├── mercadona_scraper.py
│   └── data/           # Scraped products JSON
└── plan/               # Planning documents
```

## Tech Stack

- **Backend**: Python, FastAPI, PostgreSQL, SQLAlchemy
- **Frontend**: HTML/JS with Alpine.js, Tailwind CSS
- **Database**: PostgreSQL with Spanish text search
- **Data**: Mercadona product catalog (scraped)

## Features

- ✅ Recipe management with real Mercadona products
- ✅ Spanish fuzzy product search
- ✅ Auto-generated shopping lists from recipes
- ✅ Check-off items while shopping
- ✅ Add manual items to list
- ✅ Mobile-first responsive design
- ✅ Product images and prices from Mercadona

## Troubleshooting

### "command not found: uvicorn"
```bash
# Install with uv:
uv sync

# Or with pip:
pip install uvicorn fastapi
```

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
# You need to install dependencies first:
cd house_helper
uv sync
```

### Database connection failed
```bash
# Make sure Docker container is running:
docker ps | grep mercadona-db

# If not running:
docker start mercadona-db
```

### No products found
```bash
# Run the scraper first:
uv run python scraping/mercadona_scraper.py

# Then import to database:
uv run python database/setup_database.py
```