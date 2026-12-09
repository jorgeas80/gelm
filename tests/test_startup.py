import os
import sqlite3

import pytest

from gelm import create_app


def test_first_start_and_reopen(tmp_path):
    path = tmp_path / "private" / "test.sqlite3"
    for _ in range(2):
        app = create_app(path)
        response = app.test_client().get("/")
        assert response.status_code == 200
        assert "Focus Now" in response.text
        assert app.test_client().get("/", headers={"Host": "example.com"}).status_code == 400
    if os.name == "posix":
        assert path.parent.stat().st_mode & 0o077 == 0


@pytest.mark.parametrize("future", [True, False])
def test_refuses_unknown_database_without_replacing_it(tmp_path, future):
    path = tmp_path / "test.sqlite3"
    if future:
        with sqlite3.connect(path) as db:
            db.execute("PRAGMA user_version=900")
    else:
        path.write_bytes(b"not a database")
    before = path.read_bytes()
    with pytest.raises((sqlite3.Error, RuntimeError)):
        create_app(path)
    assert path.read_bytes() == before
