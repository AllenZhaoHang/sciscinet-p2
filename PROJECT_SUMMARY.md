# Project 2: LLM and AI Agent - Project Summary

## Overview
This project implements a multi-agent LLM framework for analyzing and visualizing SciSciNet data using LangGraph and Vega-Lite.

## Implementation Details

### T1: Data Sampling ✓
- Created `backend/data/sample_data.py` to generate sample data simulating university-specific papers
- Generates 2000 papers across 12 fields from 2010-2024
- Simulates real SciSciNet structure with papers, fields, citations, years, and institutions
- Data is saved to CSV for easy access

### T2: Multi-Agent LLM Framework ✓
Implemented using **LangGraph** with three specialized agents:

1. **DataFilterAgent** (`backend/agents/data_filter_agent.py`)
   - Filters data based on user queries
   - Extracts filtering parameters using LLM
   - Supports filtering by year, field, and citation count

2. **DataAnalysisAgent** (`backend/agents/data_analysis_agent.py`)
   - Performs statistical analysis on filtered data
   - Uses LLM to determine analysis type from queries
   - Supports: count by field/year, citations by field/year, average citations

3. **VisualizationAgent** (`backend/agents/visualization_agent.py`)
   - Generates Vega-Lite specifications
   - Creates interactive charts with hover and filtering
   - Supports bar and line charts

4. **MultiAgentOrchestrator** (`backend/agents/orchestrator.py`)
   - Coordinates all agents using LangGraph
   - Implements workflow: Filter → Analyze → Visualize → Format Response

### Output: Web-Based Chatbot ✓

#### Backend (FastAPI)
- RESTful API with `/api/chat` endpoint
- Processes queries through multi-agent pipeline
- Returns analysis results and Vega-Lite specifications
- CORS enabled for frontend integration

#### Frontend (React)
- Interactive chat interface with message history
- Real-time Vega-Lite dashboard for visualizations
- Responsive design with modern UI
- Example queries for quick start

#### Alternative: Jupyter Notebook ✓
- `notebooks/analysis_workflow.ipynb` demonstrates the workflow
- Shows agent orchestration and visualization
- Interactive query interface

### Interaction Example ✓
**User Query**: "Show me the number of papers by field"

**System Response**:
1. DataFilterAgent filters the dataset
2. DataAnalysisAgent performs count_by_field analysis
3. VisualizationAgent generates Vega-Lite bar chart spec
4. Frontend renders interactive chart with:
   - Hover tooltips
   - Filtering capabilities
   - Responsive design

## Technology Stack

### Backend
- **LangGraph**: Multi-agent orchestration
- **LangChain**: LLM framework integration
- **FastAPI**: REST API framework
- **Pandas**: Data processing
- **OpenAI GPT-4**: LLM for query understanding

### Frontend
- **React**: UI framework
- **Vega-Lite**: Interactive visualizations
- **Axios**: API communication
- **CSS**: Styling

## Project Structure
```
sciscinet-p2/
├── backend/
│   ├── agents/          # Multi-agent system
│   ├── data/            # Data generation and sampling
│   ├── main.py          # FastAPI application
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/  # Chat and Dashboard components
│   │   └── App.js       # Main application
│   └── package.json
├── notebooks/           # Jupyter notebook workflow
└── README.md           # Documentation
```

## Key Features

1. **Intelligent Query Understanding**: LLM interprets natural language queries
2. **Automated Analysis**: Multi-agent system handles entire pipeline
3. **Interactive Visualizations**: Vega-Lite charts with hover and filtering
4. **Extensible Design**: Easy to add new analysis types and agents
5. **Production Ready**: Error handling, logging, and documentation

## Usage

### Quick Start
1. Set up environment: `./setup.sh`
2. Start backend: `cd backend && python run_server.py`
3. Start frontend: `cd frontend && npm start`
4. Open browser: http://localhost:3000

### Example Queries
- "Show me the number of papers by field"
- "Show me the number of papers by year"
- "Show me citations by field"
- "Show me citations by year"

## Requirements Met

✅ **T1**: Created sample data from SciSciNet (university-specific papers)  
✅ **T2**: Built multi-agent LLM framework using LangGraph  
✅ **Output**: Web-based chatbot with chat interface and Vega-Lite dashboards  
✅ **Alternative**: Jupyter notebook demonstrating workflow  
✅ **Interaction**: System responds to queries with interactive Vega-Lite visualizations  

## Future Enhancements

- Connect to actual SciSciNet database
- Add more analysis types (trends, correlations, etc.)
- Support for more complex queries
- User authentication and query history
- Export visualizations as images/PDFs
- Multi-language support

