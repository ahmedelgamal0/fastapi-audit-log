# API reference

Generated from the source. The names exported from `auditlog_fastapi` (listed under Core) are the public API.

## Core

::: auditlog_fastapi
    options:
      show_root_heading: false
      members:
        - create_audit_lifespan

::: auditlog_fastapi.config.AuditConfig

::: auditlog_fastapi.config.configure

::: auditlog_fastapi.config.get_storage

::: auditlog_fastapi.middleware.AuditMiddleware
    options:
      members: false

## Enriching entries

::: auditlog_fastapi.context
    options:
      members:
        - set_audit_action
        - set_audit_resource
        - set_audit_extra
        - get_current_audit_entry

::: auditlog_fastapi.dependencies.audit_logger

## Reading logs

::: auditlog_fastapi.routes.add_audit_log_routes

::: auditlog_fastapi.models.AuditEntry

## Storage

::: auditlog_fastapi.storage.base.AuditStorage

## Masking

::: auditlog_fastapi.filters
    options:
      members:
        - DEFAULT_SENSITIVE_FIELDS
        - MASK_VALUE
        - mask_sensitive_fields

## Exceptions

::: auditlog_fastapi.exceptions
