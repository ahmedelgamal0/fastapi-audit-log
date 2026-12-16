# Reading audit logs

## From code

```python
from auditlog_fastapi import get_storage

entries = await get_storage().get_entries(
    user_id="42",
    action="order.cancel",
    limit=50,
    offset=0,
)
```

Entries come back **newest first**, as `AuditEntry` objects. Filters combine with AND:

| Argument | Matches |
|---|---|
| `method` | HTTP method, for example `"DELETE"`. |
| `path` | The exact request path. |
| `status_code` | The response status. |
| `user_id` | The user. |
| `action` | The action set with `set_audit_action`. |
| `limit`, `offset` | Pagination. `limit` defaults to 100. |

There is no time-range filter or total count yet ([#17](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/17)).

## A ready-made route

`add_audit_log_routes` adds `GET /audit-logs` with the same filters as query parameters:

```python
from auditlog_fastapi import add_audit_log_routes

add_audit_log_routes(app, path="/audit-logs", tags=["Audit Logs"])
```

```text
GET /audit-logs?user_id=42&method=DELETE&limit=20&offset=0
```

`limit` must be between 1 and 1000. The response is a JSON list of entries.

!!! danger "The route has no access control"
    Anyone who can reach this route can read every user's activity, IP addresses and request
    bodies. `add_audit_log_routes` doesn't take dependencies yet
    ([#14](https://github.com/ahmedelgamal0/fastapi-audit-log/issues/14)). Only use it on an app
    that isn't publicly reachable; otherwise write the route yourself, as below.

## A protected route

The same route, behind your own permission check:

```python
from fastapi import APIRouter, Depends, Query

from auditlog_fastapi import get_storage
from auditlog_fastapi.models import AuditEntry

router = APIRouter(dependencies=[Depends(require_admin)])  # your own check


@router.get("/audit-logs", response_model=list[AuditEntry])
async def audit_logs(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    user_id: str | None = None,
    action: str | None = None,
) -> list[AuditEntry]:
    return await get_storage().get_entries(
        limit=limit, offset=offset, user_id=user_id, action=action
    )


app.include_router(router)
```

With [fastapi-permission-management](https://ahmedelgamal0.github.io/fastapi-permission-management/), the check can be a permission: `dependencies=[Depends(require_permission("AuditLogs.View"))]`.
