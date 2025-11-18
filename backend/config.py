"""
Configuration settings for the Mercaplán backend
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://mercadona:mercadona123@localhost:5433/mercadona_db"
)

# API Settings
API_V1_PREFIX = "/api/v1"
PROJECT_NAME = "Mercaplán API"
VERSION = "1.0.0"

# CORS Settings (for development)
# Allow CORS from environment variable or use default list
cors_origins = os.getenv("CORS_ORIGINS", "").split(",") if os.getenv("CORS_ORIGINS") else []
BACKEND_CORS_ORIGINS = cors_origins if cors_origins else [
    "http://localhost:3000",
    "http://localhost:8080", 
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8080",
    "http://localhost:5173",
    "http://192.168.0.18:8080",  # Your local IP
    "http://192.168.0.18:5173",
    "*"  # Allow all origins for local testing - remove in production
]

# Pagination
DEFAULT_LIMIT = 20
MAX_LIMIT = 100