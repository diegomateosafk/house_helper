#!/usr/bin/env python3
"""
Add household support to the database
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import uuid
import random
import string
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database connection
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://mercadona:mercadona123@localhost:5433/mercadona_db"
)

def generate_household_code():
    """Generate a unique 8-character household code like K7X9-M2P4"""
    chars = string.ascii_uppercase + string.digits
    part1 = ''.join(random.choices(chars, k=4))
    part2 = ''.join(random.choices(chars, k=4))
    return f"{part1}-{part2}"

def add_household_support():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # 1. Create households table
        print("Creating households table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS households (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                code VARCHAR(20) UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # 2. Add household_id to existing tables
        tables_to_update = ['recipes', 'shopping_lists', 'meal_plans']
        
        for table in tables_to_update:
            print(f"Adding household_id to {table}...")
            
            # Check if column already exists
            cur.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name=%s AND column_name='household_id'
            """, (table,))
            
            if not cur.fetchone():
                cur.execute(f"""
                    ALTER TABLE {table}
                    ADD COLUMN household_id UUID;
                """)
        
        # 3. Create a default household for existing data
        print("Creating default household...")
        default_household_id = str(uuid.uuid4())
        default_code = generate_household_code()
        
        # Check if we already have a default household
        cur.execute("SELECT id, code FROM households LIMIT 1")
        existing = cur.fetchone()
        
        if existing:
            default_household_id = str(existing['id'])
            default_code = existing['code']
            print(f"Using existing household: {default_code}")
        else:
            cur.execute("""
                INSERT INTO households (id, code)
                VALUES (%s, %s)
            """, (default_household_id, default_code))
            print(f"Created default household: {default_code}")
        
        # 4. Update existing data to use default household
        for table in tables_to_update:
            print(f"Updating {table} with default household...")
            cur.execute(f"""
                UPDATE {table}
                SET household_id = %s
                WHERE household_id IS NULL
            """, (default_household_id,))
            
            # Get count of updated rows
            print(f"  Updated {cur.rowcount} rows in {table}")
        
        # 5. Add foreign key constraints (after data is updated)
        for table in tables_to_update:
            print(f"Adding foreign key constraint to {table}...")
            
            # Check if constraint already exists
            constraint_name = f"fk_{table}_household"
            cur.execute("""
                SELECT constraint_name 
                FROM information_schema.table_constraints 
                WHERE table_name=%s AND constraint_name=%s
            """, (table, constraint_name))
            
            if not cur.fetchone():
                cur.execute(f"""
                    ALTER TABLE {table}
                    ADD CONSTRAINT {constraint_name}
                    FOREIGN KEY (household_id) REFERENCES households(id);
                """)
        
        # 6. Create indexes for better query performance
        for table in tables_to_update:
            index_name = f"idx_{table}_household_id"
            print(f"Creating index {index_name}...")
            cur.execute(f"""
                CREATE INDEX IF NOT EXISTS {index_name}
                ON {table}(household_id);
            """)
        
        conn.commit()
        print("\n✅ Household support added successfully!")
        print(f"📝 Default household code: {default_code}")
        print("\nYou can use this code to access existing data from any device.")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    add_household_support()