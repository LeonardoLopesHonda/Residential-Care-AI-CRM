# Residential Care CRM AI Layer

AI workflow layer for elderly residential care facilities. Supports resident intake processing, clinical note summarization, care plan compliance review, family-facing communication, incident classification, regulatory notification routing, field validation, human escalation, and structured audit trails.

## Project Overview

This project demonstrates a production-oriented AI layer architecture without building a full CRM. All LLM calls flow through a shared harness on the FastAPI backend; the Next.js frontend never contacts the LLM provider directly.

**Capabilities:**
- Multi-agent resident intake swarm (medical, compliance, family communication)
- Persisted incident reporting workflow with multi-step validation across API calls
- Reusable LLM harness with schema validation, retries, timeouts, and fallbacks
- SQLite persistence for workflows, audit events, and intake results
- Demo endpoints for failure and resilience scenarios

## Architecture Diagram

```text
Next.js Frontend (localhost:3000)
  ├── Resident Intake
  ├── Incident Reporting (multi-step)
  ├── Audit Trail Viewer
  └── Assessment Demos
        ↓ HTTP/JSON
FastAPI Backend (localhost:8000)
  ├── API Routers (intake, incidents, demos, audit, health)
  ├── LLM Harness (validation, retry, timeout, fallback, redacted logging)
  ├── Services Layer (intake, incident business logic + persistence)
  ├── Workflows (thin orchestration wrappers)
  ├── Agent Swarm
  │     ├── Orchestrator Agent
  │     ├── Medical History Agent
  │     ├── Regulatory Compliance Agent
  │     └── Family Communication Agent
  ├── Mock LLM Client / Anthropic Client
  └── SQLite Database (care_crm.db)
        ↓
Anthropic API (or Mock LLM when USE_MOCK_LLM=true)
```

```mermaid
flowchart TB
  FE[Next.js Frontend] --> API[FastAPI Backend]
  API --> H[LLM Harness]
  H --> M[Mock LLM Client]
  H --> A[Anthropic Client]
  API --> IO[Intake Orchestrator]
  IO --> MA[Medical Agent]
  IO --> CA[Compliance Agent]
  IO --> FA[Family Agent]
  MA --> H
  CA --> H
  FA --> H
  API --> IS[Incident Service]
  IS --> H
  IS --> DB[(SQLite)]
  API --> AS[Audit Events]
  AS --> DB
```

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Backend | Python 3.11+, FastAPI, Pydantic, Anthropic SDK, SQLAlchemy, Uvicorn, structlog |
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Database | SQLite |
| Testing | pytest, pytest-asyncio |

## Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

Optional: set `NEXT_PUBLIC_API_BASE=http://localhost:8000` in `frontend/.env.local` if the API runs elsewhere.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Anthropic API key (required when `USE_MOCK_LLM=false`) | — |
| `ANTHROPIC_MODEL` | Model identifier | `claude-3-5-sonnet-latest` |
| `USE_MOCK_LLM` | Use mock client instead of Anthropic | `true` |
| `DATABASE_URL` | SQLite connection string | `sqlite:///./care_crm.db` |
| `FRONTEND_ORIGIN` | CORS allowed origin | `http://localhost:3000` |
| `REQUEST_TIMEOUT_SECONDS` | Per-task LLM timeout | `15` |
| `MAX_LLM_RETRIES` | Max retry attempts for transient errors | `3` |
| `INCIDENT_MAX_ITERATIONS` | Max validation attempts per incident workflow | `3` |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/api/intake/run` | Run resident intake workflow (persisted) |
| POST | `/api/incidents/workflows` | Start incident workflow (classification + validation pass 1) |
| PATCH | `/api/incidents/workflows/{id}` | Update incident data and run next validation pass |
| GET | `/api/incidents/workflows/{id}` | Get workflow state |
| POST | `/api/demos/rate-limit` | Simulated 429 retry demo |
| POST | `/api/demos/intake-subagent-failure` | Compliance agent failure demo |
| POST | `/api/demos/incident-loop-guard` | Validation loop guard demo |
| GET | `/api/audit` | List recent audit events |

## LLM Harness Design

All agents call the shared `LLMHarness` — never the LLM client directly.

**Flow:** `Agent → LLM Harness → LLM Client (Mock or Anthropic)`

**Responsibilities:**
1. **Input validation** — Pydantic models validated before any LLM call; invalid input returns a controlled error without calling the LLM.
2. **Output validation** — LLM response parsed as JSON and validated against the expected schema; on failure, returns agent-provided fallback output.
3. **Retry logic** — Retries transient errors (429, 5xx, timeouts) with exponential backoff (1s, 2s, 4s) plus jitter. Does not retry validation errors, bad API keys, or permission errors.
4. **Timeout** — Configurable per task; on timeout, returns fallback and logs the event.
5. **Fallback** — Every agent defines a structured fallback response.
6. **Redacted logging** — structlog logs task name, request ID, agent name, retry count, latency, status, and fallback usage with sensitive fields redacted.

## Resident Intake Agent Swarm Design

The orchestrator runs three sub-agents concurrently via `asyncio.gather(..., return_exceptions=True)`:

| Agent | Role |
|-------|------|
| Medical History Agent | Summarize clinical history, extract risk flags and care considerations |
| Regulatory Compliance Agent | Review care plan against simplified state rules *(assessment uses mocked rules — production would require validated legal/regulatory sources)* |
| Family Communication Agent | Draft plain-language welcome summary and next steps |

If any sub-agent fails, the orchestrator continues and flags the failed section in `incomplete`. Status becomes `completed_with_warnings`. Results are persisted to SQLite.

## Incident Workflow Design

The incident workflow is **persisted and multi-step** — each validation pass is a separate API call with updated form data.

1. **Start** (`POST /api/incidents/workflows`) — Classify incident via LLM, select regulatory route, run validation pass 1
2. **Continue** (`PATCH /api/incidents/workflows/{id}`) — Staff updates missing fields, next validation pass runs
3. **Loop** — Up to `INCIDENT_MAX_ITERATIONS` (default 3) validation passes total
4. **Complete** — All required fields present → `status: completed`
5. **Escalate** — Still incomplete after max iterations → `status: human_review_required`
6. **Audit** — Every step stored in `incident_audit_steps` and global audit events

Required fields depend on the regulatory route selected after classification (e.g. falls require witness statement).

## Failure Demo Instructions

Use the frontend **Assessment Demos** page at http://localhost:3000/demos, or call the API directly.

### Rate Limit Demo
```bash
curl -X POST http://localhost:8000/api/demos/rate-limit
```
First LLM call simulates 429; harness retries with backoff and succeeds. Watch backend terminal for redacted structlog output.

### Sub-Agent Failure Demo
```bash
curl -X POST http://localhost:8000/api/demos/intake-subagent-failure
```
Medical and family agents succeed; compliance agent fails; response has `incomplete: ["compliance_review"]`.

### Loop Guard Demo
```bash
curl -X POST http://localhost:8000/api/demos/incident-loop-guard
```
Starts incident workflow with missing witness statement, runs 3 validation passes, escalates to human review.

## Testing Instructions

```bash
cd backend
source venv/bin/activate
pytest -v
```

Tests cover:
- LLM harness (validation, retry, timeout, fallback, redaction)
- Resident intake workflow (full success, partial failure, schema)
- Incident workflow (multi-call iteration, escalation, audit trail)

## Security Notes

**Implemented for assessment:**
- API key stored in backend `.env` only (never exposed to frontend)
- Sensitive field redaction in logs
- Pydantic input validation on all API endpoints
- CORS restricted to configured frontend origin
- `.env` in `.gitignore`

**Production improvements:**
- JWT authentication and role-based access control
- Database encryption and tenant isolation
- Append-only audit logs with encryption
- API rate limiting and secrets manager
- Key rotation, monitoring, and alerting

Audit events and workflow state are stored in SQLite for this assessment. In production, I would use an append-only database table or centralized logging system with encryption and role-based access control.

## Known Limitations

- Compliance rules are simplified/mocked, not legally validated
- No authentication or multi-tenant isolation
- Mock LLM used by default for offline development and testing
- SQLite is suitable for assessment scope; production would use a managed database

## Repository Structure

```text
residential-care-ai-crm/
  backend/app/
    agents/           # LLM agents (medical, compliance, family, orchestrator)
    core/             # Config, logging, redaction, audit helpers
    db/               # SQLAlchemy models and database setup
    harness/          # LLM harness and clients
    models/           # Pydantic request/response schemas
    routers/          # FastAPI route handlers
    services/         # Business logic + persistence (intake, incident)
    workflows/        # Thin workflow wrappers
    tests/
  frontend/
    app/              # Next.js pages (intake, incidents, audit, demos)
    components/
    lib/
  README.md
```

## Presentation Video Link

I recorded a walkthrough explaining this project - [watch on Youtube](https://youtu.be/WRTQZQPw2Oo).

© 2026 Leonardo Lopes Honda