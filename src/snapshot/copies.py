"""Keep every copy of a study document in step with its source (author's request, 29 Nov 2026).

Many documents have copies outside the repository: Claude project docs, Claude artifacts (HTML
pages), Google Docs. A copy goes stale silently when its source changes. This tool keeps a
manifest of every copy with the fingerprint (git blob hash) of the source at the moment the copy
was last brought into step, and reports which copies are now behind.

The manifest lives in the private repository (it names private artifact links):
exploratory/docs/artifacts/copies.yaml. A source path starting with "private:" is in the private
repository; any other path is in this public repository.

    python -m snapshot.copies check  [--manifest PATH] [--public DIR] [--private DIR]
    python -m snapshot.copies mark SOURCE [COPY]   # after updating a copy: record today's fingerprint
    python -m snapshot.copies table                # rewrite the live-copies list in the artifacts README

`table` writes the list of live copies into exploratory/docs/artifacts/README.md between the
lines <!-- copies:start --> and <!-- copies:end --> (manual section 8.1), so the README always
matches the manifest; `check` also reports when that list is out of date.

`check` prints one line per copy (OK, STALE, NEVER MARKED, SOURCE MISSING) and exits 1 when any
copy is stale, never marked or has lost its source, so the morning report and the sync review can
name what needs re-uploading. It never changes a copy itself: uploading is done by the primary
chat (project docs, artifacts) or the author (Google Docs).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import sys
from pathlib import Path

import yaml

DEFAULT_PUBLIC = Path("/home/claude/internet-security-snapshot")
DEFAULT_PRIVATE = Path("/home/claude/snapshot-manual")
MANIFEST = "exploratory/docs/artifacts/copies.yaml"


def blob_hash(path: Path) -> str | None:
    """Git's blob fingerprint of the file's current contents, computed directly (no git needed,
    so it also works in the study's container; same value as `git hash-object`)."""
    if not path.is_file():
        return None
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def source_path(src: str, public: Path, private: Path) -> Path:
    return private / src[len("private:"):] if src.startswith("private:") else public / src


def load(manifest: Path) -> dict:
    data = yaml.safe_load(manifest.read_text()) or {}
    data.setdefault("copies", [])
    return data


def status(entry: dict, public: Path, private: Path) -> str:
    h = blob_hash(source_path(entry["source"], public, private))
    if h is None:
        return "SOURCE MISSING"
    if not entry.get("synced_sha"):
        return "NEVER MARKED"
    return "OK" if entry["synced_sha"] == h else "STALE"


START, END = "<!-- copies:start -->", "<!-- copies:end -->"


def _where(e: dict) -> str:
    src = e["source"]
    return f"`{src[8:]}` (private)" if src.startswith("private:") else f"`{src}`"


def _copy(e: dict) -> str:
    c = e["copy"]
    return f"[{c}]({e['url']})" if e.get("url") else c


def render(data: dict) -> str:
    rows = [f"- {_where(e)} → {_copy(e)}. Kept by {e.get('keeper', '?')}; last in step {e.get('synced_on') or 'never'}."
            for e in data["copies"]]
    return "\n".join([START, *rows, END])


def _readme_block(readme: Path) -> str | None:
    if not readme.is_file():
        return None
    t = readme.read_text()
    if START not in t or END not in t:
        return None
    return t[t.index(START): t.index(END) + len(END)]


def table(manifest: Path) -> int:
    readme = manifest.parent / "README.md"
    block = _readme_block(readme)
    if block is None:
        print(f"{readme} has no {START} ... {END} block", file=sys.stderr)
        return 2
    readme.write_text(readme.read_text().replace(block, render(load(manifest))))
    print(f"wrote {len(load(manifest)['copies'])} copies into {readme}")
    return 0


def check(manifest: Path, public: Path, private: Path) -> int:
    data = load(manifest)
    bad = 0
    block = _readme_block(manifest.parent / "README.md")
    if block is not None and block != render(data):
        bad += 1
        print("STALE           artifacts README list (run: python -m snapshot.copies table)")
    for e in data["copies"]:
        s = status(e, public, private)
        bad += s != "OK"
        when = e.get("synced_on") or "never"
        print(f"{s:15} {e['source']}  ->  {e['copy']}  (last in step: {when}; kept by {e.get('keeper', '?')})")
    print(f"{len(data['copies'])} copies, {bad} need attention")
    return 1 if bad else 0


def mark(manifest: Path, public: Path, private: Path, source: str, copy: str | None,
         today: dt.date | None = None) -> int:
    data = load(manifest)
    hits = [e for e in data["copies"] if e["source"] == source and (copy is None or e["copy"] == copy)]
    if not hits:
        print(f"no copy of {source}" + (f" named {copy}" if copy else "") + " in the manifest", file=sys.stderr)
        return 2
    h = blob_hash(source_path(source, public, private))
    if h is None:
        print(f"source {source} not found", file=sys.stderr)
        return 2
    for e in hits:
        e["synced_sha"] = h
        e["synced_on"] = (today or dt.date.today()).isoformat()
    manifest.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100))
    readme = manifest.parent / "README.md"
    block = _readme_block(readme)
    if block is not None:  # keep the README list (manual 8.1) in step with the manifest
        readme.write_text(readme.read_text().replace(block, render(data)))
    print(f"marked {len(hits)} cop{'y' if len(hits) == 1 else 'ies'} of {source} as in step")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="snapshot.copies", description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["check", "mark", "table"])
    ap.add_argument("source", nargs="?")
    ap.add_argument("copy", nargs="?")
    ap.add_argument("--public", type=Path, default=DEFAULT_PUBLIC)
    ap.add_argument("--private", type=Path, default=DEFAULT_PRIVATE)
    ap.add_argument("--manifest", type=Path)
    a = ap.parse_args(argv)
    manifest = a.manifest or (a.private / MANIFEST)
    if not manifest.is_file():
        print(f"manifest not found: {manifest} (the private repository holds it)", file=sys.stderr)
        return 2
    if a.cmd == "check":
        return check(manifest, a.public, a.private)
    if a.cmd == "table":
        return table(manifest)
    if not a.source:
        ap.error("mark needs SOURCE")
    return mark(manifest, a.public, a.private, a.source, a.copy)


if __name__ == "__main__":
    sys.exit(main())
