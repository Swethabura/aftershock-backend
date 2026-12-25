# AFTERSHOCK — Flood Intelligence & Disaster Response Platform

AFTERSHOCK is a disaster simulation and intelligence platform built to model urban flooding, identify high-risk zones, track flood incidents, and generate AI-assisted situation analysis.

The project uses a simulated Hyderabad environment with geographic data, synthetic rainfall, and flood propagation across selected city wards.

## Features

- **Geospatial city mapping:** Hyderabad ward boundaries using PostgreSQL, PostGIS, and GeoAlchemy2.
- **Flood simulation:** Rainfall-driven water-depth calculations across multiple city zones.
- **Simulation lifecycle:** Background worker processes simulations at configurable intervals, with persistent state and automatic completion.
- **Flood intelligence:** Risk classification, zone ranking, and overall risk distribution.
- **Incident detection:** Automatically creates, updates, and resolves flood incidents based on changing risk levels.
- **Infrastructure data:** Hospitals, shelters, and simulated road connections.
- **Weather integration:** Open-Meteo API integration for hourly rainfall forecasts.
- **AI-assisted analysis:** Local Ollama models generate structured flood summaries using verified backend data.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL, PostGIS |
| ORM | SQLAlchemy (Async) |
| Migrations | Alembic |
| Validation | Pydantic |
| HTTP Client | HTTPX |
| AI | Ollama, Llama 3.2 1B |
| Embeddings | Nomic Embed Text (installed for future RAG development) |
| Geospatial | GeoAlchemy2, Shapely |
| Containerization | Docker, Docker Compose |

## Architecture

```text
                 AFTERSHOCK
                      |
             FastAPI Application
                      |
       +--------------+--------------+
       |              |              |
  Simulation      Intelligence     AI Analysis
    Engine           Engine          Service
       |              |              |
       +--------------+--------------+
                      |
              PostgreSQL + PostGIS
                      |
              Simulation Worker
                      |
                Ollama Local LLM
```

## Core Simulation Workflow

1. Create a simulation through the API.
2. The background worker identifies running simulations.
3. Synthetic rainfall is generated for each zone.
4. Flood depth is calculated using previous water depth, rainfall, runoff coefficient, and drainage capacity.
5. Flood assessments and zone states are persisted in PostgreSQL.
6. Risk levels are classified as LOW, MODERATE, HIGH, or CRITICAL.
7. Incident detection creates or updates incidents for HIGH and CRITICAL zones.
8. The simulation completes after four timesteps.

The default timestep interval is 15 minutes. It can be configured when creating a simulation.

## AI Integration

AFTERSHOCK integrates a locally running Ollama model for structured flood analysis.

The AI service:

- Receives verified flood intelligence from the backend.
- Generates structured findings and data limitations.
- Uses Pydantic schemas for output validation.
- Returns AI-generated commentary separately from verified simulation data.

Python remains responsible for flood calculations, risk classifications, and priority-zone selection. The LLM does not determine authoritative flood risk.

## API Endpoints

The main API routes include:

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Health check |
| `GET /api/zones` | Retrieve city zones |
| `GET /api/hospitals` | Retrieve hospitals |
| `GET /api/shelters` | Retrieve shelters |
| `GET /api/roads` | Retrieve simulated roads |
| `GET /api/map` | Retrieve map data |
| `POST /api/simulations` | Create a simulation |
| `GET /api/simulations` | List simulations |
| `GET /api/simulations/{id}` | Retrieve simulation details |
| `GET /api/intelligence/flood` | Retrieve flood intelligence |
| `GET /api/incidents` | Retrieve latest simulation incidents |
| `GET /api/weather/rainfall` | Retrieve hourly rainfall forecast |
| `GET /api/ai/flood-summary` | Generate AI flood analysis |

Interactive API documentation is available at:

`http://localhost:8000/docs`

## Local Setup

### Prerequisites

- Python 3.11+
- Docker Desktop
- Ollama

### 1. Clone the repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd aftershock_backend
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Configure your PostgreSQL connection and application settings, including:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5433

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:1b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

Add the remaining database credentials and application settings required by `app/core/config.py`.

### 5. Start PostgreSQL with PostGIS

```powershell
docker compose up -d
```

### 6. Apply database migrations

```powershell
alembic upgrade head
```

### 7. Install Ollama models

```powershell
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

Ensure the Ollama service is running.

### 8. Start the FastAPI application

```powershell
uvicorn app.main:app --reload
```

### 9. Start the simulation worker

Open another terminal, activate the virtual environment, and run:

```powershell
python -m scripts.run_simulation_worker
```

The API and simulation worker run as separate processes.

## Simulation Assumptions and Limitations

This project is an experimental disaster simulation and decision-support prototype.

- Rainfall values and zone-specific hydrological parameters are synthetic.
- The selected wards represent a limited simulation area.
- Hospital and shelter records are demonstration infrastructure data.
- Road connections are synthetic links and do not represent validated navigable road networks.
- Flood calculations use simplified runoff and drainage assumptions.
- Open-Meteo forecast data is provided separately and is not used as the core synthetic simulation input.
- AI-generated analysis is supplementary and must not be treated as authoritative emergency guidance.

The system is not a validated operational flood forecasting or emergency response system.

## Future Enhancements

- Automated rainfall ingestion and simulation triggering.
- Retrieval-Augmented Generation (RAG) using emergency response documents.
- Vector search and embedding-based retrieval.
- AI-assisted response planning and resource allocation.
- Real-time dashboard updates using WebSockets.
- Interactive geospatial frontend using Next.js and MapLibre.
- Human approval workflows for simulated response actions.

## Project Status

**Version 1 — Backend Core Completed**

Implemented simulation lifecycle, geospatial infrastructure, flood intelligence, incident detection, weather integration, and structured local LLM analysis.