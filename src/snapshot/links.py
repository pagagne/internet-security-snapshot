"""Cross-reference check (author's request, 11 Nov 2026).

Every link from one study document to another must land: the file must exist, and a link to a
section (#anchor) must match a heading or an explicit anchor in that file. Links to the private
repository's files (exploratory/) are checked when its checkout is present. Web links are not
fetched.

    python -m snapshot.links check
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from .util import _repo_root

LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_ID = re.compile(r'<a\s+(?:id|name)="([^"]+)"')
SKIP_DIRS = ("docs/manual/", "tests/")
PUBLIC_BLOB = "https://github.com/pagagne/internet-security-snapshot/blob/main/"
PRIVATE_BLOB = "https://github.com/pagagne/snapshot-manual/blob/main/"


def slug(heading: str) -> str:
    """GitHub's heading anchor: lower case, punctuation dropped, spaces to hyphens."""
    h = re.sub(r"<[^>]+>", "", heading).strip().lower()
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def anchors(text: str) -> set[str]:
    out, seen, fence = set(HTML_ID.findall(text)), {}, False
    for line in text.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        m = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if m and not fence:
            s = slug(re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", m.group(1)))
            n = seen.get(s, 0)
            out.add(s if n == 0 else f"{s}-{n}")
            seen[s] = n + 1
    return out


def _files(root: Path) -> list[str]:
    try:
        files = subprocess.run(["git", "ls-files", "*.md"], cwd=root, capture_output=True, text=True,
                               check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        files = [p.relative_to(root).as_posix() for p in root.rglob("*.md")]
    priv = root / "exploratory"
    if priv.exists():
        files += sorted(p.relative_to(root).as_posix() for p in priv.rglob("*.md")
                        if "/sessions/" not in p.as_posix())
    return [f for f in files if not f.startswith(SKIP_DIRS)]


def check(root: Path) -> list[str]:
    problems, cache = [], {}
    for rel in _files(root):
        text = (root / rel).read_text(errors="replace")
        fence = False
        for n, line in enumerate(text.split("\n"), 1):
            if line.lstrip().startswith(("```", "~~~")):
                fence = not fence
            if fence or line.startswith("    "):
                continue
            for m in LINK.finditer(line):
                target = m.group(2)
                for blob, base in ((PUBLIC_BLOB, root), (PRIVATE_BLOB, root / "exploratory" / "..")):
                    if target.startswith(blob):
                        fpath = target[len(blob):].partition("#")[0]
                        if base.exists() and (blob == PUBLIC_BLOB or (root / "exploratory").exists()) \
                                and fpath and not (base / fpath).exists():
                            problems.append(f"{rel}:{n}: missing file {target}")
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                    continue
                path, _, frag = target.partition("#")
                dest = (root / rel).parent / path if path else root / rel
                try:
                    dest_rel = dest.resolve().relative_to(root.resolve()).as_posix() if path else rel
                except ValueError:   # inside the private checkout (exploratory/ is a link to it)
                    dest_rel = None
                if path and not dest.exists() and dest_rel and dest_rel.startswith("exploratory/") \
                        and not (root / "exploratory").exists():
                    continue   # private files are not in the public checkout (CI)
                if path and not dest.exists():
                    problems.append(f"{rel}:{n}: missing file {path}")
                    continue
                if frag and dest.is_file() and dest.suffix == ".md":
                    key = dest.resolve()
                    if key not in cache:
                        cache[key] = anchors(dest.read_text(errors="replace"))
                    if frag.lower() not in cache[key] and frag not in cache[key]:
                        problems.append(f"{rel}:{n}: no section #{frag} in {dest_rel or path}")
    return problems


OUTSIDE_PAGES = ("README.md",)   # the landing page's links to outside sites (author, 26 Dec 2026)


def outside_links(root: Path) -> list[tuple[str, str]]:
    """(page, url) for every link to an outside site on the pages above, GitHub's own excluded."""
    out = []
    for page in OUTSIDE_PAGES:
        for url in re.findall(r"\]\((https?://[^)\s]+)\)", (root / page).read_text()):
            if not re.match(r"https://(github\.com|raw\.githubusercontent\.com|pagagne\.github\.io)/", url) and (page, url) not in out:
                out.append((page, url))
    return out


def external(root: Path, get=None) -> tuple[list[str], list[str]]:
    """Open each outside link once. Broken (gone or unreachable) fails the run; a site that refuses
    automated readers (401, 403, 429, 5xx) is only noted, never worked around."""
    import requests
    from .collect.http import UA
    get = get or (lambda u: requests.get(u, headers={"User-Agent": UA}, timeout=30, allow_redirects=True, stream=True))
    broken, refused = [], []
    for page, url in outside_links(root):
        try:
            with get(url) as r:
                code = r.status_code
        except Exception as e:  # noqa: BLE001
            broken.append(f"{page}: {url} ({type(e).__name__})")
            continue
        if code in (404, 410):
            broken.append(f"{page}: {url} (HTTP {code})")
        elif code >= 400:
            refused.append(f"{page}: {url} (HTTP {code}; refuses automated readers or is down; not worked around)")
    return broken, refused


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "external"])
    a = ap.parse_args(argv)
    if a.cmd == "external":
        broken, refused = external(_repo_root())
        for r in refused:
            print("note: " + r)
        for b in broken:
            print("BROKEN: " + b)
        if broken:
            print(f"{len(broken)} outside link(s) on the landing page are broken: replace them", file=sys.stderr)
            return 1
        print(f"Outside links on the landing page answer ({len(outside_links(_repo_root()))} checked)")
        return 0
    res = check(_repo_root())
    for r in res:
        print(r)
    if res:
        print(f"{len(res)} broken cross-references", file=sys.stderr)
        return 1
    print("Every cross-reference lands")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
