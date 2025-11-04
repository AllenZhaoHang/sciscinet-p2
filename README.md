# SciSciNet Analysis Chatbot

A multi-agent LLM framework for analyzing and visualizing SciSciNet data using LangGraph and Vega-Lite.
Demo: https://youtu.be/CWR5U11io48
## Project Overview

This project implements a web-based chatbot that uses multiple AI agents to:
- Filter and preprocess scientific publication data
- Perform statistical analysis
- Generate interactive visualizations using Vega-Lite

## Architecture

### Backend
- **Framework**: FastAPI
- **Multi-Agent System**: LangGraph (LangChain)
- **LLM**: OpenAI GPT-4
- **Data Processing**: Pandas

### Frontend
- **Framework**: React
- **Visualization**: Vega-Lite
- **Styling**: CSS

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- OpenAI API key

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

5. Generate sample data:
```bash
python -m data.sample_data
```

6. Run the backend server:
```bash
python main.py
```

The API will be available at http://localhost:8000

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The frontend will be available at http://localhost:3000

## Usage

1. Open the web application in your browser
2. Type a question in the chat interface, such as:
   - "Show me the number of papers by field"
   - "Show me the number of papers by year"
   - "Show me citations by field"
   - "Show me citations by year"
3. The system will process your query through the multi-agent pipeline
4. Interactive visualizations will appear in the dashboard

## Multi-Agent Workflow

The system uses LangGraph to coordinate three specialized agents:

1. **Data Filter Agent**: Extracts filtering parameters from queries and filters the dataset
2. **Data Analysis Agent**: Determines analysis type and performs statistical computations
3. **Visualization Agent**: Generates Vega-Lite specifications for interactive charts

## Data

The project includes a sample data generator that creates mock data simulating SciSciNet publications. In production, this would connect to the actual SciSciNet database.

To customize the sample data:
```python
# Edit backend/data/sample_data.py
df = generate_sample_data(
    num_papers=2000,
    university_name="Your University"
)
```

## API Documentation

Once the backend is running, visit:
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## Project Structure

```
sciscinet-p2/
├── backend/
│   ├── agents/
│   │   ├── data_filter_agent.py
│   │   ├── data_analysis_agent.py
│   │   ├── visualization_agent.py
│   │   └── orchestrator.py
│   ├── data/
│   │   └── sample_data.py
│   ├── main.py
│   ├── config.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.js
│   │   │   └── Dashboard.js
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
└── README.md
```

## Technologies

- **LangGraph**: Multi-agent orchestration
- **LangChain**: LLM framework
- **FastAPI**: Backend API
- **React**: Frontend framework
- **Vega-Lite**: Interactive visualizations
- **Pandas**: Data processing

## License

This project is for educational purposes.

## References

- [SciSciNet Dataset](https://www.nature.com/articles/s41597-023-02198-9)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Vega-Lite Documentation](https://vega.github.io/vega-lite/)

