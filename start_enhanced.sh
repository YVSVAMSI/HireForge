#!/bin/bash

echo "🚀 Starting Enhanced Skill Gap Platform..."

# Kill any existing processes
echo "🧹 Cleaning up existing processes..."
pkill -f "uvicorn" 2>/dev/null || true
pkill -f "react-scripts" 2>/dev/null || true
lsof -ti:3000 | xargs kill 2>/dev/null || true
lsof -ti:8000 | xargs kill 2>/dev/null || true

# Wait a moment for processes to stop
sleep 2

# Check if MongoDB is running
echo "🔍 Checking MongoDB..."
if ! pgrep -x "mongod" > /dev/null; then
    echo "⚠️  MongoDB is not running. Starting MongoDB..."
    brew services start mongodb-community 2>/dev/null || {
        echo "❌ Failed to start MongoDB. Please install MongoDB first:"
        echo "   brew install mongodb-community"
        echo "   brew services start mongodb-community"
        exit 1
    }
    sleep 3
fi

# Backend setup
echo "🔧 Setting up backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📦 Installing backend dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Start backend in background
echo "🚀 Starting backend server..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 5

# Check if backend is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ Backend failed to start. Check the logs above."
    exit 1
fi

echo "✅ Backend is running on http://localhost:8000"

# Frontend setup
echo "🔧 Setting up frontend..."
cd ../frontend

# Install dependencies
echo "📦 Installing frontend dependencies..."
npm install

# Start frontend
echo "🚀 Starting frontend server..."
npm start &
FRONTEND_PID=$!

# Wait for frontend to start
echo "⏳ Waiting for frontend to start..."
sleep 10

echo ""
echo "🎉 Enhanced Skill Gap Platform is running!"
echo ""
echo "📱 Student Portal: http://localhost:3000"
echo "👨‍💼 Admin Portal: http://localhost:3000/admin"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "🔍 Health Check: http://localhost:8000/health"
echo ""
echo "🔐 Admin Credentials:"
echo "   Email: admin@college.edu"
echo "   Password: admin123"
echo ""
echo "📝 Student Registration:"
echo "   Students can register with any email/password"
echo ""
echo "Press Ctrl+C to stop all services"

# Keep script running
wait
