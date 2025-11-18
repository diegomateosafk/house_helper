# Mercadona Product Scraper

This folder contains the web scraper for fetching product data from Mercadona's public API.

## 📁 Structure

```
scraping/
├── mercadona_scraper.py  # Main scraper class
├── data/                  # Scraped data output
│   ├── mercadona_products.json  # Full product catalog
│   └── sample_products.json     # Sample of 10 products
└── README.md             # This documentation
```

## 🚀 Quick Start

### Test Scrape (10 products)
```bash
# From project root
uv run python scraping/mercadona_scraper.py
```

This runs a test scrape that:
- Fetches 10 sample products
- Saves to `data/sample_products.json`
- Takes ~5 seconds

### Full Scrape (All products)
The scraper is configured to run both test and full scrape by default. It will:
1. First get 10 sample products
2. Then automatically scrape all ~5,000 products
3. Save to `data/mercadona_products.json`
4. Takes 5-10 minutes

To run only the test (comment out lines 141-143 in mercadona_scraper.py):
```python
# print("\n🚀 Starting full scrape...")
# all_products = scraper.scrape_all_products()
# scraper.save_to_json(all_products)
```

## 📊 Data Structure

Each product contains:
```json
{
  "id": "4241",
  "name": "Aceite de oliva 0,4º Hacendado",
  "price": "17.25",
  "price_per_unit": "3.450",
  "unit": 5.0,
  "image_url": "https://prod-mercadona.imgix.net/images/...",
  "category": {
    "id": 12,
    "name": "Aceite, especias y salsas",
    "level": 0,
    "order": 7
  }
}
```

## 🔧 Configuration

### Postal Code
The scraper uses Madrid postal code (28012) by default. To change:
```python
scraper = MercadonaScraper(postal_code="08001")  # Barcelona
```

### Rate Limiting
The scraper includes a 0.5 second delay between category requests to be respectful to Mercadona's servers:
```python
time.sleep(0.5)  # Line 99
```

### SSL Certificate Issues
If you encounter SSL errors, the scraper uses `verify=False` for requests. This is safe for public data scraping but shows warnings. To suppress warnings:
```python
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
```

## 🛠️ How It Works

1. **Get Categories**: Fetches all main product categories from Mercadona API
2. **Traverse Subcategories**: For each category, gets all subcategories
3. **Fetch Products**: For each subcategory, fetches all products
4. **Parse Data**: Extracts relevant fields (name, price, image, etc.)
5. **Remove Duplicates**: Uses product ID to avoid duplicates
6. **Save to JSON**: Stores data in JSON format

## 📈 Statistics

After a full scrape, you'll get:
- **~4,500 products** (varies slightly)
- **26 main categories**
- **File size**: ~1.6 MB
- **Time**: 5-10 minutes

## 🔄 Updating Product Data

To refresh product data:

1. **Run the scraper**:
```bash
uv run python scraping/mercadona_scraper.py
```

2. **Import to database** (if database is set up):
```bash
uv run python database/setup_database.py
```

The database import handles updates automatically with `ON CONFLICT DO UPDATE`.

## ⚠️ Important Notes

### API Limitations
- No authentication required (public API)
- No official rate limits documented
- Scraper includes delays to be respectful

### Data Freshness
- Prices change weekly (especially fresh products)
- New products added regularly
- Recommend weekly updates for production

### Error Handling
The scraper includes try/catch blocks for each subcategory to handle:
- Network timeouts
- Missing product data
- API changes

If a subcategory fails, it logs the error and continues with the next one.

## 🐛 Troubleshooting

### SSL Certificate Error
```
ssl.SSLCertVerificationError: certificate verify failed
```
**Solution**: The scraper uses `verify=False` to bypass this. It's safe for public data.

### Connection Timeout
```
requests.exceptions.ConnectionError
```
**Solution**: Check your internet connection and try again.

### No Products Found
- Check if Mercadona's website is accessible
- Verify the postal code is valid
- Try with a VPN if outside Spain

### Import Error
```
ModuleNotFoundError: No module named 'requests'
```
**Solution**: Install dependencies:
```bash
uv sync
```

## 📝 Manual Testing

Test specific categories:
```python
from scraping.mercadona_scraper import MercadonaScraper

scraper = MercadonaScraper()

# Get all categories
categories = scraper.get_categories()
print(f"Found {len(categories)} categories")

# Get products from specific category
products = scraper.get_products_from_category(categories[0]['id'])
print(f"Category '{categories[0]['name']}' has {len(products)} products")

# Search for specific product in results
tomates = [p for p in products if 'tomate' in p['name'].lower()]
print(f"Found {len(tomates)} tomato products")
```

## 🔮 Future Improvements

- [ ] Add command-line arguments for configuration
- [ためPar allel scraping for faster execution
- [ ] Incremental updates (only changed products)
- [ ] Store price history
- [ ] Add nutritional information scraping
- [ ] Export to multiple formats (CSV, Excel)
- [ ] Webhook notifications when scraping completes
- [ ] Automated weekly scheduling with cron