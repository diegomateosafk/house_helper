#!/usr/bin/env python3
"""
Check meal plans in database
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

def check_meal_plans():
    """Check all meal plans in the database"""
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # Get all meal plans with recipe names
        cur.execute("""
            SELECT mp.date, mp.meal_order, r.name, mp.recipe_id, mp.id
            FROM meal_plans mp
            JOIN recipes r ON mp.recipe_id = r.id
            ORDER BY mp.date, mp.meal_order
        """)
        
        results = cur.fetchall()
        
        if results:
            print(f"Found {len(results)} meal plans:\n")
            current_date = None
            for date, order, recipe_name, recipe_id, plan_id in results:
                if date != current_date:
                    print(f"\n{date}:")
                    current_date = date
                print(f"  [{order}] {recipe_name}")
                print(f"      Recipe ID: {recipe_id}")
                print(f"      Plan ID: {plan_id}")
        else:
            print("No meal plans found")
            
        # Check for any constraints
        print("\n" + "="*50)
        print("Checking unique constraints...")
        cur.execute("""
            SELECT date, recipe_id, COUNT(*) as count
            FROM meal_plans
            GROUP BY date, recipe_id
            HAVING COUNT(*) > 1
        """)
        
        duplicates = cur.fetchall()
        if duplicates:
            print("⚠️  Found duplicate date-recipe combinations:")
            for date, recipe_id, count in duplicates:
                print(f"  {date}: Recipe {recipe_id} appears {count} times")
        else:
            print("✅ No duplicate date-recipe combinations")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    check_meal_plans()