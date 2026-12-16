# Contributing

## Setup

The project uses [Poetry](https://python-poetry.org/):

```bash
git clone https://github.com/ahmedelgamal0/fastapi-audit-log
cd fastapi-audit-log
poetry install --all-extras --with docs
```

## Checks

CI runs these on every pull request. Run them before pushing:

```bash
poetry run ruff check .
poetry run ruff format --check .
poetry run mypy .
poetry run pytest
poetry run mkdocs build --strict
```

## Tests and databases

Every backend runs the shared suite in `tests/storage_test_base.py`. SQLAlchemy, SQLModel and Tortoise run on in-memory SQLite and need nothing else. The asyncpg and Beanie suites need PostgreSQL and MongoDB, and are **skipped** when those aren't reachable.

Start both with Docker Compose:

```bash
docker compose up -d postgres mongodb
```

The tests connect to the Compose defaults. Override them if your databases run elsewhere, for example because a local PostgreSQL already uses port 5432:

| Variable | Default |
|---|---|
| `AUDITLOG_TEST_POSTGRES_DSN` | `postgresql://user:pass@localhost:5432/audit_db` |
| `AUDITLOG_TEST_MONGO_DSN` | `mongodb://localhost:27017/?serverSelectionTimeoutMS=2000` |
| `AUDITLOG_REQUIRE_SERVICES` | unset. Set to `1` to fail instead of skip when a database is unreachable, as CI does. |

A new storage backend gets the whole suite by subclassing `StorageTestBase` and providing a `storage` fixture. See `tests/test_sqlalchemy_storage.py`.

## Docs

The site is built with MkDocs Material. Preview it with live reload:

```bash
poetry run mkdocs serve
```

Pushes to `main` that touch `docs/`, `mkdocs.yml`, the package or `README.md` publish the site to GitHub Pages.

## Releasing

1. Bump `version` in `pyproject.toml` in a pull request (`poetry version patch`, `minor` or `major`) and merge it.
2. Tag the merge commit on `main` and push the tag:

    ```bash
    git switch main && git pull
    git tag v0.3.5
    git push origin v0.3.5
    ```

Pushing the tag starts `publish.yml`:

1. It runs the full CI: lint, type check, docs build, and tests on every supported Python with PostgreSQL and MongoDB.
2. It checks that the tag matches the version in `pyproject.toml`, builds, and runs `twine check`.
3. It uploads to PyPI with trusted publishing; no PyPI token is stored in the repository.
4. It creates the GitHub release with notes generated from the merged pull requests. Edit the notes afterwards if needed.

If any step fails, nothing after it runs. A failed CI or a version mismatch means nothing reaches PyPI. Fix the problem, delete the tag (`git push origin :v0.3.5`), and tag again.

!!! warning "Don't rename `publish.yml` or the `release` environment"
    PyPI trusts uploads only from this workflow file in this environment.
