# auditlog-fastapi

**Audit logging for FastAPI: one middleware records who called which endpoint, when, with what result, and stores it in your own database.**

```python
from fastapi import FastAPI

from auditlog_fastapi import AuditConfig, AuditMiddleware, create_audit_lifespan, set_audit_action

config = AuditConfig(orm="sqlalchemy", dsn="sqlite+aiosqlite:///./audit.db")

app = FastAPI(lifespan=create_audit_lifespan(config))  # 1. connect storage on startup
app.add_middleware(AuditMiddleware, log_request_body=True)  # 2. record every request


@app.delete("/orders/{order_id}")
async def cancel_order(order_id: str) -> dict[str, str]:
    set_audit_action("order.cancel")  # 3. optionally say what the request meant
    return {"status": "cancelled"}
```

```bash
pip install "auditlog-fastapi[sqlalchemy]"
```

Continue with [Getting started](getting-started.md) for a complete app.

## Features

<div class="grid cards" markdown>

- **Your database, your ORM**

    SQLAlchemy, SQLModel, Tortoise ORM, Beanie (MongoDB) or raw asyncpg, on PostgreSQL, MySQL, SQLite or MongoDB. See [Storage backends](guide/storage-backends.md).

- **Who, what, when, result**

    Method, path, query, status, duration, client IP and user agent, plus the user from your auth. See [Capturing requests](guide/capturing-requests.md).

- **Sensitive fields masked**

    `password`, `token`, `api_key` and similar fields in request bodies are replaced before storage, even when nested. See [Masking](guide/capturing-requests.md#masking-sensitive-fields).

- **Business meaning**

    Tag an entry with an action, a resource and extra data from inside the route. See [Enriching entries](guide/enriching-entries.md).

- **Doesn't slow responses**

    The entry is saved after the response is sent, and a storage failure never fails the request.

- **Query API**

    Filter by user, action, method, path or status, with pagination, from code or a ready-made route. See [Reading audit logs](guide/reading-logs.md).

</div>

Requires Python 3.11+.
