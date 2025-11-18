#!/usr/bin/env python3
"""
Test database search functionality with various Spanish queries
"""

import psycopg2
from psycopg2.extras import DictCursor
import time
from typing import List, Tuple
import os
from dotenv import load_dotenv
from urllib.parse import urlparse

# Load environment variables
load_dotenv()

# Parse DATABASE_URL from environment
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://mercadona:mercadona123@localhost:5433/mercadona_db"
)

# Parse connection string into components
url = urlparse(DATABASE_URL)
DB_CONFIG = {
    'host': url.hostname or 'localhost',
    'port': url.port or 5433,
    'database': url.path[1:] if url.path else 'mercadona_db',
    'user': url.username or 'mercadona',
    'password': url.password or 'mercadona123'
}

def connect():
    """Create database connection"""
    return psycopg2.connect(**DB_CONFIG, cursor_factory=DictCursor)

def search_products(query: str, limit: int = 10) -> List[dict]:
    """Search products using the database function"""
    conn = connect()
    cur = conn.cursor()
    
    start_time = time.time()
    cur.execute("SELECT * FROM search_products(%s)", (query,))
    results = cur.fetchall()[:limit]
    search_time = (time.time() - start_time) * 1000  # Convert to ms
    
    conn.close()
    
    return [dict(r) for r in results], search_time

def direct_search(query: str, limit: int = 10) -> List[dict]:
    """Direct SQL search for comparison"""
    conn = connect()
    cur = conn.cursor()
    
    start_time = time.time()
    cur.execute("""
        SELECT id, name, price, image_url, category_name
        FROM products
        WHERE name_lower LIKE %s
        ORDER BY name
        LIMIT %s
    """, (f"%{query.lower()}%", limit))
    
    results = cur.fetchall()
    search_time = (time.time() - start_time) * 1000
    
    conn.close()
    
    return [dict(r) for r in results], search_time

def test_search_queries():
    """Test various Spanish search queries"""
    
    test_queries = [
        # Basic searches
        ("tomate", "Tomato products"),
        ("aceite", "Oil products"),
        ("yogur", "Yogurt products"),
        ("pollo", "Chicken products"),
        ("leche", "Milk products"),
        
        # Multi-word searches
        ("aceite oliva", "Olive oil"),
        ("yogur griego", "Greek yogurt"),
        ("tomate frito", "Fried tomato sauce"),
        
        # Partial matches
        ("choc", "Chocolate products"),
        ("jam", "Ham products"),
        
        # Brand searches
        ("hacendado", "Hacendado brand products"),
        
        # Category-like searches
        ("pan", "Bread products"),
        ("agua", "Water products"),
        ("café", "Coffee products"),
    ]
    
    print("=" * 80)
    print("🔍 TESTING DATABASE SEARCH FUNCTIONALITY")
    print("=" * 80)
    
    for query, description in test_queries:
        print(f"\n📝 Query: '{query}' - {description}")
        print("-" * 40)
        
        results, search_time = search_products(query, limit=5)
        
        if results:
            print(f"✅ Found {len(results)} results in {search_time:.2f}ms")
            for i, product in enumerate(results, 1):
                price = f"{product['price']}€" if product['price'] else "N/A"
                relevance = product.get('relevance', 0)
                print(f"  {i}. {product['name'][:50]:<50} {price:>8} (relevance: {relevance})")
        else:
            print(f"❌ No results found")
    
    print("\n" + "=" * 80)

def test_search_performance():
    """Test search performance with different query types"""
    
    print("\n📊 PERFORMANCE TESTING")
    print("=" * 80)
    
    performance_queries = [
        ("a", "Single letter (many matches)"),
        ("xyz", "Non-existent product"),
        ("aceite de oliva virgen extra", "Long specific query"),
        ("yogur", "Common product"),
    ]
    
    for query, description in performance_queries:
        # Test optimized search function
        results, func_time = search_products(query, limit=20)
        
        # Test direct SQL search
        direct_results, sql_time = direct_search(query, limit=20)
        
        print(f"\n🔍 Query: '{query}' - {description}")
        print(f"  Function search: {len(results)} results in {func_time:.2f}ms")
        print(f"  Direct SQL:      {len(direct_results)} results in {sql_time:.2f}ms")
        print(f"  Speedup:         {sql_time/func_time:.1f}x" if func_time > 0 else "  Speedup: N/A")

def test_special_characters():
    """Test queries with special characters"""
    
    print("\n🔤 SPECIAL CHARACTER TESTING")
    print("=" * 80)
    
    special_queries = [
        "café",
        "niño",
        "jamón",
        "0,4º",  # From "Aceite de oliva 0,4º"
        "yogur 0%",
    ]
    
    for query in special_queries:
        results, search_time = search_products(query, limit=3)
        print(f"\n'{query}': {len(results)} results")
        for product in results[:2]:
            print(f"  - {product['name']}")

def get_database_stats():
    """Get database statistics"""
    
    conn = connect()
    cur = conn.cursor()
    
    print("\n📈 DATABASE STATISTICS")
    print("=" * 80)
    
    # Total products
    cur.execute("SELECT COUNT(*) FROM products")
    total_products = cur.fetchone()[0]
    
    # Products by category
    cur.execute("""
        SELECT category_name, COUNT(*) as count
        FROM products
        WHERE category_name IS NOT NULL
        GROUP BY category_name
        ORDER BY count DESC
        LIMIT 10
    """)
    top_categories = cur.fetchall()
    
    # Price statistics
    cur.execute("""
        SELECT 
            MIN(price) as min_price,
            MAX(price) as max_price,
            AVG(price) as avg_price,
            PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price) as median_price
        FROM products
        WHERE price IS NOT NULL
    """)
    price_stats = cur.fetchone()
    
    # Products with no price
    cur.execute("SELECT COUNT(*) FROM products WHERE price IS NULL")
    no_price = cur.fetchone()[0]
    
    conn.close()
    
    print(f"\n📦 Total Products: {total_products:,}")
    print(f"📊 Products without price: {no_price}")
    print(f"\n💰 Price Statistics:")
    print(f"  Min:    {price_stats['min_price']:.2f}€")
    print(f"  Max:    {price_stats['max_price']:.2f}€")
    print(f"  Avg:    {price_stats['avg_price']:.2f}€")
    print(f"  Median: {price_stats['median_price']:.2f}€")
    
    print(f"\n📂 Top Categories by Product Count:")
    for cat in top_categories:
        print(f"  {cat['category_name']:<40} {cat['count']:>5} products")

def main():
    """Run all tests"""
    
    try:
        # Test connection
        conn = connect()
        conn.close()
        print("✅ Database connection successful\n")
        
        # Run tests
        test_search_queries()
        test_search_performance()
        test_special_characters()
        get_database_stats()
        
        print("\n" + "=" * 80)
        print("✅ All tests completed successfully!")
        print("=" * 80)
        
    except psycopg2.OperationalError as e:
        print(f"❌ Could not connect to database: {e}")
        print("\nMake sure the Docker container is running:")
        print("  docker ps | grep mercadona-db")
        print("\nTo start it:")
        print("  docker start mercadona-db")
    except Exception as e:
        print(f"❌ Error: {e}")
        raise

if __name__ == "__main__":
    main()