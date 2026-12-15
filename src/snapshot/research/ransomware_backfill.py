"""Exploratory: the study's own monthly ransomware leak-site series back to 2023 (author, 15 Dec 2026:
"Yes, backfill").

For each month from --start to --end, one call to ransomware.live's api-pro endpoint with the
author's token, reduced in memory to counts (all, by group, by country, by sector) by the same code
as the quarterly pull (collect.ransomware.aggregate): no victim name, domain, URL or description is
ever written. Calls are 30 minutes apart (the study's rule). Output: research-out/ransomware_history.csv
(month, dimension, value, count), saved privately; the report's monthly chart reads the totals.
Never scored.
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import pandas as pd

from ..collect.ransomware import CREDIT, build_table


def months(start: dt.date, end: dt.date) -> list[tuple[int, int]]:
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", type=Path, default=Path("research-out"))
    ap.add_argument("--pause", type=float, default=1800.0)
    a = ap.parse_args(argv)
    ms = months(dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.end))
    if len(ms) > 11:
        raise SystemExit("at most 11 months per run (30-minute spacing inside the 6-hour limit)")
    a.out.mkdir(parents=True, exist_ok=True)
    df = build_table(ms, pause=a.pause)
    df.to_csv(a.out / "ransomware_history.csv", index=False)
    tot = df[df["dimension"] == "all"]
    (a.out / "README.md").write_text(
        f"# Ransomware leak-site posts, {ms[0][0]}-{ms[0][1]:02d} to {ms[-1][0]}-{ms[-1][1]:02d}\n\n"
        + "\n".join(f"- {r.month}: {int(r['count']):,}" for _, r in tot.iterrows())
        + f"\n\nCounts only. {CREDIT}. Exploratory, never scored.\n")
    print(f"{len(ms)} months written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
