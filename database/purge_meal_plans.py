#!/usr/bin/env python3
"""
Purge all meal plans from the database
"""

import psycopg2
from psycopg2 import sql

# Database connection parameters
DB_CONFIG = {
    'host': 'localhost',
    'port': 5433,
    'database': 'house_helper',
    'user': 'admin',
    'password': 'localdev123'
}

def purge_meal_plans():
    """Delete all meal plans from the database"""
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # Count existing meal plans
        cur.execute("SELECT COUNT(*) FROM meal_plans")
        count = cur.fetchone()[0]
        print(f"Found {count} meal plans in database")
        
        if count > 0:
            # Delete all meal plans
            cur.execute("DELETE FROM meal_plans")
            conn.commit()
            print(f"✅ Deleted {count} meal plans")
        else:
            print("No meal plans to delete")
        
        # Show current state
        cur.execute("""
            SELECT date, COUNT(*) as recipes_count 
            FROM meal_plans 
            GROUP BY date 
            ORDER BY date
        """)
        results = cur.fetchall()
        
        if results:
            print("\nRemaining meal plans by date:")
            for date, count in results:
                print(f"  {date}: {count} recipes")
        else:
            print("✅ Database is clean - no meal plans")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    purge_meal_plans()