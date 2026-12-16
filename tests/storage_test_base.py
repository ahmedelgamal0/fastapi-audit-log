import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from auditlog_fastapi.models import AuditEntry
from auditlog_fastapi.storage.base import AuditStorage


def service_unavailable(name: str, exc: BaseException) -> None:
    """Skip when a backing service is missing, or fail if CI requires it."""
    msg = f"{name} not available: {exc}"
    if os.environ.get("AUDITLOG_REQUIRE_SERVICES") == "1":
        pytest.fail(msg)
    pytest.skip(msg)


class StorageTestBase:
    """Base class for testing AuditStorage implementations."""

    @pytest.fixture
    async def storage(self) -> AuditStorage:
        """To be overridden by subclasses."""
        raise NotImplementedError

    async def test_save(self, storage: AuditStorage):
        entry = AuditEntry(
            id=uuid4(),
            timestamp=datetime.now(UTC),
            method="GET",
            path="/test",
            query_params={"a": "1"},
            status_code=200,
            duration_ms=10.5,
            user_id="user_1",
            action="item.view",
        )

        await storage.save(entry)
        entries = await storage.get_entries(limit=1)
        assert len(entries) == 1
        saved = entries[0]
        assert saved.path == "/test"
        assert saved.method == "GET"
        assert saved.status_code == 200
        assert saved.user_id == "user_1"
        assert saved.action == "item.view"
        assert saved.query_params == {"a": "1"}

    async def test_save_batch(self, storage: AuditStorage):
        entries = [
            AuditEntry(
                id=uuid4(),
                timestamp=datetime.now(UTC),
                method="POST",
                path=f"/test/{i}",
                duration_ms=1.0,
            )
            for i in range(5)
        ]

        await storage.save_batch(entries)
        saved_entries = await storage.get_entries(limit=10)
        assert len(saved_entries) == 5

    async def test_get_entries_filtering(self, storage: AuditStorage):
        # Setup multiple entries
        e1 = AuditEntry(
            method="GET",
            path="/a",
            status_code=200,
            user_id="u1",
            action="act1",
        )
        e2 = AuditEntry(
            method="POST",
            path="/b",
            status_code=201,
            user_id="u2",
            action="act2",
        )
        e3 = AuditEntry(
            method="GET",
            path="/c",
            status_code=400,
            user_id="u1",
            action="act2",
        )

        await storage.save_batch([e1, e2, e3])

        # Filter by method
        res = await storage.get_entries(method="GET")
        assert len(res) == 2
        assert all(e.method == "GET" for e in res)

        # Filter by user_id
        res = await storage.get_entries(user_id="u2")
        assert len(res) == 1
        assert res[0].user_id == "u2"

        # Filter by status_code
        res = await storage.get_entries(status_code=400)
        assert len(res) == 1
        assert res[0].status_code == 400

        # Filter by action
        res = await storage.get_entries(action="act2")
        assert len(res) == 2
        assert all(e.action == "act2" for e in res)

        # Multiple filters
        res = await storage.get_entries(user_id="u1", method="GET", status_code=200)
        assert len(res) == 1
        assert res[0].path == "/a"

    async def test_timestamp_round_trip(self, storage: AuditStorage):
        # Entries are saved after the response is sent, so storage must keep
        # the entry's own timestamp rather than the time of the write.
        ts = datetime.now(UTC).replace(microsecond=0) - timedelta(hours=3)
        await storage.save(AuditEntry(method="GET", path="/ts", timestamp=ts))

        saved = (await storage.get_entries(limit=1))[0]
        saved_ts = saved.timestamp
        if saved_ts.tzinfo is None:  # some drivers return naive UTC
            saved_ts = saved_ts.replace(tzinfo=UTC)
        assert abs(saved_ts - ts) < timedelta(seconds=1)

    async def test_newest_first(self, storage: AuditStorage):
        base = datetime.now(UTC).replace(microsecond=0)
        await storage.save_batch(
            [
                AuditEntry(method="GET", path="/old", timestamp=base),
                AuditEntry(
                    method="GET", path="/new", timestamp=base + timedelta(minutes=1)
                ),
            ]
        )
        res = await storage.get_entries()
        assert [e.path for e in res] == ["/new", "/old"]

    async def test_pagination(self, storage: AuditStorage):
        # Distinct timestamps keep the ORDER BY deterministic across pages.
        base = datetime.now(UTC).replace(microsecond=0)
        entries = [
            AuditEntry(
                method="GET", path=f"/p/{i}", timestamp=base + timedelta(seconds=i)
            )
            for i in range(10)
        ]
        await storage.save_batch(entries)

        res = await storage.get_entries(limit=5, offset=0)
        assert len(res) == 5

        res2 = await storage.get_entries(limit=5, offset=5)
        assert len(res2) == 5

        # Ensure no overlap
        paths1 = {e.path for e in res}
        paths2 = {e.path for e in res2}
        assert paths1.isdisjoint(paths2)
