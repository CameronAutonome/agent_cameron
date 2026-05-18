# Local Agent Dashboard MVP

This repo now includes a local dashboard + Python orchestrator MVP.

## Stack

- Frontend: Vite + React (`dashboard/`)
- Backend: FastAPI (`server/`)
- Runtime: Ollama local API

## Quick start

### 1) Backend

```bash
cd server
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app:app --reload --port 8000
```

### 2) Frontend

```bash
cd dashboard
npm install
copy .env.example .env
npm run dev
```

Open the dashboard at http://localhost:5173.

## Implemented API

- `GET /api/health`
- `GET /api/agents`
- `GET /api/agents/{agent_id}`
- `PUT /api/agents/{agent_id}`
- `POST /api/missions`
- `GET /api/runs`
- `GET /api/runs/{run_id}`

## Implemented workflow

- `nostra_oracle`
  - Generates Nostra variants
  - Runs Oracle review/refinement
  - Saves artifacts under `runs/{run_id}/`
