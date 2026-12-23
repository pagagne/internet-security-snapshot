"""Shared helpers for the gap collectors (author, 23 Dec 2026: fill the gray ring slices X7, X15
and X19 with research tasks run outside the quarterly pull). Not a task itself.

kev_table(): the current CISA KEV catalogue from a shallow clone of cisagov/kev-data (the same
repository the quarterly pull reads), one row per CVE with the date it was added.
quarter(): the calendar quarter of a date, as "2026Q4".
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import pandas as pd

from ..collect.kev import CATALOG, REPO_URL, catalog_table


def kev_table() -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "kev"
        subprocess.run(["git", "clone", "-q", "--depth", "1", REPO_URL, str(repo)], check=True)
        if not (repo / CATALOG).exists():
            raise SystemExit("KEV catalogue missing from the clone")
        t = catalog_table(repo)
    t["date_added"] = pd.to_datetime(t["date_added"], errors="coerce", utc=True)
    return t[["cve_id", "vendor", "product", "date_added"]]


def quarter(d) -> str:
    d = pd.Timestamp(d)
    return f"{d.year}Q{(d.month - 1) // 3 + 1}" if pd.notna(d) else ""
