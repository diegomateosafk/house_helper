# House Helper Frontend

Mobile-first web application for meal planning and shopping list management with Mercadona products.

## 🚀 Quick Start

### Prerequisites
1. Backend API running on http://localhost:8000
2. Database populated with Mercadona products

### Start the Frontend

```bash
# From the frontend directory
python3 serve.py

# Or using Python's built-in server
python3 -m http.server 3000
```

Then open http://localhost:3000 in your browser.

## 📱 Features

### Recipes Tab
- ➕ Create new recipes with Mercadona products
- ✏️ Edit existing recipes
- 🗑️ Delete recipes
- 📝 Add cooking instructions and timing
- 🔍 Real-time product search with autocomplete
- ✅ Select recipes for shopping list generation

### Shopping List Tab
- 🛒 Auto-generated from selected recipes
- ✅ Check off items while shopping
- ➕ Add manual items to the list
- 📊 Progress tracking
- 🖼️ Product images from Mercadona

### Products Tab
- 🔍 Search all Mercadona products
- 💰 View prices and images
- 📈 Relevance-based search results

## 🎨 Technology Stack

- **Alpine.js**: Reactive UI without build step
- **Tailwind CSS**: Utility-first styling via CDN
- **Vanilla JavaScript**: No framework dependencies
- **Mobile-first**: Optimized for phone screens

## 📱 Mobile Experience

The app is designed mobile-first with:
- Large touch targets
- Sticky navigation
- Smooth scrolling
- Responsive grid layouts
- Touch-optimized checkboxes
- Native-like tab navigation

## 🔧 Development

### File Structure
```
frontend/
├── index.html      # Main HTML with Alpine.js components
├── app.js          # Application logic
├── serve.py        # Development server
└── README.md       # This file
```

### API Integration

The frontend expects the backend API at `http://localhost:8000/api/v1`

Key endpoints used:
- `GET /products/search` - Product search
- `GET/POST/PUT/DELETE /recipes` - Recipe management
- `POST /shopping-lists/generate` - Generate list from recipes
- `PUT /shopping-lists/{id}/items/{item_id}/check` - Check off items

### State Management

Alpine.js manages all state in the `houseHelper()` function:
- `recipes[]` - All user recipes
- `currentList` - Active shopping list
- `selectedRecipes[]` - Recipes selected for list generation
- `activeTab` - Current view (recipes/shopping/products)

## 🐛 Troubleshooting

### CORS Issues
The backend should have CORS configured for `http://localhost:3000`. This is already set in `backend/config.py`.

### No Products Found
1. Ensure the database is populated:
```bash
cd ../scraping
python mercadona_scraper.py
cd ../database
python setup_database.py
```

### Backend Connection Failed
1. Check backend is running:
```bash
cd ../backend
uvicorn main:app --reload
```

### Images Not Loading
Mercadona CDN images are loaded directly. If they fail, a placeholder is shown.

## 🚀 Production Deployment

For production:
1. Build static files (currently no build needed)
2. Serve with nginx or similar
3. Update `API_URL` in `app.js` to production backend
4. Consider adding:
   - PWA manifest for installability
   - Service worker for offline support
   - Image optimization/caching
   - Minification of JS/CSS

## 📝 Future Enhancements

- [ ] Offline support with service worker
- [ ] PWA installation prompt
- [ ] Recipe categories/tags
- [ ] Meal planning calendar
- [ ] Share shopping lists
- [ ] Recipe photos
- [ ] Nutritional information
- [ ] Price tracking/history
- [ ] Barcode scanning
- [ ] Voice input for search