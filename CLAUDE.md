# auditlog-fastapi

Audit logging for FastAPI: `AuditMiddleware` records one entry per request (who, what, when, result) and a storage backend saves it to the app's database: SQLAlchemy, SQLModel, Tortoise ORM, Beanie (MongoDB) or raw asyncpg. User docs: `docs/` (MkDocs, published to GitHub Pages).

## Commands
```bash
poetry install --all-extras --with docs
poetry run ruff check . && poetry run ruff format --check .
poetry run mypy .                 # strict, package only (tests and examples excluded)
poetry run pytest
poetry run mkdocs build --strict  # docs: broken links or API references fail
```
All five must pass before you push. CI runs them on Python 3.11–3.13, with PostgreSQL and MongoDB for the asyncpg and Beanie tests. Locally those tests skip without the databases. Start them with `docker compose up -d postgres mongodb`, or point `AUDITLOG_TEST_POSTGRES_DSN` / `AUDITLOG_TEST_MONGO_DSN` at your own. In the agent workflows the databases are already running, and `AUDITLOG_REQUIRE_SERVICES=1` makes a skip a failure.

## How it works
- `AuditConfig` → `configure()` picks the backend (`registry.py`, lazy imports) and registers one storage per process. `get_storage()` returns it. `create_audit_lifespan()` starts and stops it.
- `AuditMiddleware` builds an `AuditEntry` before the route runs. It puts the entry in a context variable for `set_audit_*`, resolves the user before and after the route, and saves the entry as a background task after the response.
- Every backend implements `AuditStorage` (`storage/base.py`): `startup`, `shutdown`, `save`, `save_batch`, `get_entries`. `get_entries` returns entries newest first.

## Code rules
- **Never break or slow the request.** A storage failure goes to `on_error` / `on_storage_error`; it never raises into the app or delays the response.
- **Mask before storing.** Anything taken from a request or response body goes through `mask_sensitive_fields` before it reaches an `AuditEntry`. Never weaken masking or log unmasked bodies, even in errors.
- **Every backend behaves the same.** A storage change goes into all five backends, with tests in the shared `tests/storage_test_base.py`. Don't add per-backend tests for behaviour every backend should have.
- **Stable public API:** everything in `auditlog_fastapi.__all__`. `set_audit_action`, `set_audit_resource` and `set_audit_extra` are used by fastapi-permission-management, so their names and signatures don't change without a deprecation period.
- Python 3.11+, full type hints, `mypy --strict` clean. Async for all I/O.
- Backend dependencies are optional extras. Import them inside the backend module, never from the package root, so `import auditlog_fastapi` works with no extras installed.
- Every behaviour change ships with tests and, if user-visible, a docs update in `docs/`. A setting that isn't implemented must say so in the docs.
- Keep runtime dependencies minimal. A new one needs a justification in the PR body.

## Agent workflow (GitHub Actions pipeline, see docs/agent-pipeline.md)
1. **Implementer** (an issue labeled `agent:implement`, or `@claude` in a comment): work on a `claude/` branch and implement only what the issue asks. Run all five checks, then open a PR with `gh pr create` whose body contains `Closes #<issue>`, a summary, and how it was tested.
2. **CI** runs lint, types, docs and tests. If it fails on a `claude/` branch, the **CI fixer** agent pushes a fix, at most 3 attempts. After that a human takes over.
3. **Reviewer** comments on every PR: masking and data exposure, request safety, backend parity, missing tests, and API stability.
4. Address review comments when asked with `@claude` on the PR.
5. **Only humans merge PRs and push release tags.** Agents must never merge, push to `main`, create tags, or edit `.github/workflows/`.
6. Merging to `main` publishes nothing except the docs site. Pushing a `vX.Y.Z` tag publishes to PyPI and creates a GitHub Release.

Commit messages: imperative mood, with a conventional prefix (`feat:`, `fix:`, `test:`, `docs:`, `chore:`, `ci:`). Do not add AI attribution trailers.
