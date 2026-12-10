from urllib.error import URLError
from urllib.request import urlopen

import pytest

from gelm import create_app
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
