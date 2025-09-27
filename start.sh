#!/bin/bash

# Room Matcher AI - Startup Script
echo "🏠 Starting Room Matcher AI System..."

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "🔍 Checking prerequisites..."

if ! command_exists python3; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

if ! command_exists npm; then
    echo "❌ Node.js/npm is required but not installed"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd backend
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✅ Backend dependencies installed"
else
    echo "❌ Backend requirements.txt not found"
    exit 1
fi

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found in backend directory"
    echo "Please create a .env file with your API keys:"
    echo "GEMINI_API_KEY=your_gemini_api_key"
    echo "PINECONE_API_KEY=your_pinecone_api_key"
    echo "TAVILY_API_KEY=your_tavily_api_key"
    echo "OPENAI_API_KEY=your_openai_api_key"
fi

cd ..

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd frontend
if [ -f "package.json" ]; then
    npm install
    echo "✅ Frontend dependencies installed"
else
    echo "❌ Frontend package.json not found"
    exit 1
fi

# Check for frontend .env file
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found in frontend directory"
    echo "Creating default .env file..."
    echo "REACT_APP_API_URL=http://localhost:8000/api/v1" > .env
    echo "✅ Default frontend .env created"
fi

cd ..

echo ""
echo "🎉 Setup complete!"
echo ""
echo "To start the system:"
echo "1. Backend: cd backend && python run.py"
echo "2. Frontend: cd frontend && npm start"
echo ""
echo "Or run both in separate terminals:"
echo "Terminal 1: cd backend && python run.py"
echo "Terminal 2: cd frontend && npm start"
echo ""
echo "🌐 URLs:"
echo "Frontend: http://localhost:3000"
echo "Backend API: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
