import uuid

import pytest

from auditlog_fastapi.config import AuditConfig
from auditlog_fastapi.storage.sqlmodel_storage import SQLModelStorage
from tests.storage_test_base import StorageTestBase


class TestSQLModelStorage(StorageTestBase):
    @pytest.fixture
    async def storage(self):
        unique_table = f"test_logs_{uuid.uuid4().hex[:8]}"
        config = AuditConfig(
            orm="sqlmodel",
            dsn="sqlite+aiosqlite:///:memory:",
            table_name=unique_table,
            auto_create_table=True,
        )
        storage = SQLModelStorage(config)
        await storage.startup()
        yield storage
        await storage.shutdown()
