#!/usr/bin/env python3
"""
Simple Mercadona Scraper - Gets product name, price, and image
No login required - uses their public API endpoints
"""

import requests
import json
import time
from typing import List, Dict

class MercadonaScraper:
    def __init__(self, postal_code="28012"):  # Madrid postal code
        self.base_url = "https://tienda.mercadona.es/api"
        self.postal_code = postal_code
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        
    def get_categories(self) -> List[Dict]:
        """Get all product categories"""
        url = f"{self.base_url}/categories/"
        response = requests.get(url, headers=self.headers, verify=False)
        return response.json()['results']
    
    def get_products_from_category(self, category_id: int) -> List[Dict]:
        """Get all products from a specific category"""
        url = f"{self.base_url}/categories/{category_id}/"
        params = {'postal_code': self.postal_code}
        response = requests.get(url, headers=self.headers, params=params, verify=False)
        data = response.json()
        
        products = []
        
        if 'categories' in data:
            # This category has subcategories
            for subcat in data['categories']:
                if 'products' in subcat:
                    products.extend(subcat['products'])
                # Check for deeper subcategories
                if 'categories' in subcat:
                    for subsubcat in subcat['categories']:
                        if 'products' in subsubcat:
                            products.extend(subsubcat['products'])
        
        if 'products' in data:
            products.extend(data['products'])
            
        return products
    
    def parse_product(self, product: Dict) -> Dict:
        """Extract the data we care about"""
        return {
            'id': product.get('id'),
            'name': product.get('display_name'),
            'price': product.get('price_instructions', {}).get('unit_price'),
            'price_per_unit': product.get('price_instructions', {}).get('reference_price'),
            'unit': product.get('price_instructions', {}).get('unit_size'),
            'image_url': product.get('thumbnail'),
            'category': product.get('categories', [''])[0] if product.get('categories') else ''
        }
    
    def scrape_all_products(self, limit=None) -> List[Dict]:
        """Scrape all products from Mercadona"""
        print("🔍 Getting categories...")
        main_categories = self.get_categories()
        
        all_products = []
        product_ids = set()  # To avoid duplicates
        
        for i, main_cat in enumerate(main_categories):
            if limit and len(all_products) >= limit:
                break
                
            print(f"📦 Main category {i+1}/{len(main_categories)}: {main_cat['name']}")
            
            # Get subcategories from main category
            if 'categories' in main_cat:
                for subcat in main_cat['categories']:
                    if limit and len(all_products) >= limit:
                        break
                    
                    print(f"  → Scraping subcategory: {subcat['name']}")
                    
                    try:
                        products = self.get_products_from_category(subcat['id'])
                        
                        for product in products:
                            if product['id'] not in product_ids:
                                product_ids.add(product['id'])
                                parsed = self.parse_product(product)
                                all_products.append(parsed)
                                
                                if limit and len(all_products) >= limit:
                                    print(f"✅ Reached limit of {limit} products")
                                    break
                        
                        # Be nice to their servers
                        time.sleep(0.5)
                        
                    except Exception as e:
                        print(f"❌ Error in subcategory {subcat['name']}: {e}")
                        continue
        
        return all_products
    
    def save_to_json(self, products: List[Dict], filename="scraping/data/mercadona_products.json"):
        """Save products to JSON file"""
        import os
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
        print(f"✅ Saved {len(products)} products to {filename}")
    
    def get_sample_products(self, num=10):
        """Quick test - get a few products"""
        products = self.scrape_all_products(limit=num)
        
        print(f"\n🛒 Found {len(products)} products:\n")
        for p in products:
            print(f"📦 {p['name']}")
            print(f"   💰 {p['price']}€")
            if p['image_url']:
                print(f"   🖼️  {p['image_url'][:50]}...")
            print()
        
        return products

# Quick test
if __name__ == "__main__":
    scraper = MercadonaScraper()
    
    # Test with 10 products first
    print("Testing with 10 products...\n")
    products = scraper.get_sample_products(10)
    
    # Save the sample to check data structure
    scraper.save_to_json(products, "scraping/data/sample_products.json")
    
    # Uncomment to scrape everything (takes ~5-10 minutes)
    print("\n🚀 Starting full scrape...")
    all_products = scraper.scrape_all_products()
    scraper.save_to_json(all_products)