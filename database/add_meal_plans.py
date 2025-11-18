#!/usr/bin/env python3
"""
Add meal_plans table to the database
"""

import psycopg2
import sys

# Database connection settings
DB_CONFIG = {
    'host': 'localhost',
    'port': 5433,
    'database': 'house_helper',
    'user': 'admin',
    'password': 'localdev123'
}

def add_meal_plans_table(conn):
    """Add meal_plans table"""
    cur = conn.cursor()
    
    # Create meal_plans table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS meal_plans (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            date DATE NOT NULL,
            recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
            meal_order INTEGER DEFAULT 0,  -- 0, 1, 2 for ordering within a day
            created_at TIMESTAMP DEFAULT NOW(),
            
            UNIQUE(date, recipe_id)  -- Prevent duplicate recipe on same day
        );
    """)
    
    # Create indexes
    cur.execute("CREATE INDEX IF NOT EXISTS idx_meal_plans_date ON meal_plans(date);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_meal_plans_recipe ON meal_plans(recipe_id);")
    
    conn.commit()
    print("✅ meal_plans table created successfully")

def main():
    """Main setup function"""
    print("🚀 Adding meal_plans table...")
    
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        print("✅ Connected to PostgreSQL")
        
        # Add table
        add_meal_plans_table(conn)
        
        # Get statistics
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM meal_plans")
        count = cur.fetchone()[0]
        
        print(f"\n📊 Table ready!")
        print(f"   - {count} meal plans")
        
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