"""The public pages and the landing source (24 Dec 2026).

Before the flip every generated block (schedule table, credits, workflow timetable, ring gap lists)
sat in README.md, and README.md was also the text that Publish results composes the three public
pages from. At the flip (Publish results, report "switch") README.md becomes the shorter landing
page, so its full hand-written text is kept as the landing source, config/landing_source.md: every
later publish composes from it, and the builders keep their blocks current in it as well as on the
public page that shows them (results.md for the schedule, appendix.md for credits and workflows).
Before the flip the source does not exist and README.md is the source.
"""
from __future__ import annotations

from pathlib import Path

PAGES = ("README.md", "results.md", "appendix.md")
SOURCE = "config/landing_source.md"


def source_path(root: Path) -> Path:
    """The text the public pages are composed from: the landing source after the flip, else README.md."""
    p = root / SOURCE
    return p if p.exists() else root / "README.md"


def pages_with(root: Path, marker: str) -> list[Path]:
    """Every file that holds a generated block with `marker`: the landing source (after the flip)
    and each public page showing it. README.md alone before the flip."""
    out = [p for p in [root / SOURCE] + [root / n for n in PAGES] if p.exists() and marker in p.read_text()]
    return out or [root / "README.md"]


def page_with(root: Path, marker: str) -> Path:
    """The first public page that contains `marker` (README.md if none does)."""
    for name in PAGES:
        p = root / name
        if p.exists() and marker in p.read_text():
            return p
    return root / "README.md"
