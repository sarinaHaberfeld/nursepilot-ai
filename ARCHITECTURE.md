# Architecture Notes

NursePilot is a deliberately compact monolith for a reproducible portfolio demo. A FastAPI application serves a static responsive client and JSON REST API. SQLite persists seeded fictional residents, observations, tasks, and audit events.

## Data flow
1. Browser requests dashboard resources from `/api`.
2. API reads normalized demo tables.
3. Trend endpoint groups observations by resident and category, then applies explicit repeated-pattern rules.
4. Handover endpoint combines staff-entered shift notes with open tasks into a structured operational summary.
5. Task mutations and handover generation append audit events.

## Production evolution
Introduce PostgreSQL and Alembic migrations; identity provider/OIDC and server-side RBAC; facility-level tenant scoping on every query; background job processing; monitored model gateway with schema validation and grounded source attribution; integration tests; rate limiting; encrypted backups; and deployment observability. Keep model output advisory and require authorized human approval for consequential workflow actions.
