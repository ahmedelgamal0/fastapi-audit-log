import uuid
from datetime import datetime

from sqlmodel import Field, SQLModel


def make_sqlmodel_table(table_name: str) -> type[SQLModel]:
    """Dynamically create the SQLModel ORM model class with the given table name."""
    # Use a unique class name to avoid registry collisions
    unique_class_name = f"AuditLog_{uuid.uuid4().hex}"

    # Define the fields and annotations for type()
    # We must provide __annotations__ so SQLModel can detect types
    attrs = {
        "__tablename__": table_name,
        "__annotations__": {
            "id": uuid.UUID,
            "timestamp": datetime,
            "user_id": str | None,
            "username": str | None,
            "ip_address": str | None,
            "user_agent": str | None,
            "method": str,
            "path": str,
            "query_params": str | None,
            "status_code": int | None,
            "request_body": str | None,
            "response_body": str | None,
            "duration_ms": float | None,
            "action": str | None,
            "resource_type": str | None,
            "resource_id": str | None,
            "extra": str | None,
            "error": str | None,
        },
        "id": Field(default_factory=uuid.uuid4, primary_key=True),
        "timestamp": Field(),
        "user_id": Field(default=None, index=True),
        "username": Field(default=None),
        "ip_address": Field(default=None),
        "user_agent": Field(default=None),
        "method": Field(),
        "path": Field(index=True),
        "query_params": Field(default=None),
        "status_code": Field(default=None, index=True),
        "request_body": Field(default=None),
        "response_body": Field(default=None),
        "duration_ms": Field(default=None),
        "action": Field(default=None, index=True),
        "resource_type": Field(default=None, index=True),
        "resource_id": Field(default=None, index=True),
        "extra": Field(default=None),
        "error": Field(default=None),
    }

    # Create the class using type()
    # Passing table=True as a keyword argument for the metaclass
    return type(unique_class_name, (SQLModel,), attrs, table=True)
