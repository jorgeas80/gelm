"""Exercise the unpacked executable without touching the user's data."""
import os
import re
import signal
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from http.cookiejar import CookieJar
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener


@contextmanager
def running(binary, root):
    log = root / "startup.log"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    url = f"http://127.0.0.1:{port}/"
    options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
               if os.name == "nt" else {"start_new_session": True})
    with log.open("wb") as stream:
        process = subprocess.Popen(
            [str(binary), "--datos", str(root), "--puerto", str(port), "--sin-navegador"],
            stdout=stream, stderr=subprocess.STDOUT, cwd=root, **options)
        try:
            for _ in range(240):
                if process.poll() is not None:
                    raise RuntimeError(log.read_text(encoding="utf-8", errors="replace"))
                try:
                    with build_opener().open(url, timeout=1):
                        break
                except OSError:
                    time.sleep(0.25)
            else:
                output = log.read_text(encoding="utf-8", errors="replace")
                raise RuntimeError(f"GELM did not start:\n{output}")
            yield url
        finally:
            if process.poll() is None:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)],
                                   capture_output=True, check=True)
                else:
                    os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=15)


def check_window(binary, root):
    subprocess.run(
        [str(binary), "--datos", str(root)],
        env={**os.environ, "GELM_SMOKE_WINDOW": "1"}, cwd=root,
        check=True, timeout=90,
    )


def main(binary, *, native=False):
    version = (Path(__file__).resolve().parents[1] / "gelm" / "version.txt").read_text(encoding="ascii").strip()
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        with running(binary, root) as url:
            client = build_opener(HTTPCookieProcessor(CookieJar()))
            home = client.open(url, timeout=10).read().decode()
            assert "Focus Now" in home and f"GELM v{version}" in home
            settings = client.open(url + "configuracion", timeout=10).read().decode()
            assert f"GELM v{version}" in settings
            assert 'href="https://github.com/jorgeas80/gelm/releases/latest"' in settings
            assert client.open(url + "static/app.css", timeout=10).read()
            draft = client.open(url + "tareas/nueva", timeout=10).read().decode()
            fields = {name: re.search(f'name="{name}" value="([^"]+)"', draft)[1]
                      for name in ("csrf", "key")}
            fields.update(title="Release smoke test", due="2030-01-01", priority="Media")
            response = client.open(url + "tareas", data=urlencode(fields).encode(), timeout=10)
            assert b"Release smoke test" in response.read()
        with running(binary, root) as url:
            assert b"Release smoke test" in client.open(url + "tareas", timeout=10).read()
        if native:
            check_window(binary, root)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), native="--native" in sys.argv[2:])
