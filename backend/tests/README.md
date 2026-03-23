# Backend test suite

This folder contains:
- `test_unit_services.py`: unit tests for core service logic
- `test_integration_flows.py`: API/integration flow tests
- `conftest.py`: PostgreSQL-backed fixtures and per-test cleanup

Run from `backend/`:

```bash
pytest -q
```

Tests expect PostgreSQL reachable via `TEST_DATABASE_URL` (defaults to local Docker Postgres).
For deterministic async flows in tests, set `CELERY_TASK_ALWAYS_EAGER=true`.
