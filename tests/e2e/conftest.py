from contextlib import contextmanager
from datetime import datetime
from multiprocessing import get_context

import pytest
from playwright.sync_api import sync_playwright
from waitress import create_server

from gelm import create_app


def serve_test_database(path, clock_file, pipe):
    app = create_app(path, lambda: datetime.fromisoformat(clock_file.read_text()))
    server = create_server(app, host="127.0.0.1", port=0)
    pipe.send(server.effective_port)
    pipe.close()
    server.run()


@pytest.fixture
def server(tmp_path):
    @contextmanager
    def launch(instant):
        path = tmp_path / "user" / "gelm.sqlite3"
        clock_file = tmp_path / "day"

        def set_clock(now):
            temporary = clock_file.with_suffix(".next")
            temporary.write_text(now.isoformat())
            temporary.replace(clock_file)

        set_clock(instant)
        ctx = get_context("spawn")
        reader, writer = ctx.Pipe(duplex=False)
        process = ctx.Process(target=serve_test_database, args=(path, clock_file, writer))
        process.start()
        writer.close()
        try:
            assert reader.poll(10), "El servidor de prueba no inició"
            yield f"http://127.0.0.1:{reader.recv()}", set_clock
        finally:
            reader.close()
            process.terminate()
            process.join(5)
            process.close()
    return launch


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        with playwright.chromium.launch() as chromium:
            yield chromium
