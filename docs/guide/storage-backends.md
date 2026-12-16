# Storage backends

Choose a backend with `orm` and point `dsn` at the database. The DSN prefix is checked when you configure the storage.

| `orm` | Install extra | Databases | DSN prefixes |
|---|---|---|---|
| `sqlalchemy` | `sqlalchemy` | PostgreSQL, MySQL/MariaDB, SQLite | `postgresql+asyncpg://`, `mysql+aiomysql://`, `sqlite+aiosqlite:///` |
| `sqlmodel` | `sqlmodel` | PostgreSQL, MySQL/MariaDB, SQLite | same as `sqlalchemy` |
| `tortoise` | `tortoise` | PostgreSQL, MySQL, SQLite | `postgres://`, `postgresql://`, `mysql://`, `sqlite://` |
| `beanie` | `mongodb` | MongoDB | `mongodb://`, `mongodb+srv://` |
| `asyncpg` | `asyncpg` | PostgreSQL | `postgresql://`, `postgres://` |

All backends store the same fields and support the same queries, and all of them run one shared test suite. In CI, SQLAlchemy, SQLModel and Tortoise run it on SQLite, asyncpg on PostgreSQL, and Beanie on MongoDB.

The audit storage opens its own connections, separate from your app's, even when you use the same ORM. The exception is Tortoise when you pass `tortoise_modules`. The DSN can point at your app's database or at a separate one.

## SQLAlchemy

```python
config = AuditConfig(
    orm="sqlalchemy",
    dsn="postgresql+asyncpg://user:pass@localhost:5432/mydb",
    sqlalchemy_pool_size=10,
)
```

On PostgreSQL, `query_params`, `request_body`, `response_body` and `extra` are `JSONB` columns. On MySQL and SQLite they are text columns holding JSON.

MySQL: `dsn="mysql+aiomysql://user:pass@localhost:3306/mydb"`.

## SQLModel

```python
config = AuditConfig(orm="sqlmodel", dsn="postgresql+asyncpg://user:pass@localhost:5432/mydb")
```

The JSON fields are stored as text on every database. Creating a second SQLModel storage with the same `table_name` in one process fails ([#10](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/10)).

## Tortoise ORM

Requires tortoise-orm 1.0 or later.

```python
config = AuditConfig(
    orm="tortoise",
    dsn="postgres://user:pass@localhost:5432/mydb",
    tortoise_modules={"models": ["myapp.models"]},  # only if your app uses Tortoise too
)
```

Tortoise has one global setup per process, and the audit storage calls `Tortoise.init` itself. If your app also uses Tortoise, pass your model modules in `tortoise_modules` so this one init covers both, instead of calling `Tortoise.init` yourself.

## MongoDB (Beanie)

```python
config = AuditConfig(
    orm="beanie",
    dsn="mongodb://localhost:27017",
    mongodb_database="myapp",
    table_name="audit_logs",  # the collection name
)
```

Indexes are created on `timestamp`, `user_id`, `path`, `status_code`, `action`, `resource_type` and `resource_id`.

## Raw asyncpg

```python
config = AuditConfig(orm="asyncpg", dsn="postgresql://user:pass@localhost:5432/mydb")
```

No ORM: plain SQL through an asyncpg pool. The JSON fields are `JSONB`. The pool's maximum size is `sqlalchemy_pool_size`.

## Alembic

Managing the audit table with Alembic doesn't work yet. The SQLAlchemy model is only built when the storage starts, so `AuditBase.metadata` is empty in `alembic/env.py`. Its index names also change on every start, which would make each autogenerate drop and recreate them. Until this is fixed ([#21](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/21)), let the package create the table (`auto_create_table=True`). Keep it out of autogenerate with an `include_name` hook in `env.py`, so Alembic doesn't propose dropping it:

```python
def include_name(name, type_, parent_names):
    return not (type_ == "table" and name == "audit_logs")


context.configure(..., include_name=include_name)
```
