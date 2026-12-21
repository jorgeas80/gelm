import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


def markdown_lines(path):
    fenced = False
    fence = ""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if not fenced:
                fenced, fence = True, marker[1][0]
            elif marker[1][0] == fence:
                fenced = False
            continue
        if not fenced:
            yield number, line


def anchors(path):
    found, repetitions = set(), {}
    for _, line in markdown_lines(path):
        found.update(re.findall(r'<a\s+[^>]*(?:id|name)="([^"]+)"', line))
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            title = re.sub(r"<[^>]*>", "", heading[1]).lower()
            slug = re.sub(r"[^\w -]", "", title).replace(" ", "-")
            count = repetitions.get(slug, 0)
            found.add(f"{slug}-{count}" if count else slug)
            repetitions[slug] = count + 1
    return found


def repository_paths(*args):
    output = subprocess.run(
        ["git", "ls-files", "-z", *args],
        cwd=ROOT, check=True, capture_output=True,
    )
    return {ROOT.joinpath(name.decode("utf-8")).resolve()
            for name in output.stdout.split(b"\0") if name}


def test_versioned_documentation_local_links_and_anchors_resolve():
    versioned = repository_paths("--cached") | repository_paths(
        "--others", "--exclude-standard", "--", "README.md", "AGENTS.md", "docs", ".github")
    sources = (path for path in versioned if path.suffix == ".md" and (
        path.name in ("README.md", "AGENTS.md") and path.parent == ROOT
        or ROOT / "docs" in path.parents or ROOT / ".github" in path.parents))
    failures, anchor_cache = [], {}
    for source in sorted(sources):
        for number, line in markdown_lines(source):
            line = re.sub(r"`[^`]*`", "", line)
            for match in re.finditer(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", line):
                target = match[1].strip().split(' "', 1)[0].strip("<>")
                url = urlsplit(target)
                if url.scheme or url.netloc:
                    continue
                destination = source.parent.joinpath(unquote(url.path)).resolve() if url.path else source
                location = f"{source.relative_to(ROOT)}:{number}: {target}"
                if destination not in versioned and not (
                        destination.is_dir() and any(destination in path.parents for path in versioned)):
                    failures.append(location + " (destino local no versionado)")
                elif url.fragment and destination.suffix == ".md":
                    if destination not in anchor_cache:
                        anchor_cache[destination] = anchors(destination)
                    if unquote(url.fragment) not in anchor_cache[destination]:
                        failures.append(location + " (ancla inexistente)")
    assert not failures, "\n".join(failures)
