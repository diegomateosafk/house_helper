# 📋 PRD: Family Meal Planning & Shopping App

## Product Vision
A shared household app for couples to plan meals and generate smart shopping lists using actual Mercadona products.

## Core Problem
- Planning meals is repetitive mental load
- Multiple grocery trips waste time
- "What should we cook?" daily decision fatigue
- Both partners need access to same information

## Target Users
- You & GF (both engineers)
- Shop primarily at Mercadona
- Cook at home regularly
- Want to reduce household management overhead

---

## 🎯 PoC Features

### 1. Recipe Library
**What:** Store your actual recipes you cook

**How it works:**
- Add recipe name + ingredients with quantities
- Each ingredient links to Mercadona product
- Simple form: Name, ingredients, done
- No tags, notes, or ratings in PoC

### 2. Meal Selection
**What:** Pick what you'll cook this week

**How it works:**
- See list of your recipes
- Select 4-5 for the week
- No calendar/scheduling - just "this week's meals"

### 3. Smart Grocery List Generation
**What:** Auto-generate shopping list from selected meals

**How it works:**
- Combines ingredients from all selected recipes
- Merges quantities (2 recipes need 1 onion each = 2 onions)
- Shows as checklist for shopping

### 4. Product Search & Add
**What:** Add items to shopping list

**How it works:**
- Type product name (e.g., "tomate")
- Backend searches Mercadona product database
- Shows options with images/prices
- Tap to add to list
- Can add quantity

### 5. ~~Shared Access~~ (Post-PoC)
**Note:** Single user access only in PoC to avoid sync complexity

---

## 📱 User Flows

### Flow 1: First Time Setup
1. Open app (no account needed for PoC)
2. Add first recipe

### Flow 2: Adding a Recipe
1. Tap "New Recipe"
2. Enter name: "Pollo al Limón"
3. Add ingredients:
   - Type "pollo" → Select "Pechuga de pollo (bandeja)"
   - Type "limon" → Select "Limones malla"
   - Enter quantities
4. Save

### Flow 3: Weekly Planning
1. Open app Sunday evening
2. See all recipes
3. Check 4-5 recipes for the week
4. Tap "Generate List"
5. Review combined ingredients
6. Add extras (search: "papel" → select "Papel higiénico")

### Flow 4: Shopping
1. At Mercadona, open app
2. See grocery list with product images
3. Check off as you shop

---

## 🔧 Technical Requirements

### Data Sources
- **Mercadona product catalog** (~5,000 items)
  - Name, price, image URL
  - Weekly scraper updates
- **User recipes & lists** 
  - Stored in our database

### Platform
- **Web App** (single user)
- Works on mobile browser
- PostgreSQL for data persistence
- No authentication needed for PoC

### Search
- **Fast autocomplete** on product names
- Spanish language support
- Fuzzy matching ("tomate" finds "Tomate pera", "Tomate frito")

### Data Storage
- **PostgreSQL** for all data (products, recipes, lists)
- **Backend API** handles all operations
- Single user, no authentication in PoC

---