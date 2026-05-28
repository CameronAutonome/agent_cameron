# Cameron Mission Control

A streamlined agent orchestration system with a built-in dashboard.

## Architecture

- **Single Server**: FastAPI backend serving both the API and the static frontend.
- **Frontend**: Lightweight Vanilla JS + Pico.css dashboard served directly from the backend.
- **Runtime**: Ollama local API.

## Quick Start

### Backend & Dashboard

```bash
cd server
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
# Ensure you have a .env file configured
uvicorn app:app --reload --port 8000
```

Open the dashboard at http://localhost:8000.

## API Endpoints

- `GET /`: The Dashboard
- `GET /api/health`: Health check
- `GET /api/agents`: List all agents
- `GET /api/agents/{agent_id}`: Get agent details
- `PUT /api/agents/{agent_id}`: Update agent instructions
- `POST /api/missions`: Launch a new workflow mission
- `GET /api/runs`: List recent missions
- `GET /api/runs/{run_id}`: Get mission logs and artifacts
- `POST /api/chat`: Interactive chat with agents
