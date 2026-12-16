# Enriching entries

The middleware knows a request was `DELETE /orders/17`. Your code knows it was "a customer cancelling an order". Record that inside the route:

```python
from auditlog_fastapi import set_audit_action, set_audit_extra, set_audit_resource


@app.delete("/orders/{order_id}")
async def cancel_order(order_id: str, reason: str | None = None) -> dict[str, str]:
    set_audit_action("order.cancel")
    set_audit_resource("order", order_id)
    set_audit_extra("reason", reason)
    return {"status": "cancelled"}
```

| Function | Sets |
|---|---|
| `set_audit_action(action)` | `action`, for example `"order.cancel"`. You can filter on it when [reading logs](reading-logs.md). |
| `set_audit_resource(resource_type, resource_id)` | `resource_type` and `resource_id`. |
| `set_audit_extra(key, value)` | One key in the `extra` dict. Call it as often as you like. The value must be JSON-serializable. |

These functions work from the route and anything it calls: dependencies, services, repositories. They find the current request's entry through a context variable. **Outside an audited request** (a skipped path, a background job, a test without the middleware) they do nothing, so library code can call them safely.

Call them before the route returns or raises. The entry is saved after the response.

## Reading the current entry

To read the entry, or set fields there are no helpers for, get it directly:

```python
from auditlog_fastapi.context import get_current_audit_entry

entry = get_current_audit_entry()  # None outside an audited request
if entry is not None:
    entry.user_id = entry.user_id or "service-account"
```

As a dependency:

```python
from auditlog_fastapi.dependencies import audit_logger
from auditlog_fastapi.models import AuditEntry


@app.post("/reports")
async def create_report(entry: AuditEntry | None = audit_logger()) -> dict[str, str]:
    if entry is not None:
        entry.action = "report.create"
    return {"status": "queued"}
```

## Used by fastapi-permission-management

[fastapi-permission-management](https://ahmedelgamal0.github.io/fastapi-permission-management/) records permission, role and API key changes through these same functions. Its [auditlog-fastapi adapter](https://ahmedelgamal0.github.io/fastapi-permission-management/guide/events-and-audit/#auditlog-fastapi) tags the current request's entry with an action such as `permission.granted` and the changed resource. `set_audit_action`, `set_audit_resource` and `set_audit_extra` are therefore a stable API: their names and signatures will not change without a deprecation period.
