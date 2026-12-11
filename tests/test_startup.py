import os
import sqlite3
from importlib.resources import files

import pytest

from gelm import create_app


def test_running_version_and_manual_update_link(app, client):
    version = files("gelm").joinpath("version.txt").read_text(encoding="ascii").strip()
    before = app.config["DATABASE"].read_bytes()
    for route in ("/", "/tareas", "/objetivos", "/eventos", "/configuracion"):
        page = client.get(route)
        assert page.status_code == 200
        assert f"GELM v{version}" in page.text
        assert 'href="/configuracion"' in page.text
    settings = client.get("/configuracion").text
    assert "Versión en ejecución" in settings
    assert ('href="https://github.com/jorgeas80/gelm/releases/latest" '
            'target="_blank" rel="noopener noreferrer"') in settings
    assert "no comprueba ni instala actualizaciones automáticamente" in settings
    assert app.config["DATABASE"].read_bytes() == before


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
