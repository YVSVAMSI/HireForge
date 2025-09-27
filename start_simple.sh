#!/bin/bash

# Simple startup script for the Skill Gap Platform

echo "🚀 Starting Skill Gap Platform (Simple Mode)..."

# Kill any existing processes
echo "🛑 Stopping any existing processes..."
pkill -f "uvicorn app.main:app" 2>/dev/null
pkill -f "react-scripts" 2>/dev/null
lsof -ti:3000 | xargs kill -9 2>/dev/null
lsof -ti:8000 | xargs kill -9 2>/dev/null

# Wait a moment
sleep 2

# Start backend with minimal dependencies
echo "📦 Starting backend server..."
cd backend

# Prefer Python 3.11 virtual environment
PY_BIN=$(command -v python3.11 || command -v python3)
VENV_DIR="venv311"
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating Python 3.11 virtual environment in $VENV_DIR..."
    "$PY_BIN" -m venv "$VENV_DIR"
fi

# Activate virtual environment
source "$VENV_DIR"/bin/activate

# Install minimal requirements first
echo "Installing core dependencies..."
pip install fastapi uvicorn python-multipart pdfplumber python-docx pydantic aiofiles python-dotenv email-validator

# Try to install ML dependencies (may fail on some systems)
echo "Installing ML dependencies..."
pip install numpy scikit-learn || echo "⚠️  ML dependencies failed - continuing with basic features"
pip install sentence-transformers || echo "⚠️  Sentence transformers failed - continuing with basic features"
pip install rapidfuzz || echo "⚠️  RapidFuzz failed - continuing with basic features"

# Start FastAPI server
echo "Starting FastAPI server on http://localhost:8000"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend
echo "📦 Starting frontend server..."
cd ../frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi

# Start React development server
echo "Starting React development server on http://localhost:3000"
npm start &
FRONTEND_PID=$!

echo ""
echo "✅ Platform started successfully!"
echo ""
echo "🌐 Access the application:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo ""
echo "📚 Features available:"
echo "   • Upload resumes for AI analysis"
echo "   • Advanced skill extraction and ATS scoring"
echo "   • Personalized learning recommendations"
echo "   • Admin analytics and gap analysis"
echo "   • Targeted notification system"
echo ""
echo "🛑 To stop the platform, press Ctrl+C"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping platform..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ Platform stopped."
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for processes
wait
