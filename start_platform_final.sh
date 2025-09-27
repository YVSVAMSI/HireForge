#!/bin/bash

echo "🚀 Starting Enhanced Skill Gap Platform with MongoDB..."
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Kill any existing processes
print_status "Cleaning up existing processes..."
pkill -f "uvicorn" 2>/dev/null || true
pkill -f "react-scripts" 2>/dev/null || true
lsof -ti:3000 | xargs kill 2>/dev/null || true
lsof -ti:8000 | xargs kill 2>/dev/null || true
sleep 2

# Check if MongoDB is running
print_status "Checking MongoDB..."
if ! pgrep -x "mongod" > /dev/null; then
    print_warning "MongoDB is not running. Starting MongoDB..."
    if command -v brew &> /dev/null; then
        brew services start mongodb-community 2>/dev/null || {
            print_error "Failed to start MongoDB with brew. Please install MongoDB:"
            echo "   brew install mongodb-community"
            echo "   brew services start mongodb-community"
            exit 1
        }
    else
        print_error "Homebrew not found. Please install MongoDB manually:"
        echo "   https://docs.mongodb.com/manual/installation/"
        exit 1
    fi
    sleep 3
fi

print_success "MongoDB is running"

# Backend setup
print_status "Setting up backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_status "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
print_status "Installing backend dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Start backend in background
print_status "Starting backend server..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
print_status "Waiting for backend to start..."
sleep 8

# Check if backend is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    print_error "Backend failed to start. Check the logs above."
    exit 1
fi

print_success "Backend is running on http://localhost:8000"

# Seed the database
print_status "Seeding database with sample data..."
curl -X POST http://localhost:8000/seed > /dev/null 2>&1
print_success "Database seeded with sample data"

# Frontend setup
print_status "Setting up frontend..."
cd ../frontend

# Install dependencies
print_status "Installing frontend dependencies..."
npm install

# Start frontend
print_status "Starting frontend server..."
npm start &
FRONTEND_PID=$!

# Wait for frontend to start
print_status "Waiting for frontend to start..."
sleep 15

echo ""
echo "🎉 Enhanced Skill Gap Platform is running!"
echo "=========================================="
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
echo "👨‍🎓 Sample Student Credentials:"
echo "   Email: john.doe@student.edu"
echo "   Password: password123"
echo ""
echo "   Email: jane.smith@student.edu"
echo "   Password: password123"
echo ""
echo "   Email: mike.johnson@student.edu"
echo "   Password: password123"
echo ""
echo "📊 Pre-populated Data:"
echo "   ✅ 5 Companies"
echo "   ✅ 5 Job Profiles"
echo "   ✅ 1 Admin User"
echo "   ✅ 3 Sample Students"
echo ""
echo "🎨 Features:"
echo "   ✅ Professional UI with Tailwind CSS"
echo "   ✅ JWT Authentication"
echo "   ✅ MongoDB Integration"
echo "   ✅ Skill Gap Analysis"
echo "   ✅ Advanced Analytics"
echo "   ✅ Job Comparison"
echo ""
echo "Press Ctrl+C to stop all services"

# Keep script running and handle cleanup on exit
trap 'echo ""; print_status "Stopping services..."; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; print_success "Services stopped"; exit 0' INT

wait
