#!/bin/bash

# Development startup script
# Runs both Python backend and Next.js frontend

echo "🚀 Starting Headshots Application (Gemini + Imagen Backend)"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Python backend is configured
if [ ! -f "backend/.env" ]; then
    echo "⚠️  backend/.env not found!"
    echo "   Please copy backend/.env.example to backend/.env and configure it"
    exit 1
fi

# Check if frontend is configured
if [ ! -f ".env.local" ]; then
    echo "⚠️  .env.local not found!"
    echo "   Please copy .env.local.example to .env.local and configure it"
    exit 1
fi

# Start Python backend in background
echo -e "${BLUE}Starting Python backend...${NC}"
cd backend
source venv/bin/activate 2>/dev/null || python -m venv venv && source venv/bin/activate
pip install -q -r requirements.txt
python main.py &
BACKEND_PID=$!
cd ..

# Wait for backend to be ready
echo "Waiting for backend to start..."
sleep 3

# Start Next.js frontend
echo -e "${BLUE}Starting Next.js frontend...${NC}"
npm run dev &
FRONTEND_PID=$!

echo ""
echo -e "${GREEN}✓ Application started!${NC}"
echo ""
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both services"

# Handle Ctrl+C
trap "echo 'Stopping services...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT

# Wait for both processes
wait
