import os

import pytest

from auditlog_fastapi.config import AuditConfig
from auditlog_fastapi.db.beanie_document import AuditLogDocument
from auditlog_fastapi.storage.beanie_storage import BeanieStorage
from tests.storage_test_base import StorageTestBase, service_unavailable

# Defaults match docker-compose.yml. The short server-selection timeout makes a
# missing MongoDB fail in ~2s instead of the driver's 30s default per test.
MONGO_DSN = os.environ.get(
    "AUDITLOG_TEST_MONGO_DSN",
    "mongodb://localhost:27017/?serverSelectionTimeoutMS=2000",
)


class TestBeanieStorage(StorageTestBase):
    @pytest.fixture
    async def storage(self):
        config = AuditConfig(
            orm="beanie",
            dsn=MONGO_DSN,
            mongodb_database="test_audit_db",
            table_name="test_audit_logs",
            auto_create_table=True,
        )
        storage = BeanieStorage(config)
        try:
            await storage.startup()
            await AuditLogDocument.delete_all()
        except Exception as exc:
            await storage.shutdown()
            service_unavailable("MongoDB", exc)

        yield storage

        await AuditLogDocument.delete_all()
        await storage.shutdown()
