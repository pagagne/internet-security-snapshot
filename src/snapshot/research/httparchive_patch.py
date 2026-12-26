"""X27 web patch adoption (HTTP Archive), quarterly reading (26 Dec 2026). Exploratory.

Reads the PHP version counts that the BigQuery check workflow (task httparchive_quarterly)
saves from HTTP Archive's monthly crawl (mobile, home pages only) and works out, for each crawl,
the share of sites on a supported PHP branch that run a release at or above the one fixing the
quarter's watch case. The first case is PHP2Shell (CVE-2026-109618/109619), fixed 21 Oct 2026
in 8.5.12, 8.4.27, 8.3.36 and 8.2.35; the older branches' backport numbers were not published
in a form the study can check, so they are left out and counted separately.

Small print the report repeats: HTTP Archive sees only sites that announce their PHP version
(under a third of PHP home pages do), each monthly crawl starts on the 1st and takes a few
days, and the crawl of the 1st is the first reading after a fix released late in the previous month.

    python -m snapshot.research.httparchive_patch versions.csv --out DIR
"""
from __future__ import annotations

import argparse
import csv
import re
from datetime import date
from pathlib import Path

CASES = {
    "PHP2Shell": {"fixed": date(2026, 10, 21),
                  "releases": {"8.5": 12, "8.4": 27, "8.3": 36, "8.2": 35}},
}
VERSION = re.compile(r"^(\d+)\.(\d+)\.(\d+)")


def classify(version: str, releases: dict[str, int]) -> str:
    m = VERSION.match(version or "")
    if not m:
        return "no version"
    branch, patch = f"{m[1]}.{m[2]}", int(m[3])
    if branch not in releases:
        return "other branch"
    return "fixed" if patch >= releases[branch] else "not fixed"


def summarise(rows: list[dict], case: str = "PHP2Shell") -> list[dict]:
    spec = CASES[case]
    out: dict[str, dict] = {}
    for r in rows:
        crawl = r["crawl"][:10]
        b = out.setdefault(crawl, {"crawl": crawl, "fixed": 0, "not fixed": 0,
                                   "other branch": 0, "no version": 0})
        b[classify(r["version"], spec["releases"])] += int(r["pages"])
    result = []
    for crawl in sorted(out):
        b = out[crawl]
        watched = b["fixed"] + b["not fixed"]
        days = (date.fromisoformat(crawl) - spec["fixed"]).days
        result.append({"case": case, "crawl": crawl, "days_after_fix": days,
                       "sites_on_watched_branches": watched, "fixed": b["fixed"],
                       "share_fixed": round(b["fixed"] / watched, 4) if watched else "",
                       "other_branch": b["other branch"], "no_version": b["no version"]})
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("versions", help="CSV with columns crawl, version, pages")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    lines = [ln for ln in Path(a.versions).read_text().splitlines() if not ln.startswith("Waiting")]
    rows = list(csv.DictReader(lines))
    res = summarise(rows)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "php2shell_adoption.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]) if res else ["case"])
        w.writeheader()
        w.writerows(res)
    print(f"{len(res)} crawls summarised (results saved privately)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
