import re
import runpy
import shlex
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from auditlog_fastapi import config


def test_readme_quick_start(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(
        encoding="utf-8"
    )
    section = readme.partition("## Quick Start (SQLAlchemy + SQLite)\n")[2]
    section = section.partition("\n## ")[0]
    install = re.search(r"^```bash\n(.+?)\n```$", section, re.MULTILINE)
    assert install, "Missing Quick Start installation command"
    assert {"auditlog-fastapi[sqlalchemy]", "uvicorn"} <= set(shlex.split(install[1]))

    example = re.search(r"^```python\n(.*?)^```$", section, re.MULTILINE | re.DOTALL)
    assert example, "Missing Quick Start Python example"

    # Isolate this app from the storage configured by the autouse fixture.
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(config, "_registry", {})
    main = tmp_path / "main.py"
    main.write_text(example[1], encoding="utf-8")
    app = runpy.run_path(str(main))["app"]

    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Hello World"}

    with closing(sqlite3.connect("file:audit.db?mode=ro", uri=True)) as db:
        rows = db.execute("SELECT method, path, status_code FROM audit_logs").fetchall()
    assert rows == [("GET", "/", 200)]
