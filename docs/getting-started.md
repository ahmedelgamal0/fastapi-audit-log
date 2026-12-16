# Getting started

## Install

Pick the extra for the backend you use:

```bash
pip install "auditlog-fastapi[sqlalchemy]"   # SQLAlchemy 2 (async): PostgreSQL, MySQL, SQLite
pip install "auditlog-fastapi[sqlmodel]"     # SQLModel
pip install "auditlog-fastapi[tortoise]"     # Tortoise ORM 1.x
pip install "auditlog-fastapi[mongodb]"      # MongoDB through Beanie
pip install "auditlog-fastapi[asyncpg]"      # raw asyncpg, PostgreSQL only
pip install "auditlog-fastapi[all]"          # everything
```

The SQL extras include the async drivers (`asyncpg`, `aiomysql`, `aiosqlite`). Python 3.11+.

## A complete app

Save this as `main.py`, then run `pip install "auditlog-fastapi[sqlalchemy]" uvicorn` and `uvicorn main:app`.

```python
from fastapi import FastAPI, Request

from auditlog_fastapi import (
    AuditConfig,
    AuditMiddleware,
    create_audit_lifespan,
    get_storage,
    set_audit_action,
    set_audit_resource,
)

config = AuditConfig(
    orm="sqlalchemy",
    dsn="sqlite+aiosqlite:///./audit.db",
)

app = FastAPI(lifespan=create_audit_lifespan(config))
app.add_middleware(
    AuditMiddleware,
    log_request_body=True,  # bodies are masked before they are stored
    skip_paths=["/health"],
)


@app.middleware("http")
async def fake_auth(request: Request, call_next):
    # Stand-in for your real authentication. The audit middleware reads
    # request.state.user (among other places) to fill user_id and username.
    request.state.user = {"user_id": "42", "username": "alice"}
    return await call_next(request)


@app.post("/login")
async def login(data: dict) -> dict[str, str]:
    return {"status": "ok"}  # the stored body shows "password": "***REDACTED***"


@app.put("/items/{item_id}")
async def update_item(item_id: str) -> dict[str, str]:
    set_audit_action("item.update")
    set_audit_resource("item", item_id)
    return {"id": item_id}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}  # skipped: not audited


@app.get("/my-activity")
async def my_activity() -> list[dict]:
    entries = await get_storage().get_entries(user_id="42", limit=20)
    return [e.model_dump(mode="json") for e in entries]
```

Then try it:

```bash
curl -X POST localhost:8000/login -H 'content-type: application/json' \
     -d '{"username": "alice", "password": "hunter2"}'
curl -X PUT localhost:8000/items/7
curl localhost:8000/my-activity
```

`/my-activity` lists both requests, newest first. The `PUT` entry has `action: "item.update"`, `resource_type: "item"` and `resource_id: "7"`. The login entry's body has the password masked.

!!! note "Middleware order"
    Starlette runs the middleware added **last** first. In this app `fake_auth` is added after
    `AuditMiddleware`, so it runs first and the user is already known. If your auth runs inside
    a route dependency instead, that works too: the user is read again after the route returns.

## Next steps

- See what is recorded and how to [mask fields and skip paths](guide/capturing-requests.md).
- Tag entries with [actions and resources](guide/enriching-entries.md).
- [Read and filter](guide/reading-logs.md) the logs.
- Use [PostgreSQL, MySQL or MongoDB](guide/storage-backends.md).
