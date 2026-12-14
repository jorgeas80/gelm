import subprocess
from types import SimpleNamespace

import pytest

from gelm import __main__ as cli
from gelm import create_app, runtime


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=GELM Tests", "-c", "user.email=tests@example.invalid",
         "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={root / 'no-hooks'}", *args],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


@pytest.fixture
def checkout(tmp_path):
    git(tmp_path, "init", "--quiet", "--initial-branch=main")
    (tmp_path / "tracked.txt").write_text("Synthetic checkout", encoding="ascii")
    git(tmp_path, "add", "--", "tracked.txt")
    git(tmp_path, "commit", "--quiet", "-m", "Synthetic baseline")
    return tmp_path


def test_source_branch_and_main_show_different_versions_without_changing_version_file(checkout, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path.parent)
    stable = runtime.detect(checkout, "1.10.0")
    assert stable.version == "1.10.0" and stable.mode == "Estable"
    assert stable.branch == "main" and stable.commit == git(checkout, "rev-parse", "--short=12", "HEAD")
    git(checkout, "switch", "--quiet", "-c", "feat/automatic-tasks")
    development = runtime.detect(checkout, "1.10.0")
    assert development.version == "1.10.0-dev" and development.mode == "Desarrollo"
    assert "Rama: feat/automatic-tasks" in development.details
    git(checkout, "switch", "--quiet", "main")
    assert runtime.detect(checkout, "1.10.0").version == "1.10.0"


def test_modified_main_is_development_but_untracked_personal_files_do_not_change_mode(checkout):
    (checkout / "private.txt").write_text("Synthetic private data", encoding="ascii")
    assert runtime.detect(checkout, "1.10.0").mode == "Estable"
    (checkout / "tracked.txt").write_text("Modified source", encoding="ascii")
    modified = runtime.detect(checkout, "1.10.0")
    assert modified.version == "1.10.0-dev"
    assert "Cambios sin confirmar" in modified.details


@pytest.mark.parametrize("tag,expected", [("v1.10.0", "1.10.0"), ("v1.9.0", "1.10.0-dev")])
def test_detached_head_is_stable_only_on_matching_release_tag(checkout, tag, expected):
    git(checkout, "tag", tag)
    git(checkout, "checkout", "--quiet", "--detach")
    build = runtime.detect(checkout, "1.10.0")
    assert build.version == expected and build.branch is None
    assert "HEAD separado" in build.details
    if build.tag:
        assert f"Tag: {tag}" in build.details


@pytest.mark.parametrize("failure", [FileNotFoundError("Git unavailable"), subprocess.TimeoutExpired("git", 3)])
def test_git_failure_never_claims_stable_and_reports_the_problem(tmp_path, monkeypatch, caplog, failure):
    (tmp_path / ".git").mkdir()

    def fail(*args):
        raise failure

    monkeypatch.setattr(runtime, "_git", fail)
    build = runtime.detect(tmp_path, "1.10.0")
    assert build.version == "1.10.0-dev"
    assert "sin verificar" in build.details
    assert "No se pudo identificar la revisión Git" in caplog.text


def test_source_without_git_is_explicitly_unverified_development(tmp_path, caplog):
    build = runtime.detect(tmp_path, "1.10.0")
    assert build.version == "1.10.0-dev" and build.development
    assert "sin información Git" in build.details
    assert "sin metadatos Git" in caplog.text


def test_packaged_version_does_not_depend_on_checkout_or_git(tmp_path, monkeypatch):
    def forbidden(*args):
        pytest.fail("A frozen executable must not consult Git")

    monkeypatch.setattr(runtime, "_git", forbidden)
    build = runtime.detect(tmp_path, "1.10.0", frozen=True)
    assert build.version == "1.10.0" and not build.development
    assert build.details == "Ejecutable empaquetado"
    candidate = runtime.detect(tmp_path, "1.10.0-rc.1", frozen=True)
    assert candidate.version == "1.10.0-rc.1" and candidate.mode == "Prelanzamiento"


@pytest.mark.parametrize("development,explicit,preview", [(True, False, True), (False, False, False), (False, True, True)])
def test_shell_startup_identifies_mode_and_enables_preview_by_policy(tmp_path, monkeypatch, capsys,
                                                                  development, explicit, preview):
    build = runtime.RuntimeVersion("1.10.0", development, "Código fuente",
                                   "feat/automatic-tasks" if development else "main", "0123456789ab")
    monkeypatch.setattr(runtime, "current", lambda: build)
    args = ["gelm", "--datos", str(tmp_path), "--sin-navegador", "--puerto", "0"]
    if explicit:
        args.append("--vista-previa")
    monkeypatch.setattr("sys.argv", args)

    def serve(app, *, host, port):
        assert host == "127.0.0.1" and port == 0
        assert app.config["FOCUS_PREVIEW"] == preview
        client = app.test_client()
        home = client.get("/").text
        assert ("Avanzar un día" in home) == preview
        assert f"GELM v{build.version}" in home
        before = app.config["DATABASE"].read_bytes()
        response = client.get("/desarrollo/focus/2026-12-15")
        assert response.status_code == (200 if preview else 404)
        if preview:
            assert "Vista previa · Solo lectura" in response.text
        assert app.config["DATABASE"].read_bytes() == before
        return SimpleNamespace(effective_port=8765, run=lambda: None)

    monkeypatch.setattr(cli, "create_server", serve)
    cli.main()
    output = capsys.readouterr().out
    assert f"GELM v{build.version} · {build.mode}" in output
    assert build.details in output and "http://127.0.0.1:8765/" in output
    assert ("Vista previa de fechas: activada (solo lectura)" in output) == preview


def test_factory_can_explicitly_disable_development_preview(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "current", lambda: runtime.RuntimeVersion("1.10.0", True, "Código fuente"))
    app = create_app(tmp_path / "test.sqlite3", focus_preview=False)
    assert "Avanzar un día" not in app.test_client().get("/").text
