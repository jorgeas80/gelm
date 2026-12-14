import logging
import subprocess
import sys
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from pathlib import Path


@dataclass(frozen=True)
class RuntimeVersion:
    base: str
    development: bool
    origin: str
    branch: str | None = None
    commit: str | None = None
    dirty: bool = False
    tag: str | None = None

    @property
    def version(self):
        if not self.development:
            return self.base
        return self.base + (".dev" if "-" in self.base else "-dev")

    @property
    def mode(self):
        if self.development:
            return "Desarrollo"
        return "Prelanzamiento" if "-" in self.base else "Estable"

    @property
    def details(self):
        parts = [self.origin]
        if self.branch:
            parts.append(f"Rama: {self.branch}")
        elif self.tag:
            parts.append(f"Tag: {self.tag}")
        if self.commit:
            parts.append(f"Commit: {self.commit}")
        if self.dirty:
            parts.append("Cambios sin confirmar")
        return " · ".join(parts)


def _git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True,
        text=True, encoding="utf-8", timeout=3,
    ).stdout.strip()


def detect(root, base, *, frozen=False):
    if frozen:
        return RuntimeVersion(base, False, "Ejecutable empaquetado")
    if not (root / ".git").exists():
        logging.getLogger(__name__).warning(
            "Código fuente sin metadatos Git: se identifica como desarrollo, no como una versión estable.")
        return RuntimeVersion(base, True, "Código fuente sin información Git")
    try:
        branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
        commit = _git(root, "rev-parse", "--short=12", "HEAD")
        dirty = bool(_git(root, "status", "--porcelain", "--untracked-files=no"))
        tag = None
        if branch == "HEAD":
            expected = f"v{base}"
            if expected in _git(root, "tag", "--points-at", "HEAD").splitlines():
                tag = expected
        development = dirty or (branch != "main" and tag is None)
        return RuntimeVersion(base, development, "Código fuente" if branch != "HEAD" else "Código fuente · HEAD separado",
                              branch if branch != "HEAD" else None, commit, dirty, tag)
    except (OSError, subprocess.SubprocessError) as error:
        logging.getLogger(__name__).warning("No se pudo identificar la revisión Git de GELM: %s", error)
        return RuntimeVersion(base, True, "Código fuente · origen Git sin verificar")


@cache
def current():
    base = files("gelm").joinpath("version.txt").read_text(encoding="ascii").strip()
    return detect(Path(__file__).resolve().parents[1], base, frozen=getattr(sys, "frozen", False))
