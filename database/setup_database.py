#!/usr/bin/env python3
"""
Setup PostgreSQL database and import Mercadona products
"""

import json
import psycopg2
from psycopg2.extras import execute_values
import sys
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

def create_tables(conn):
    """Create all database tables"""
    cur = conn.cursor()
    
    # Enable UUID extension
    cur.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";")
    
    # Enable trigram extension for Spanish text search
    cur.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")
    
    # Drop existing tables if they exist (for development)
    cur.execute("""
        DROP TABLE IF EXISTS shopping_list_items CASCADE;
        DROP TABLE IF EXISTS shopping_lists CASCADE;
        DROP TABLE IF EXISTS recipe_ingredients CASCADE;
        DROP TABLE IF EXISTS recipes CASCADE;
        DROP TABLE IF EXISTS products CASCADE;
    """)
    
    # Create products table
    cur.execute("""
        CREATE TABLE products (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            name_lower TEXT NOT NULL,
            price DECIMAL(10,2),
            price_per_unit DECIMAL(10,3),
            unit DECIMAL(10,2),
            image_url TEXT,
            category_name TEXT,
            last_updated TIMESTAMP DEFAULT NOW()
        );
    """)
    
    # Create indexes for search
    cur.execute("CREATE INDEX idx_name_lower ON products(name_lower);")
    cur.execute("CREATE INDEX idx_name_trgm ON products USING gin(name_lower gin_trgm_ops);")
    
    # Create recipes table
    cur.execute("""
        CREATE TABLE recipes (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW(),
            last_made TIMESTAMP,
            local_id TEXT UNIQUE
        );
    """)
    
    # Create recipe_ingredients table
    cur.execute("""
        CREATE TABLE recipe_ingredients (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
            product_id TEXT REFERENCES products(id),
            quantity DECIMAL(10,2),
            unit TEXT,
            notes TEXT,
            UNIQUE(recipe_id, product_id)
        );
    """)
    
    # Create shopping_lists table
    cur.execute("""
        CREATE TABLE shopping_lists (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            created_at TIMESTAMP DEFAULT NOW(),
            completed_at TIMESTAMP,
            local_id TEXT UNIQUE
        );
    """)
    
    # Create shopping_list_items table
    cur.execute("""
        CREATE TABLE shopping_list_items (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            list_id UUID REFERENCES shopping_lists(id) ON DELETE CASCADE,
            product_id TEXT REFERENCES products(id),
            quantity DECIMAL(10,2),
            unit TEXT,
            checked BOOLEAN DEFAULT FALSE,
            added_manually BOOLEAN DEFAULT FALSE,
            custom_name TEXT,
            UNIQUE(list_id, product_id, custom_name)
        );
    """)
    
    conn.commit()
    print("✅ Tables created successfully")

def import_products(conn, json_file='scraping/data/mercadona_products.json'):
    """Import products from JSON file"""
    cur = conn.cursor()
    
    # Load products from JSON
    with open(json_file, 'r', encoding='utf-8') as f:
        products = json.load(f)
    
    print(f"📦 Importing {len(products)} products...")
    
    # Prepare data for bulk insert
    values = []
    for p in products:
        values.append((
            p.get('id'),
            p.get('name'),
            p.get('name', '').lower(),  # name_lower
            p.get('price'),
            p.get('price_per_unit'),
            p.get('unit'),
            p.get('image_url'),
            p.get('category', {}).get('name') if isinstance(p.get('category'), dict) else p.get('category')
        ))
    
    # Bulk insert using execute_values (much faster than individual inserts)
    execute_values(
        cur,
        """
        INSERT INTO products (id, name, name_lower, price, price_per_unit, unit, image_url, category_name)
        VALUES %s
        ON CONFLICT (id) DO UPDATE SET
            name = EXCLUDED.name,
            name_lower = EXCLUDED.name_lower,
            price = EXCLUDED.price,
            price_per_unit = EXCLUDED.price_per_unit,
            unit = EXCLUDED.unit,
            image_url = EXCLUDED.image_url,
            category_name = EXCLUDED.category_name,
            last_updated = NOW()
        """,
        values
    )
    
    conn.commit()
    print(f"✅ {len(products)} products imported successfully")

def create_search_function(conn):
    """Create the Spanish search function"""
    cur = conn.cursor()
    
    cur.execute("""
        CREATE OR REPLACE FUNCTION search_products(search_query TEXT)
        RETURNS TABLE (
            id TEXT,
            name TEXT,
            price DECIMAL,
            image_url TEXT,
            relevance INTEGER
        ) AS $$
        BEGIN
            RETURN QUERY
            WITH search_tokens AS (
                SELECT LOWER(search_query) as query,
                       string_to_array(LOWER(search_query), ' ') as tokens
            )
            SELECT 
                p.id,
                p.name,
                p.price,
                p.image_url,
                CASE
                    -- Exact match
                    WHEN p.name_lower = search_tokens.query THEN 100
                    -- Starts with query
                    WHEN p.name_lower LIKE search_tokens.query || '%' THEN 80
                    -- Contains all tokens in order
                    WHEN p.name_lower LIKE '%' || array_to_string(search_tokens.tokens, '%') || '%' THEN 60
                    -- Contains query as substring
                    WHEN p.name_lower LIKE '%' || search_tokens.query || '%' THEN 40
                    -- Fuzzy match
                    ELSE 20
                END as relevance
            FROM products p, search_tokens
            WHERE 
                p.name_lower LIKE '%' || search_tokens.query || '%'
                OR p.name_lower LIKE '%' || array_to_string(search_tokens.tokens, '%') || '%'
            ORDER BY relevance DESC, p.name
            LIMIT 20;
        END;
        $$ LANGUAGE plpgsql;
    """)
    
    conn.commit()
    print("✅ Search function created")

def test_search(conn):
    """Test Spanish product search"""
    cur = conn.cursor()
    
    test_queries = ['tomate', 'aceite', 'yogur', 'pollo', 'leche']
    
    print("\n🔍 Testing Spanish search:")
    for query in test_queries:
        cur.execute("SELECT * FROM search_products(%s)", (query,))
        results = cur.fetchall()
        print(f"\n'{query}' -> {len(results)} results")
        for i, (id, name, price, image_url, relevance) in enumerate(results[:3]):
            print(f"  {i+1}. {name} - {price}€ (relevance: {relevance})")

def main():
    """Main setup function"""
    print("🚀 Setting up Mercadona database...")
    
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        print("✅ Connected to PostgreSQL")
        
        # Create tables
        create_tables(conn)
        
        # Import products
        import_products(conn)
        
        # Create search function
        create_search_function(conn)
        
        # Test search
        test_search(conn)
        
        # Get statistics
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM products")
        count = cur.fetchone()[0]
        
        cur.execute("SELECT COUNT(DISTINCT category_name) FROM products")
        categories = cur.fetchone()[0]
        
        print(f"\n📊 Database ready!")
        print(f"   - {count} products")
        print(f"   - {categories} categories")
        print(f"\n🎯 Connection info:")
        print(f"   - Host: {DB_CONFIG['host']}")
        print(f"   - Port: {DB_CONFIG['port']}")
        print(f"   - Database: {DB_CONFIG['database']}")
        print(f"   - User: {DB_CONFIG['user']}")
        
        conn.close()
        
    except psycopg2.OperationalError as e:
        print(f"❌ Could not connect to database: {e}")
        print("\nMake sure Docker container is running:")
        print("  docker ps | grep mercadona-db")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()