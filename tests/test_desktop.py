from urllib.error import URLError
from urllib.request import urlopen

import pytest

from gelm import create_app
from gelm import desktop
from gelm.desktop import run_desktop


def test_desktop_serves_focus_and_releases_port(tmp_path):
    addresses = []

    def show_window(url):
        addresses.append(url)
        assert url.startswith("http://127.0.0.1:")
        with urlopen(url, timeout=5) as response:
            assert b"Focus Now" in response.read()

    app = create_app(tmp_path / "gelm.sqlite3")
    run_desktop(app, 0, show_window)

    with pytest.raises(URLError):
        urlopen(addresses[0], timeout=2)


@pytest.mark.parametrize("ready", [True, False])
def test_native_smoke_waits_for_real_content_and_reports_error_page(monkeypatch, ready):
    states = iter([None, dict(ready=ready, body="Focus Now" if ready else "Almacén no disponible")])
    handlers, destroyed = [], []

    class Loaded:
        def __iadd__(self, handler):
            handlers.append(handler)
            return self

    def evaluate(script):
        assert "main time[datetime]" in script
        assert "document.readyState" in script
        return next(states)

    window = SimpleNamespace(events=SimpleNamespace(loaded=Loaded()), evaluate_js=evaluate,
                             destroy=lambda: destroyed.append(True))

    def start(check, **kwargs):
        for handler in handlers:
            handler()
        check()

    ticks = iter([0, 1, 2, 21])
    monkeypatch.setenv("GELM_SMOKE_WINDOW", "1")
    monkeypatch.setitem(sys.modules, "webview", SimpleNamespace(
        create_window=lambda *args, **kwargs: window, start=start))
    monkeypatch.setattr(desktop, "sleep", lambda seconds: None)
    monkeypatch.setattr(desktop, "monotonic", lambda: next(ticks))
    if ready:
        desktop.show_native_window("http://127.0.0.1:8765/")
    else:
        with pytest.raises(RuntimeError, match="Almacén no disponible"):
            desktop.show_native_window("http://127.0.0.1:8765/")
    assert destroyed == [True]


def test_normal_native_window_is_not_closed_by_packaging_check(monkeypatch):
    started = []
    monkeypatch.delenv("GELM_SMOKE_WINDOW", raising=False)
    monkeypatch.setitem(sys.modules, "webview", SimpleNamespace(
        create_window=lambda *args, **kwargs: SimpleNamespace(),
        start=lambda callback, **kwargs: started.append(callback)))
    desktop.show_native_window("http://127.0.0.1:8765/")
    assert started == [None]
import sys
from types import SimpleNamespace
