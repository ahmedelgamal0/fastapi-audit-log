import os

import pytest

from auditlog_fastapi.config import AuditConfig
from auditlog_fastapi.storage.asyncpg_storage import AsyncpgStorage
from tests.storage_test_base import StorageTestBase, service_unavailable

# Defaults match docker-compose.yml.
POSTGRES_DSN = os.environ.get(
    "AUDITLOG_TEST_POSTGRES_DSN", "postgresql://user:pass@localhost:5432/audit_db"
)


class TestAsyncpgStorage(StorageTestBase):
    @pytest.fixture
    async def storage(self):
        config = AuditConfig(
            orm="asyncpg",
            dsn=POSTGRES_DSN,
            table_name="test_audit_logs",
            auto_create_table=True,
        )
        storage = AsyncpgStorage(config)
        try:
            await storage.startup()
            # Start each test from an empty table.
            async with storage._pool.acquire() as conn:
                await conn.execute(f"TRUNCATE {config.table_name}")
        except Exception as exc:
            await storage.shutdown()
            service_unavailable("PostgreSQL", exc)

        yield storage

        async with storage._pool.acquire() as conn:
            await conn.execute(f"DROP TABLE IF EXISTS {config.table_name}")
        await storage.shutdown()
