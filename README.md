# NursePilot AI — Nursing Home Operations Command Center

A full-stack portfolio demonstration for senior-care operations. NursePilot brings resident observation trends, shift handovers, task coordination, staffing visibility, and an audit trail into one responsive workspace.

> **Demo safety notice:** All seeded residents and observations are fictional. This is an operational workflow prototype, not a medical device, clinical decision-support system, or production care record. It does not diagnose, prescribe, or replace qualified staff judgment. Do not enter real resident information or PHI. No HIPAA-compliance claim is made.

## Product highlights

- **Resident trend signals:** deterministic pattern detection surfaces repeated observation categories for human review, with source notes and timestamps.
- **Shift handover assistant:** turns free-text shift notes and open tasks into a structured handover summary. The included provider is deterministic and works without an API key.
- **Task board:** create tasks, assign teams and priorities, and update status. Actions are recorded in the audit log.
- **Staffing planner:** visualizes planned versus assigned positions across three illustrative shifts.
- **Resident directory:** searchable synthetic profiles across three units.
- **Audit activity:** records task creation, status changes, and handover generation.
- **Responsive UI:** polished desktop and mobile layouts.

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs. The SQLite demo database is created and seeded automatically on first launch.

## Tests

```bash
pytest -q
```

## Architecture

```mermaid
flowchart LR
  U[Care team / manager] --> UI[Responsive web UI]
  UI --> API[FastAPI REST API]
  API --> DB[(SQLite demo database)]
  API --> SIG[Deterministic trend engine]
  API --> HO[Handover summarizer]
  API --> AUD[Audit events]
  SIG --> UI
  HO --> UI
```

- `app/main.py` — API routes, validation, SQLite persistence, seeded demo data, trend rules, handover generation.
- `app/static/` — frontend HTML, CSS, and JavaScript.
- `tests/` — API smoke and workflow tests.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health and demo-mode status |
| GET | `/api/residents` | Resident directory |
| GET | `/api/observations` | Recorded synthetic observations |
| GET | `/api/insights` | Repeated-pattern review signals |
| GET | `/api/tasks` | Operational task list |
| POST | `/api/tasks` | Create task |
| PATCH | `/api/tasks/{id}` | Update task status |
| POST | `/api/handover` | Generate structured shift handover |
| GET | `/api/audit` | Recent audit events |

## Important engineering boundaries

- The current trend engine uses transparent deterministic rules, not a trained predictive model. Signals are prompts for human review, not clinical risk scores.
- The handover generator is a local deterministic demo provider, not a live LLM integration. This keeps the app runnable without credentials and avoids pretending a mock is an AI model.
- This portfolio build is not production-ready. Before real-world use it would need authentication, authorization/RBAC, tenant isolation, encryption, secure deployment, robust audit controls, backup/retention policy, clinical governance and validation, privacy/security assessment, and vendor/legal review. It must not process real PHI as-is.
- Staffing numbers and resident records are illustrative.

## GitHub upload checklist

Upload the project folder contents, including `.gitignore` and `.env.example`. Do not upload `.env`, `*.db`, `.venv`, `__pycache__`, or real credentials. `.env.example` contains no secrets.
