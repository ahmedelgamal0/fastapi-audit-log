import pytest

from auditlog_fastapi.config import AuditConfig
from auditlog_fastapi.storage.sqlalchemy_storage import SQLAlchemyStorage
from tests.storage_test_base import StorageTestBase


class TestSQLAlchemyStorage(StorageTestBase):
    @pytest.fixture
    async def storage(self):
        config = AuditConfig(
            orm="sqlalchemy",
            dsn="sqlite+aiosqlite:///:memory:",
            table_name="test_audit_logs",
            auto_create_table=True,
        )
        storage = SQLAlchemyStorage(config)
        await storage.startup()
        yield storage
        await storage.shutdown()
