"""Which public page holds a generated block (24 Dec 2026).

Before the flip every generated block (schedule table, credits, workflow timetable) sat in
README.md. After the flip (Publish results, report "switch") the landing page is shorter and the
blocks live on results.md (schedule) and appendix.md (credits, workflows). The builders and checks
find the block wherever it is, so they work on both sides of the flip.
"""
from __future__ import annotations

from pathlib import Path

PAGES = ("README.md", "results.md", "appendix.md")


def page_with(root: Path, marker: str) -> Path:
    """The first public page that contains `marker` (README.md if none does)."""
    for name in PAGES:
        p = root / name
        if p.exists() and marker in p.read_text():
            return p
    return root / "README.md"
