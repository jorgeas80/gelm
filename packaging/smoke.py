"""Exercise the unpacked executable without touching the user's data."""
import os
import re
import signal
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
    options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
               if os.name == "nt" else {"start_new_session": True})
    with log.open("wb") as stream:
        process = subprocess.Popen(
            [str(binary), "--datos", str(root), "--puerto", "0", "--sin-navegador"],
            stdout=stream, stderr=subprocess.STDOUT, cwd=root, **options)
        try:
            for _ in range(240):
                output = log.read_text(encoding="utf-8", errors="replace")
                url = re.search(r"http://127\.0\.0\.1:[0-9]+/", output)
                if url:
                    break
                if process.poll() is not None:
                    raise RuntimeError(output)
                time.sleep(0.25)
            else:
                raise RuntimeError(f"GELM did not start:\n{output}")
            yield url[0]
        finally:
            if process.poll() is None:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)],
                                   capture_output=True, check=True)
                else:
                    os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=15)


def main(binary):
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        with running(binary, root) as url:
            client = build_opener(HTTPCookieProcessor(CookieJar()))
            assert b"Focus Now" in client.open(url, timeout=10).read()
            assert client.open(url + "static/app.css", timeout=10).read()
            draft = client.open(url + "tareas/nueva", timeout=10).read().decode()
            fields = {name: re.search(f'name="{name}" value="([^"]+)"', draft)[1]
                      for name in ("csrf", "key")}
            fields.update(title="Release smoke test", due="2030-01-01", priority="Media")
            response = client.open(url + "tareas", data=urlencode(fields).encode(), timeout=10)
            assert b"Release smoke test" in response.read()
        with running(binary, root) as url:
            assert b"Release smoke test" in client.open(url + "tareas", timeout=10).read()


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
