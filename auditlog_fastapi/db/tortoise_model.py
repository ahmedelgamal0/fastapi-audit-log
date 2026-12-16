from typing import Any

from tortoise import fields
from tortoise.models import Model


class AuditLog(Model):
    """Tortoise ORM model for audit logs."""

    id = fields.UUIDField(primary_key=True)
    # Store the entry's own timestamp (set when the request starts). The entry
    # is saved after the response is sent, so auto_now_add would record the
    # save time instead of the request time.
    timestamp = fields.DatetimeField(db_index=True)
    user_id = fields.CharField(max_length=255, null=True, db_index=True)
    username = fields.CharField(max_length=255, null=True)
    ip_address = fields.CharField(max_length=45, null=True)
    user_agent = fields.CharField(max_length=512, null=True)
    method = fields.CharField(max_length=10)
    path = fields.CharField(max_length=2048, db_index=True)
    query_params: Any = fields.JSONField(null=True)
    status_code = fields.IntField(null=True, db_index=True)
    request_body: Any = fields.JSONField(null=True)
    response_body: Any = fields.JSONField(null=True)
    duration_ms = fields.FloatField(null=True)
    action = fields.CharField(max_length=255, null=True, db_index=True)
    resource_type = fields.CharField(max_length=255, null=True, db_index=True)
    resource_id = fields.CharField(max_length=255, null=True, db_index=True)
    extra: Any = fields.JSONField(null=True)
    error = fields.TextField(null=True)

    class Meta:
        table = "audit_logs"


def make_tortoise_model(table_name: str) -> type[Model]:
    """Override the table name on the module-level class and return it.

    Must be called before ``Tortoise.init``: init builds the schema and the
    model's base queries from ``_meta.db_table``.
    """
    AuditLog._meta.db_table = table_name
    return AuditLog
