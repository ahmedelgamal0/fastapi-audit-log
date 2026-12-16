# Configuration

Everything about where entries are stored lives in one `AuditConfig`. Request-level options (what to capture, masking, skipping) belong to [`AuditMiddleware`](capturing-requests.md).

```python
from auditlog_fastapi import AuditConfig, create_audit_lifespan

config = AuditConfig(
    orm="sqlalchemy",
    dsn="postgresql+asyncpg://user:pass@localhost:5432/mydb",
    table_name="audit_logs",
)
app = FastAPI(lifespan=create_audit_lifespan(config))
```

## Lifecycle

`create_audit_lifespan(config)` does two things:

1. **Right away**, it calls `configure(config)`. This checks the DSN against the chosen backend and registers the storage. A wrong DSN prefix raises `AuditConfigurationError` here, at import time, not at the first request.
2. **On app startup**, it connects and, with `auto_create_table=True`, creates the table if it is missing. On shutdown it closes the connection pool.

If your app already has its own lifespan, call `configure()` yourself and start and stop the storage inside your lifespan:

```python
from contextlib import asynccontextmanager

from auditlog_fastapi import configure

storage = configure(config)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await storage.startup()
    # ... your own startup ...
    yield
    # ... your own shutdown ...
    await storage.shutdown()
```

There is one configured storage per process. `get_storage()` returns it, from anywhere. Calling `configure()` again with an equal config returns the same storage; a different config raises `AuditAlreadyConfiguredError`.

## Reference

| Field | Default | Description |
|---|---|---|
| `orm` | required | `"sqlalchemy"`, `"sqlmodel"`, `"tortoise"`, `"beanie"` or `"asyncpg"`. |
| `dsn` | required | Connection string. Its prefix must match the backend; see [Storage backends](storage-backends.md). |
| `table_name` | `"audit_logs"` | Table name, or the collection name for MongoDB. |
| `auto_create_table` | `True` | Create the table on startup if it doesn't exist. Existing tables are never changed. |
| `on_storage_error` | `None` | `callable(exc, entry)` called when saving an entry fails. See [Storage failures](capturing-requests.md#storage-failures). |
| `sqlalchemy_pool_size` | `10` | Connection pool size (SQLAlchemy and SQLModel, not SQLite). asyncpg uses it as the pool's maximum size. |
| `sqlalchemy_max_overflow` | `20` | Extra connections above the pool size (SQLAlchemy and SQLModel, not SQLite). |
| `sqlalchemy_pool_timeout` | `30` | Seconds to wait for a free connection (SQLAlchemy and SQLModel, not SQLite). |
| `sqlalchemy_echo` | `False` | Log every SQL statement (SQLAlchemy and SQLModel). |
| `tortoise_modules` | `None` | Your own Tortoise model modules, so one `Tortoise.init` covers your models and the audit model. See [Tortoise ORM](storage-backends.md#tortoise-orm). |
| `mongodb_database` | `"audit"` | Database name for the Beanie backend. |

### Fields that are not wired up yet

These fields exist on `AuditConfig` but nothing reads them in the current release. Setting them has no effect:

| Field | Status |
|---|---|
| `mask_fields` | Pass `mask_fields` to `AuditMiddleware` instead; see [Masking](capturing-requests.md#masking-sensitive-fields). Tracked in [#11](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/11). |
| `batch_size`, `batch_flush_interval` | Every entry is saved on its own. Batched writes are tracked in [#12](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/12). |
| `expose_metadata` | Has no effect. See [Alembic](storage-backends.md#alembic). |
