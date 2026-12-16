import pytest
from tortoise import Tortoise

from auditlog_fastapi.config import AuditConfig
from auditlog_fastapi.storage.tortoise_storage import TortoiseStorage
from tests.storage_test_base import StorageTestBase


class TestTortoiseStorage(StorageTestBase):
    @pytest.fixture(autouse=True)
    async def cleanup_tortoise(self):
        """Ensure Tortoise is completely reset before and after each test."""
        # Pre-test cleanup
        await Tortoise.close_connections()
        await Tortoise._reset_apps()

        yield

        # Post-test cleanup
        await Tortoise.close_connections()
        await Tortoise._reset_apps()

    @pytest.fixture
    async def storage(self):
        config = AuditConfig(
            orm="tortoise",
            dsn="sqlite://:memory:",
            # Not the model's default ("audit_logs"), so the override is tested.
            table_name="test_audit_logs",
            auto_create_table=True,
        )
        storage = TortoiseStorage(config)
        await storage.startup()
        yield storage
        await storage.shutdown()
