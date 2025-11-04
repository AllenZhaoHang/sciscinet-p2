# Quick Start Guide

## Prerequisites
- Python 3.8+
- Node.js 16+
- OpenAI API key

## Quick Setup

### Option 1: Automated Setup (Recommended)
```bash
./setup.sh
```

### Option 2: Manual Setup

#### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m data.sample_data
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

#### Frontend
```bash
cd frontend
npm install
cp .env.example .env
# Edit .env if needed (default is http://localhost:8000)
```

## Running the Application

### Terminal 1: Start Backend
```bash
cd backend
source venv/bin/activate
python run_server.py
```
Backend will run on http://localhost:8000

### Terminal 2: Start Frontend
```bash
cd frontend
npm start
```
Frontend will open at http://localhost:3000

## Example Queries

Try these queries in the chat interface:
- "Show me the number of papers by field"
- "Show me the number of papers by year"
- "Show me citations by field"
- "Show me citations by year"

## Using the Jupyter Notebook

```bash
cd notebooks
jupyter notebook analysis_workflow.ipynb
```

Make sure to set your OpenAI API key in the notebook before running.

## Troubleshooting

### Backend Issues
- Ensure OPENAI_API_KEY is set in `backend/.env`
- Check that sample data exists: `backend/data/sample_papers.csv`
- Verify Python dependencies: `pip install -r requirements.txt`

### Frontend Issues
- Ensure backend is running on port 8000
- Check `frontend/.env` has correct API URL
- Clear browser cache if visualization doesn't load

### API Connection Issues
- Verify CORS settings in `backend/main.py`
- Check that both servers are running
- Ensure firewall isn't blocking localhost connections

