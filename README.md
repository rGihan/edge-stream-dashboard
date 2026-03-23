# Edge Stream Dashboard

A local, containerized demo pipeline for simulated edge events:

- `generator` produces event batches (Kinesis)
- `consumer` reads events and writes analytics rows (DynamoDB)
- `backend` serves REST + WebSocket data (FastAPI)
- `frontend` renders a live object-count graph
- `localstack` emulates AWS services locally

## Tech Stack

- Docker Compose
- LocalStack (`kinesis`, `dynamodb`)
- Python (`boto3`, `fastapi`, `uvicorn`)
- Static frontend (HTML + Canvas + WebSocket)

## Project Structure

- `docker-compose.yml` — service orchestration
- `generator/` — simulated event producer
- `consumer/` — stream consumer + analytics writer
- `backend/` — FastAPI API + WebSocket server
- `frontend/src/` — dashboard UI and Dockerfile
- `localstack-data/` — persisted LocalStack state

## Architecture

```mermaid
flowchart LR
   G[generator] -->|PutRecords| K[(Kinesis events)]
   K -->|GetRecords| C[consumer]
   C -->|PutItem| D[(DynamoDB analytics)]
   D -->|Scan| B[backend FastAPI]
   B -->|GET /data| F[frontend]
   B -->|WS /ws| F
   L[localstack] --- K
   L --- D
```

## Prerequisites

- Docker Desktop (or Docker Engine + Compose v2)
- Port `3000`, `4566`, and `8000` available

## Quick Start

From the repo root:

```bash
docker compose up --build -d
```

Check containers:

```bash
docker compose ps
```

Open the dashboard:

- http://localhost:3000

## Services & Ports

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`
- Backend WebSocket: `ws://localhost:8000/ws`
- LocalStack edge endpoint: `http://localhost:4566`

## API

### `GET /data`
Returns DynamoDB analytics rows as JSON items (latest available records).

### `WS /ws`
Pushes updated analytics snapshots continuously for live dashboard rendering.

## Common Commands

Start/rebuild:

```bash
docker compose up --build -d
```

View logs:

```bash
docker compose logs -f backend consumer generator frontend localstack
```

Restart one service:

```bash
docker compose up --build -d backend
```

Stop everything:

```bash
docker compose down
```

Stop and remove LocalStack state (fresh run):

```bash
docker compose down -v
rm -rf localstack-data/*
```

## Troubleshooting

### Dashboard is blank

1. Verify all services are running:
   ```bash
   docker compose ps
   ```
2. Check backend has WebSocket connections:
   ```bash
   docker compose logs --tail=100 backend
   ```
3. Verify data exists:
   ```bash
   curl http://localhost:8000/data
   ```
4. Hard refresh browser (`Cmd+Shift+R` on macOS).

### Backend has no data

- Confirm `generator` and `consumer` are running:
  ```bash
  docker compose logs --tail=100 generator consumer
  ```

### Rebuild after code changes

```bash
docker compose up --build -d
```

## Notes

- This project is designed for local development and learning.
- LocalStack warnings in logs are expected unless they indicate hard failures.
