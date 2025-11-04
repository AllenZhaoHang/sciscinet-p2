#!/bin/bash

echo "Setting up SciSciNet Analysis Chatbot..."

# Backend setup
echo "Setting up backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Generate sample data
echo "Generating sample data..."
python -m data.sample_data

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
    echo "DATABASE_URL=sqlite:///./sciscinet_sample.db" >> .env
    echo "Please edit .env and add your OpenAI API key"
fi

cd ..

# Frontend setup
echo "Setting up frontend..."
cd frontend
npm install

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    echo "REACT_APP_API_URL=http://localhost:8000" > .env
fi

cd ..

echo "Setup complete!"
echo ""
echo "To run the application:"
echo "1. Backend: cd backend && source venv/bin/activate && python run_server.py"
echo "2. Frontend: cd frontend && npm start"
echo ""
echo "Make sure to set your OPENAI_API_KEY in backend/.env"

