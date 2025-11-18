"""
House Helper Backend API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import config

# Create FastAPI app
app = FastAPI(
    title=config.PROJECT_NAME,
    version=config.VERSION,
    openapi_url=f"{config.API_V1_PREFIX}/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": config.VERSION
    }

# Root endpoint
@app.get("/")
def root():
    """Root endpoint"""
    return {
        "name": config.PROJECT_NAME,
        "version": config.VERSION,
        "docs": "/docs",
        "health": "/health"
    }

# API v1 root
@app.get(f"{config.API_V1_PREFIX}")
def api_root():
    """API v1 root"""
    return {
        "version": "1.0",
        "endpoints": {
            "products": f"{config.API_V1_PREFIX}/products",
            "recipes": f"{config.API_V1_PREFIX}/recipes",
            "shopping_lists": f"{config.API_V1_PREFIX}/shopping-lists",
            "meal_plans": f"{config.API_V1_PREFIX}/meal-plans"
        }
    }

# Import and include routers
from api import products, recipes, shopping_lists, meal_plans, household
app.include_router(household.router, prefix=f"{config.API_V1_PREFIX}/household", tags=["household"])
app.include_router(products.router, prefix=f"{config.API_V1_PREFIX}/products", tags=["products"])
app.include_router(recipes.router, prefix=f"{config.API_V1_PREFIX}/recipes", tags=["recipes"])
app.include_router(shopping_lists.router, prefix=f"{config.API_V1_PREFIX}/shopping-lists", tags=["shopping-lists"])
app.include_router(meal_plans.router, prefix=f"{config.API_V1_PREFIX}/meal-plans", tags=["meal-plans"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)