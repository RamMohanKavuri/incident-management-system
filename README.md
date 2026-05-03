# Incident Management System

## Architecture
- Backend: FastAPI + Python (Async)
- PostgreSQL/TimescaleDB: WorkItems + RCA
- MongoDB: Raw Signals Data Lake
- Redis: Hot-path Dashboard Cache
- Frontend: React + Vite

## Setup
docker compose up --build

## Backpressure Handling
asyncio.Queue with put_nowait() — drops signals when full instead of crashing.
4 async worker tasks drain the queue concurrently.

## Design Patterns
- State Pattern: OPEN → INVESTIGATING → RESOLVED → CLOSED
- Strategy Pattern: P0/P1/P2 alerts per component type

## API Endpoints
- POST /ingest/signal
- GET  /api/incidents/
- GET  /api/incidents/{id}
- PATCH /api/incidents/{id}/transition
- POST /api/incidents/{id}/rca
- GET  /health



## Architecture Diagram



                     ┌─────────────────────────────────────┐
                     │         SIGNAL PRODUCERS            │
                     │  (APIs, MCP, RDBMS, Cache, Queues)  │
                     └──────────────┬──────────────────────┘
                                    │ HTTP POST /ingest/signal
                                    ▼
                     ┌─────────────────────────────────────┐
                     │         RATE LIMITER                │
                     │     (Token Bucket 12,000/sec)       │
                     └──────────────┬──────────────────────┘
                                    │
                                    ▼
                     ┌─────────────────────────────────────┐
                     │      IN-MEMORY BUFFER               │
                     │   (asyncio.Queue maxsize=50,000)    │
                     │   Backpressure: drops if full       │
                     └──────────────┬──────────────────────┘
                                    │
                     ┌──────────────▼──────────────────────┐
                     │       4 ASYNC WORKERS               │
                     │  ┌─────────────────────────────┐    │
                     │  │  Debouncer (100 signals/10s)│    │
                     │  │  → Only 1 WorkItem created  │    │
                     │  └─────────────────────────────┘    │
                     │  ┌─────────────────────────────┐    │
                     │  │  Alert Strategy Pattern     │    │
                     │  │  P0=RDBMS P1=API P2=Cache   │    │
                     │  └─────────────────────────────┘    │
                     └──────┬──────────┬───────────┬───────┘
                            │          │           │
                ┌───────────▼─┐  ┌─────▼──────┐  ┌▼──────────────┐
                │  PostgreSQL │  │  MongoDB   │  │     Redis     │
                │ TimescaleDB │  │            │  │               │
                │             │  │            │  │               │
                │ • WorkItems │  │ • Raw      │  │ • Dashboard   │
                │ • RCA       │  │   Signals  │  │   State Cache │
                │ • MTTR      │  │ • Audit    │  │ • Hot Path    │
                │             │  │   Log      │  │               │
                │ Transactiona│  │ Data Lake  │  │ Real-time     │
                └───────────┬─┘  └─────┬──────┘  └┬──────────────┘
                            │          │           │
                            └──────────▼───────────┘
                                       │
                     ┌─────────────────▼───────────────────┐
                     │         FASTAPI BACKEND              │
                     │                                      │
                     │  GET  /api/incidents/                │
                     │  GET  /api/incidents/{id}            │
                     │  PATCH /api/incidents/{id}/transition│
                     │  POST /api/incidents/{id}/rca        │
                     │  GET  /health                        │
                     │                                      │
                     │  State Machine Pattern:              │
                     │  OPEN→INVESTIGATING→RESOLVED→CLOSED  │
                     └─────────────────┬───────────────────┘
                                       │
                     ┌─────────────────▼───────────────────┐
                     │         REACT FRONTEND              │
                     │                                     │
                     │  • Live Feed (polls every 3s)       │
                     │  • Incident Detail + Raw Signals    │
                     │  • RCA Form + MTTR Calculation      │
                     └─────────────────────────────────────┘

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend | Python + FastAPI | Async API server |
| Buffer | asyncio.Queue | Backpressure handling |
| Source of Truth | PostgreSQL + TimescaleDB | WorkItems + RCA (transactional) |
| Data Lake | MongoDB | Raw signals audit log |
| Cache | Redis | Real-time dashboard state |
| Frontend | React + Vite | Incident dashboard UI |
| Container | Docker Compose | One-command setup |

## Setup Instructions

### Prerequisites
- Docker Desktop
- Python 3.11+
- Node.js 20+

### Run the System
```bash
# Clone the repository
git clone <repo-url>
cd ims

# Start all 5 servers
docker compose up --build

# Open dashboard
http://localhost:3000

# Check health
http://localhost:8000/health
```

### Run Simulation
```bash
cd scripts
python simulate_failure.py
```

### Run Tests
```bash
cd backend
python -m pytest tests/ -v
```

## Backpressure Handling

The system uses `asyncio.Queue(maxsize=50,000)` as an in-memory buffer:

- **Ingestion** calls `put_nowait()` — never blocks, never crashes
- **If buffer is full** — signal is dropped with HTTP 503 response
- **4 async workers** drain the queue concurrently into PostgreSQL + MongoDB
- **Redis** serves all dashboard reads without hitting PostgreSQL
- **Metrics** printed every 5 seconds show throughput and buffer depth

## Design Patterns

### State Pattern — Incident Lifecycle

OPEN → INVESTIGATING → RESOLVED → CLOSED
↑
Requires complete
RCA (enforced by
ResolvedState.validate())

### Strategy Pattern — Alert Routing

RDBMS  → P0CriticalAlert → PagerDuty
API    → P1HighAlert     → Slack
MCP    → P1HighAlert     → Slack
CACHE  → P2MediumAlert   → Email
QUEUE  → P2MediumAlert   → Email
NOSQL  → P2MediumAlert   → Email

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /ingest/signal | Ingest raw signal (rate limited) |
| GET | /api/incidents/ | List active incidents (Redis cache first) |
| GET | /api/incidents/{id} | Get incident + raw signals from MongoDB |
| PATCH | /api/incidents/{id}/transition | Advance state machine |
| POST | /api/incidents/{id}/rca | Submit RCA (calculates MTTR) |
| GET | /health | Health check for all DBs |

## Debouncing Logic

If 100 signals arrive for the same `component_id` within 10 seconds:
- Only **1 WorkItem** is created in PostgreSQL
- All 100 signals are stored in MongoDB linked to that WorkItem
- Signal count is updated in real-time on the dashboard

## MTTR Calculation

MTTR (minutes) = (end_time - start_time).total_seconds() / 60
Automatically calculated when RCA is submitted.
