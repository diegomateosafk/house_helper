#!/bin/bash

# Start House Helper for local network access
# Your family can access it using your computer's IP address

echo "🏠 Starting House Helper for local network..."

# Get local IP address
LOCAL_IP=$(ipconfig getifaddr en0 || ipconfig getifaddr en1)
if [ -z "$LOCAL_IP" ]; then
    LOCAL_IP="localhost"
fi

echo "📱 Your local IP: $LOCAL_IP"
echo ""

# Setup Python environment with uv
if [ ! -d ".venv" ]; then
    echo "🔧 Creating Python virtual environment with uv..."
    uv venv
fi

echo "🐍 Activating virtual environment..."
source .venv/bin/activate

# Install/sync backend dependencies with uv
echo "📦 Syncing dependencies with uv..."
cd backend
if [ -f "pyproject.toml" ]; then
    uv sync
elif [ -f "requirements.txt" ]; then
    uv pip install -r requirements.txt
fi
cd ..

# Start PostgreSQL if not running
if ! docker ps | grep -q mercadona-db; then
    echo "🗄️ Starting database..."
    docker start mercadona-db || docker run -d \
        --name mercadona-db \
        -e POSTGRES_USER=mercadona \
        -e POSTGRES_PASSWORD=mercadona123 \
        -e POSTGRES_DB=mercadona_db \
        -p 5433:5432 \
        postgres:15-alpine
    sleep 3
fi

# Start backend
echo "🚀 Starting backend server..."
cd backend

# Kill any existing backend process
pkill -f "uvicorn main:app" 2>/dev/null
pkill -f "python.*main:app" 2>/dev/null

# Start backend with network access enabled
CORS_ORIGINS="http://localhost:5173,http://$LOCAL_IP:5173,http://localhost:8080,http://$LOCAL_IP:8080,http://localhost,http://$LOCAL_IP" \
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 5

# Check if backend is running
if ! curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "❌ Backend failed to start. Check the logs above for errors."
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

cd ..

# Start frontend
echo "🎨 Starting frontend server..."
cd frontend

# Create a simple Python HTTP server for frontend
python -m http.server 8080 --bind 0.0.0.0 &
FRONTEND_PID=$!

cd ..

echo ""
echo "✅ House Helper is running!"
echo ""
echo "📱 Access from your computer:"
echo "   http://localhost:8080"
echo ""
echo "📱 Access from other devices on your network:"
echo "   http://$LOCAL_IP:8080"
echo ""
echo "👨‍👩‍👧‍👦 Share this link with your family!"
echo ""
echo "Press Ctrl+C to stop all services..."

# Wait and handle shutdown
trap "echo '🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; deactivate; exit" INT TERM

wait