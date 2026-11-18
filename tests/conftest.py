import json
import re
from datetime import datetime
from pathlib import Path

import pytest
from werkzeug.datastructures import MultiDict

from gelm import create_app


@pytest.fixture
def scenarios():
    return json.loads(Path(__file__).with_name("fixtures").joinpath("task_scenarios.json").read_text())


@pytest.fixture
def instant():
    return [datetime.fromisoformat("2026-11-20T00:10:00+01:00")]


@pytest.fixture
def app(tmp_path, instant):
    return create_app(tmp_path / "tasks.sqlite3", lambda: instant[0])


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def draft(client, scenarios):
    def prepare(index=0, **changes):
        html = client.get("/tareas/nueva").text
        data = MultiDict({name: re.search(f'name="{name}" value="([^"]+)"', html)[1]
                          for name in ("csrf", "key")})
        scenario = scenarios[index]
        data.update({k: scenario[k] for k in ("title", "description", "priority", "due")})
        for item in scenario["items"]:
            for key, value in item.items():
                data.add("item_" + key, value)
        for key, value in changes.items():
            data.setlist(key, value if isinstance(value, list) else [value])
        return data
    return prepare


@pytest.fixture(scope="session", autouse=True)
def isolate_personal_data(tmp_path_factory):
    """Detect any test that falls back to the ordinary user's storage path."""
    from contextlib import closing

    from gelm.db import connect

    with pytest.MonkeyPatch.context() as env:
        root = tmp_path_factory.mktemp("xdg-control")
        env.setenv("XDG_DATA_HOME", str(root))
        path = create_app().config["DATABASE"]
        with closing(connect(path)) as db:
            assert db.execute("SELECT count(*) FROM tasks").fetchone()[0] == 0
            assert db.execute("SELECT count(*) FROM items").fetchone()[0] == 0
        before = path.read_bytes()
        yield
        assert path.read_bytes() == before
        reopened = create_app().test_client()
        assert "Todavía no hay tareas abiertas" in reopened.get("/tareas").text
        assert path.read_bytes() == before
