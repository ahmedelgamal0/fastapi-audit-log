# Capturing requests

`AuditMiddleware` creates one audit entry per request.

```python
from auditlog_fastapi import AuditMiddleware

app.add_middleware(
    AuditMiddleware,
    log_request_body=True,
    skip_paths=["/health", "/metrics"],
    skip_path_prefixes=["/static"],
    skip_methods=["OPTIONS"],
)
```

## What is recorded

| Field | Source |
|---|---|
| `id` | A new UUID. |
| `timestamp` | When the request reached the middleware (UTC). |
| `method`, `path`, `query_params` | From the request URL. |
| `status_code` | The response status. `None` if the route raised an unhandled exception ([#15](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/15)). |
| `duration_ms` | Time spent in the rest of the app, in milliseconds. |
| `ip_address` | `request.client.host`. Behind a proxy this is the proxy's address unless the server trusts forwarded headers (for example `uvicorn --proxy-headers --forwarded-allow-ips=...`). |
| `user_agent` | The `User-Agent` header. |
| `user_id`, `username` | From your auth; see [The user](#the-user). |
| `request_body` | Only with `log_request_body=True`; see [Request bodies](#request-bodies). |
| `error` | The exception message when the route raised an unhandled exception. The exception is re-raised as usual. |
| `action`, `resource_type`, `resource_id`, `extra` | Set by your code; see [Enriching entries](enriching-entries.md). |

The entry is saved **after the response has been sent**, as a background task. Saving never delays or fails the response.

## Middleware options

| Option | Default | Description |
|---|---|---|
| `skip_paths` | `[]` | Exact paths not to audit. |
| `skip_path_prefixes` | `[]` | Path prefixes not to audit. |
| `skip_methods` | `[]` | HTTP methods not to audit. |
| `log_request_body` | `False` | Store the request body. |
| `max_body_size` | `10000` | Larger bodies are stored as `"<Truncated: N bytes>"` instead of their content. |
| `mask_fields` | the default list | Field names to mask; see [Masking](#masking-sensitive-fields). |
| `get_user` | `None` | `async def get_user(request) -> dict` returning `user_id` and/or `username`. |
| `on_error` | `None` | `callable(exc, entry)` called when saving fails. Takes priority over `AuditConfig.on_storage_error`. |
| `storage` | the configured storage | Use a specific storage instance instead of `get_storage()`. |
| `log_response_body` | `False` | Accepted but not implemented yet: response bodies are not captured ([#13](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/13)). |

## The user

The middleware tries these sources in order and uses the first that returns a user:

1. **Your `get_user` callable**, if you pass one. If it raises, the error is printed and the other sources are tried.

    ```python
    async def get_user(request: Request) -> dict:
        claims = request.state.jwt_claims
        return {"user_id": claims["sub"], "username": claims.get("email")}

    app.add_middleware(AuditMiddleware, get_user=get_user)
    ```

2. **Starlette's `AuthenticationMiddleware`**: `request.scope["user"]`, when `is_authenticated` is true. `identity` becomes `user_id` and `display_name` becomes `username`.
3. **`request.state.user`**: a dict with `user_id` and `username` keys, or an object. For objects, `user_id` comes from the first of `user_id`, `id` or `sub` that is set, and `username` from `username`, `email` or `name`.

The user is looked up twice: before the route runs, and again after it returns. That covers auth that runs as middleware **before** the audit middleware, and auth in a route dependency that sets `request.state.user`. A value found the first time is never overwritten.

## Request bodies

With `log_request_body=True`, JSON bodies are stored as parsed JSON. Other bodies, such as form data, are stored as text. The body is restored afterwards, so your route can still read it.

## Masking sensitive fields

Before a body is stored, the value of every matching field is replaced with `***REDACTED***`. This applies to nested objects, lists of objects, and URL-encoded form bodies. Names are compared without regard to case.

The default list is `password`, `token`, `secret`, `authorization`, `api_key`, `credit_card`, `ssn` and `cvv`.

!!! warning "Passing `mask_fields` replaces the defaults"
    `AuditMiddleware(mask_fields=[...])` uses **only** your list. To add fields, extend the defaults:

    ```python
    from auditlog_fastapi.filters import DEFAULT_SENSITIVE_FIELDS

    app.add_middleware(
        AuditMiddleware,
        log_request_body=True,
        mask_fields=[*DEFAULT_SENSITIVE_FIELDS, "iban", "date_of_birth"],
    )
    ```

    `AuditConfig.mask_fields` is currently ignored, so set masking on the middleware ([#11](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/11)).

Masking applies to request bodies only. Query parameters are stored as sent, so don't put secrets in URLs.

## Storage failures

If saving an entry fails (the database is down, for example), the request is not affected. The middleware calls, in order of priority:

1. the middleware's `on_error(exc, entry)`;
2. `AuditConfig.on_storage_error(exc, entry)`;
3. otherwise it prints the error to stderr.

The failed entry is passed in, so you can write it somewhere else:

```python
import logging

log = logging.getLogger("audit")


def on_storage_error(exc: Exception, entry) -> None:
    log.error("audit entry not saved: %s", exc, extra={"audit": entry.model_dump(mode="json")})


config = AuditConfig(orm="sqlalchemy", dsn="...", on_storage_error=on_storage_error)
```
