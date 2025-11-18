#!/bin/bash

# Simple deployment script for House Helper
# Usage: ./deploy.sh [production|staging]

set -e

ENV=${1:-production}

echo "🚀 Deploying House Helper ($ENV environment)..."

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Pull latest changes (if using git)
# git pull origin main

echo "📦 Building containers..."
docker-compose -f docker-compose.prod.yml build

echo "🔄 Starting services..."
docker-compose -f docker-compose.prod.yml up -d

echo "⏳ Waiting for database to be ready..."
sleep 5

echo "🗄️ Setting up database..."
docker-compose -f docker-compose.prod.yml exec -T backend python -c "
import sys
sys.path.append('/app')
from database.setup_database import init_database
init_database()
print('✅ Database initialized')
"

echo "📊 Importing products (this may take a few minutes)..."
docker-compose -f docker-compose.prod.yml exec -T backend python -c "
import sys
sys.path.append('/app')
from database.setup_database import import_products
import_products()
print('✅ Products imported')
"

echo "✨ Deployment complete!"
echo ""
echo "📱 Access your app at:"
echo "   http://$(hostname -I | awk '{print $1}')"
echo ""
echo "🔧 Useful commands:"
echo "   docker-compose -f docker-compose.prod.yml logs -f     # View logs"
echo "   docker-compose -f docker-compose.prod.yml restart     # Restart services"
echo "   docker-compose -f docker-compose.prod.yml down        # Stop services"