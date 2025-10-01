# Text Processing Agents

A simple demonstration of Agents running as separate Apps (A2A) using Ollama for text processing tasks.

## Overview

This project demonstrates agent-to-agent communication through HTTP APIs, where specialized agents work together to process text:

- **Agent 1 (Summarizer)**: Takes long text and creates concise summaries
- **Agent 2 (Sentiment Analyzer)**: Analyzes text sentiment and provides confidence levels
- **Demo Client**: Orchestrates communication between agents

## Architecture

```
Text Input → Summarizer Agent → Sentiment Analyzer → Final Results
     ↓              ↓                    ↓
[Port 8001]    [Port 8002]        [Combined Output]
```

## Features

- **Microservice Architecture**: Each agent runs as independent FastAPI service
- **Natural Language Processing**: Uses Ollama for intelligent text analysis
- **Error Handling**: Graceful fallbacks when AI processing fails
- **Health Checks**: Built-in monitoring endpoints
- **Async Processing**: Non-blocking HTTP communication

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start Ollama and pull a model:
```bash
ollama serve
ollama pull mistral
```

3. Start the agents:
```bash
python start_agents.py
```

4. Run the demo:
```bash
python demo.py
```

## Usage

### Starting Agents

The `start_agents.py` script launches both agents:

- **Summarizer Agent**: http://localhost:8001
- **Sentiment Analyzer Agent**: http://localhost:8002

### API Endpoints

#### Summarizer Agent (Port 8001)

- `POST /summarize` - Summarize text
- `GET /health` - Health check

#### Sentiment Analyzer Agent (Port 8002)

- `POST /analyze` - Analyze sentiment
- `GET /health` - Health check

### Example API Calls

```python
import httpx

# Summarize text
response = await httpx.post("http://localhost:8001/summarize", 
    json={"text": "Your long text here", "max_length": 100})

# Analyze sentiment
response = await httpx.post("http://localhost:8002/analyze",
    json={"text": "This is great!"})
```

## Demo Flow

1. **Input**: Long text about AI and technology
2. **Step 1**: Summarizer Agent creates concise summary
3. **Step 2**: Sentiment Analyzer processes the summary
4. **Output**: Combined results with sentiment analysis

## Error Handling

- **Ollama Unavailable**: Falls back to keyword-based sentiment analysis
- **Network Issues**: Graceful error messages and retry logic
- **Invalid Input**: Proper validation and error responses

## Development

### Adding New Agents

1. Create new agent file following the pattern
2. Add to `start_agents.py`
3. Update demo client to include new agent

### Customizing Models

Change the model in each agent's `__init__` method:

```python
self.model = "llama2"  # or any Ollama model
```

## Requirements

- Python 3.8+
- Ollama with Mistral model
- FastAPI and related dependencies

## Files

- `agent1_summarizer.py`: Text summarization service
- `agent2_sentiment.py`: Sentiment analysis service  
- `demo.py`: Client that orchestrates both agents
- `start_agents.py`: Script to launch all services
- `requirements.txt`: Python dependencies
- `README.md`: This documentation
