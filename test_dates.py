#!/usr/bin/env python3
"""
Test date handling in the API
"""

import requests
from datetime import date, timedelta

API_URL = "http://localhost:8000/api/v1"

# Get current week
today = date.today()
days_since_monday = today.weekday()
week_start = today - timedelta(days=days_since_monday)

print(f"Today: {today}")
print(f"Week start (Monday): {week_start}")
print()

# Get recipes
response = requests.get(f"{API_URL}/recipes/")
data = response.json()
recipes = data.get('recipes', [])
print(f"Found {len(recipes)} recipes")

if recipes:
    recipe = recipes[0]
    print(f"Testing with recipe: {recipe['name']} (ID: {recipe['id']})")
    print()
    
    # Try to add recipe to each day of the week
    for i in range(7):
        test_date = week_start + timedelta(days=i)
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        print(f"Adding to {day_names[i]} ({test_date}):")
        
        payload = {
            "date": str(test_date),
            "recipe_id": recipe['id']
        }
        
        response = requests.post(f"{API_URL}/meal-plans/", json=payload)
        
        if response.status_code == 201:
            print(f"  ✅ Success")
        else:
            error = response.json()
            print(f"  ❌ Failed: {error.get('detail', 'Unknown error')}")
    
    print("\nChecking week meal plans:")
    response = requests.get(f"{API_URL}/meal-plans/week?week_start={week_start}")
    week_data = response.json()
    print(f"Week has {len(week_data['meal_plans'])} meal plans")
    
    # Group by date
    by_date = {}
    for plan in week_data['meal_plans']:
        date = plan['date']
        if date not in by_date:
            by_date[date] = []
        by_date[date].append(plan['recipe']['name'])
    
    for date in sorted(by_date.keys()):
        print(f"  {date}: {', '.join(by_date[date])}")