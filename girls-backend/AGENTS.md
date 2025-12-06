# Repository Guidelines

## Project Structure & Module Organization
- Application code: `application/` — FastAPI layers (`routers.py`), domain models (`models.py`), Pydantic schemas (`schemas.py`), services (`services.py`), DB setup (`database.py`), config (`config.py`).
- Entry point: `main.py` — creates the FastAPI app, mounts `resources/photos` at `/photos`, registers routers, and runs with Uvicorn.
- Data & assets: `resources/` — SQLite DB (`escort.db`), seed JSON (`init_data/*.json`), and images (`photos/`).
- Scripts: `install.sh` (setup venv, install deps), `start.sh` (run app).
- Environment: `.env`, `.env.example`. Docs live in `docs/`.

## Build, Test, and Development Commands
- Setup: `bash install.sh` — creates `venv`, installs `requirements.txt`, copies `.env` if missing.
- Run (dev): `bash start.sh` or `python3 main.py` — reads `SERVER_HOST` and `SERVER_PORT` from `.env`.
- Alternate run: `uvicorn main:app --reload --host 127.0.0.1 --port 8080`.
- DB reset (on schema changes): `rm resources/escort.db` then restart.

## Coding Style & Naming Conventions
- Python, PEP 8, 4‑space indentation; aim for clear, concise functions.
- Naming: snake_case for functions/vars, PascalCase for classes (SQLAlchemy/Pydantic), UPPER_CASE for enums/constants and env keys.
- Type hints: required for public functions, service interfaces, and schemas.
- Imports grouped: stdlib, third‑party, local. No wildcard imports.
- Linters/formatters not enforced in repo; if available, prefer `black` and `isort` locally before PRs.

## Testing Guidelines
- Framework: prefer `pytest`.
- Location & naming: `tests/test_*.py` mirroring module names.
- Coverage: include unit tests for services and schema validation; isolate DB tests (use a temp SQLite file/engine).
- Run: `pytest -q` (if added to the project).

## Commit & Pull Request Guidelines
- Commits: short, imperative, scoped (e.g., `add girls list route`, `fix service slug`).
- PRs include: concise description, linked issues, API changes (paths/params), sample curl, screenshots if UI‑adjacent, and migration notes (e.g., “delete resources/escort.db”).
- Verify: app starts (`start.sh`/`python3 main.py`), key endpoints respond, and no accidental changes to `resources/escort.db` or `.env`.

## Security & Configuration Tips
- Do not commit `.env` or `resources/escort.db`. For new config, update `.env.example`.
- Default DB: `sqlite:///./resources/escort.db` for local dev; keep images free of PII.

## Agent‑Specific Instructions
- Keep changes minimal and focused; follow this guide for all edits.
- Reflect repo conventions (routing in `routers.py`, business logic in `services.py`). Avoid broad refactors without discussion.

