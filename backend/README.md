# SciSciNet Analysis Backend

Backend API for the SciSciNet Analysis Chatbot using LangGraph multi-agent framework.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. Generate sample data:
```bash
python -m data.sample_data
```

4. Run the server:
```bash
python main.py
```

Or using uvicorn:
```bash
uvicorn main:app --reload --port 8000
```

## API Endpoints

- `GET /` - Health check
- `GET /health` - Health status
- `POST /api/chat` - Send a query and get analysis results
- `GET /api/data/summary` - Get dataset summary

## Architecture

The system uses LangGraph to orchestrate three agents:

1. **DataFilterAgent**: Filters data based on user queries
2. **DataAnalysisAgent**: Performs statistical analysis
3. **VisualizationAgent**: Generates Vega-Lite visualization specifications

