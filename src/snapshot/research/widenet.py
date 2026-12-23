"""Wide-net T1(a), first wave (author, 22 Dec 2026; docs/BUILD_OUT.md item 64). Exploratory.

For the flaws CISA added to its known-exploited list between --start and --end, find earlier or
better-sourced dates from sources that need no new permission:

- Microsoft's Security Update Guide (CVRF API, public, no key): the release date of the fix, and
  "Exploited: Yes" at release, which puts the first attack on or before that date.
- inthewild.io (Apache 2.0): the earliest dated report of exploitation for each CVE.

(GreyNoise and vendors' CSAF advisories follow. GreyNoise defined its timeline field on 23 Dec 2026:
first_known_published_date is when public evidence of exploitation became available, as recorded
by third-party sources; not a GreyNoise sighting, not an exploit publication date, not necessarily
when exploitation began. So it is at most a corroborating first-report date, never a first-attack
date; GreyNoise has no per-CVE first-observed date.)

Per flaw it records the KEV date, each source's date with its basis, and the wide-net attack date
(the earliest); the summary says how many flaws get an earlier date and by how many days, and how
many get a Microsoft fix date. Results are private (exploratory); nothing here decides a label.

    python -m snapshot.research.widenet --start 2026-10-01 --end 2026-12-21 --out DIR
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import time
from pathlib import Path
from statistics import median

import requests

UA = "InternetSecuritySnapshot/1.0 (non-commercial research; internetsecuritysnapshot@gmail.com)"
KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
MSRC = "https://api.msrc.microsoft.com/cvrf/v3.0/cvrf/{month}"
ITW = "https://inthewild.io/api/exploited"
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _get(url: str, **kw):
    for i in range(3):
        try:
            r = requests.get(url, timeout=90, headers={"User-Agent": UA, "Accept": "application/json"}, **kw)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError):
            if i == 2:
                return None
            time.sleep(5 * (i + 1))


def kev_between(start: str, end: str) -> list[dict]:
    data = _get(KEV) or {}
    return [{"cve": v["cveID"], "kev_date": v["dateAdded"], "vendor": v.get("vendorProject", "")}
            for v in data.get("vulnerabilities", []) if start <= v.get("dateAdded", "") <= end]


def msrc_month(month: str) -> dict[str, dict]:
    """CVE -> {release_date, exploited} for one Patch Tuesday document (e.g. '2026-Oct')."""
    doc = _get(MSRC.format(month=month)) or {}
    out = {}
    for v in doc.get("Vulnerability") or []:
        cve = v.get("CVE")
        if not cve:
            continue
        dates = [r.get("Date", "")[:10] for r in v.get("RevisionHistory") or [] if r.get("Date")]
        exploited = any(re.search(r"Exploited:\s*Yes", str(t.get("Description", {}).get("Value", "")), re.I)
                        for t in v.get("Threats") or [])
        out[cve] = {"release_date": min(dates) if dates else "", "exploited": exploited}
    return out


def msrc_window(start: str, end: str) -> dict[str, dict]:
    """Microsoft documents from three months before start to end (fixes precede listings)."""
    d0, d1 = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    y, m = d0.year, d0.month - 3
    while m < 1:
        y, m = y - 1, m + 12
    out: dict[str, dict] = {}
    while (y, m) <= (d1.year, d1.month):
        for cve, row in msrc_month(f"{y}-{MONTHS[m - 1]}").items():
            out.setdefault(cve, row)
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return out


def inthewild_earliest() -> dict[str, str]:
    """CVE -> earliest dated exploitation report, from the inthewild.io export (shape checked loosely)."""
    data = _get(ITW)
    out: dict[str, str] = {}
    rows = data if isinstance(data, list) else (data or {}).get("data") or []
    for r in rows:
        if not isinstance(r, dict):
            continue
        cve = r.get("id") or r.get("cve") or r.get("vulnerability")
        when = [str(r.get(k))[:10] for k in ("earliestReport", "timeStamp", "timestamp", "reported", "date") if r.get(k)]
        for rep in r.get("reports") or r.get("exploitations") or []:
            if isinstance(rep, dict):
                when += [str(rep.get(k))[:10] for k in ("timeStamp", "timestamp", "date") if rep.get(k)]
        when = [w for w in when if re.match(r"\d{4}-\d\d-\d\d$", w)]
        if cve and when:
            out[cve] = min(min(when), out.get(cve, "9999"))
    return out


def combine(kev: list[dict], ms: dict[str, dict], itw: dict[str, str]) -> list[dict]:
    rows = []
    for k in kev:
        c = k["cve"]
        cand = [(k["kev_date"], "CISA listing")]
        m = ms.get(c)
        if m and m["exploited"] and m["release_date"]:
            cand.append((m["release_date"], "Microsoft: exploited at release"))
        if itw.get(c):
            cand.append((itw[c], "inthewild.io report"))
        d, basis = min(cand)
        rows.append({"cve": c, "vendor": k["vendor"], "kev_date": k["kev_date"],
                     "ms_release": (m or {}).get("release_date", ""), "ms_exploited": (m or {}).get("exploited", ""),
                     "inthewild": itw.get(c, ""), "wide_attack_date": d, "wide_basis": basis,
                     "days_earlier": (dt.date.fromisoformat(k["kev_date"]) - dt.date.fromisoformat(d)).days})
    return rows


def summary(rows: list[dict], start: str, end: str, n_ms: int, n_itw: int) -> list[str]:
    earlier = [r["days_earlier"] for r in rows if r["days_earlier"] > 0]
    by = {}
    for r in rows:
        if r["days_earlier"] > 0:
            by[r["wide_basis"]] = by.get(r["wide_basis"], 0) + 1
    return [f"# Wide-net T1(a) test, KEV additions {start} to {end}", "",
            f"- Flaws listed: {len(rows)}; Microsoft CVEs read: {n_ms}; inthewild.io CVEs with a dated report: {n_itw}.",
            f"- Flaws with an earlier attack date than the listing: {len(earlier)}"
            + (f"; median {median(earlier)} days earlier" if earlier else "") + ".",
            "- Earlier date by source: " + (", ".join(f"{k} {v}" for k, v in sorted(by.items())) or "none") + ".",
            f"- Microsoft fix dates found: {sum(1 for r in rows if r['ms_release'])}.",
            "", "Exploratory (build-out item 64); nothing here decides a label. Sensor dates would be attempts, "
            "not attacks; none are used in this first wave."]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", type=Path, default=Path("research-out"))
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    kev = kev_between(a.start, a.end)
    ms = msrc_window(a.start, a.end)
    itw = inthewild_earliest()
    rows = combine(kev, ms, itw)
    if rows:
        with open(a.out / "widenet.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    (a.out / "README.md").write_text("\n".join(summary(rows, a.start, a.end, len(ms), len(itw))) + "\n")
    print(f"{len(rows)} flaws; {len(ms)} Microsoft CVEs; {len(itw)} inthewild CVEs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
