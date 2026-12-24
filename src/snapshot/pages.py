"""The public pages and the landing source (24 Dec 2026).

Before the flip every generated block (schedule table, credits, workflow timetable, ring gap lists)
sat in README.md, and README.md was also the text that Publish results composes the three public
pages from. At the flip (Publish results, report "switch") README.md becomes the shorter landing
page, so its full hand-written text is kept as the landing source, LANDING_SOURCE.md (repository
root, so its links read the same): every later publish composes from it. The builders update their
blocks in the source, then copy each block onto the public page that shows it (results.md for the
schedule, appendix.md for credits and workflows, README.md for the ring gap lists), with links made
absolute the way the publish makes them. Before the flip the source does not exist and README.md is
both.
"""
from __future__ import annotations

from pathlib import Path

PAGES = ("README.md", "results.md", "appendix.md")
SOURCE = "LANDING_SOURCE.md"


def source_path(root: Path) -> Path:
    """The text the public pages are composed from: the landing source after the flip, else README.md."""
    p = root / SOURCE
    return p if p.exists() else root / "README.md"


def pages_with(root: Path, marker: str) -> list[Path]:
    """Where a builder writes its block: the landing source after the flip, else README.md."""
    return [source_path(root)]


def _published(root: Path, begin: str) -> list[Path]:
    if not (root / SOURCE).exists():
        return []
    return [root / n for n in PAGES if (root / n).exists() and begin in (root / n).read_text()]


def _block(text: str, begin: str, end: str) -> tuple[int, int] | None:
    if begin not in text or end not in text:
        return None
    a = text.index(begin)
    return a, text.index(end, a) + len(end)


def synced(root: Path, page: Path, begin: str, end: str, src: str | None = None) -> str:
    """The page with its block replaced by the source's block, links made public."""
    from .golive import public_readme
    src = source_path(root).read_text() if src is None else src
    text = page.read_text()
    s, p = _block(src, begin, end), _block(text, begin, end)
    if not s or not p:
        return text
    return text[:p[0]] + public_readme(src[s[0]:s[1]]) + text[p[1]:]


def sync_blocks(root: Path, begin: str, end: str) -> list[str]:
    """Copy the source's block onto each public page showing it (after the flip); names changed."""
    out = []
    for page in _published(root, begin):
        new = synced(root, page, begin, end)
        if new != page.read_text():
            page.write_text(new)
            out.append(page.name)
    return out


def stale_blocks(root: Path, begin: str, end: str) -> list[str]:
    """Public pages whose block differs from the source's (after the flip)."""
    return [p.name for p in _published(root, begin) if synced(root, p, begin, end) != p.read_text()]


def page_with(root: Path, marker: str) -> Path:
    """The first public page that contains `marker` (README.md if none does)."""
    for name in PAGES:
        p = root / name
        if p.exists() and marker in p.read_text():
            return p
    return root / "README.md"
