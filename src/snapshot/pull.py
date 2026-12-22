"""Quarterly pull: fetch sources, freeze outputs, write the manifest.

Usage:
    python -m snapshot.pull                       # previous quarter, run inferred from today
    python -m snapshot.pull --quarter 2026Q4 --run provisional
    python -m snapshot.pull --sources kev,cve --out data/raw

Run type: pulls in January/April/July/October are 'provisional'; pulls in
February/May/August/November are 'final' (Section 2 of the pre-registration).
Any other month is a 'dry-run'.
"""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path

import json
import os

import pandas as pd

from . import sources as switches
from .collect import apnic, cve, epss, http, kev, nvd, radar, ransomware, sec, shadowserver, vulncheck
from .util import Manifest, Quarter, utcnow

SOURCES = ("kev", "cve", "nvd", "epss", "sec", "radar", "ransomware", "vulncheck", "apnic", "shadowserver")
# Set by main(): the quarter being pulled, the last day with complete data, EPSS step.
CTX: dict = {}


def infer_run(today: dt.date) -> str:
    if today.month in (1, 4, 7, 10):
        return "provisional"
    if today.month in (2, 5, 8, 11):
        return "final"
    return "dry-run"


def infer_quarter(today: dt.date) -> Quarter:
    """Provisional and final runs both happen in the following quarter, so the
    quarter being measured is always the most recent one that has ended."""
    return Quarter.previous_to(today)


def pull_kev(out: Path, manifest: Manifest, work: Path) -> None:
    repo = work / "kev-data"
    sha = kev.clone(repo)
    dest = out / "kev"
    dest.mkdir(parents=True, exist_ok=True)
    raw = dest / kev.CATALOG
    shutil.copyfile(repo / kev.CATALOG, raw)
    manifest.add_file("cisa_kev", raw, f"cisagov/kev-data@{sha}")
    table = kev.build_table(repo)
    pq = dest / "kev_entries.parquet"
    table.to_parquet(pq, index=False)
    manifest.add_file("cisa_kev", pq, f"cisagov/kev-data@{sha}", note=f"{len(table)} entries")


def pull_cve(out: Path, manifest: Manifest, work: Path) -> None:
    repo = work / "cvelistV5"
    sha = cve.clone(repo)
    dest = out / "cve"
    dest.mkdir(parents=True, exist_ok=True)
    table = cve.build_table(repo)
    pq = dest / "cve_records.parquet"
    table.to_parquet(pq, index=False)
    manifest.add_file(
        "cve_org",
        pq,
        f"CVEProject/cvelistV5@{sha}",
        note=f"{len(table)} records; raw JSON pinned by commit, not copied",
    )


def _window() -> tuple[dt.date, dt.date]:
    q: Quarter = CTX["quarter"]
    return q.start, min(q.end, CTX["yesterday"])


def pull_nvd(out: Path, manifest: Manifest, work: Path) -> None:
    start, end = _window()
    try:
        table, how = nvd.from_mirror(start, end, work)
    except Exception as exc:
        print(f"[pull] nvd mirror failed ({type(exc).__name__}: {exc}); falling back to NVD's feed files")
        table, versions = nvd.from_feeds(start, end)
        how = "NVD JSON 2.0 feeds " + ", ".join(versions)
    dest = out / "nvd"
    dest.mkdir(parents=True, exist_ok=True)
    pq = dest / "nvd_cves.parquet"
    table.to_parquet(pq, index=False)
    manifest.add_file("nvd", pq, how,
                      note=f"{len(table)} CVEs published {start}..{end}; key={'yes' if os.environ.get('NVD_API_KEY') else 'no'}")


def pull_epss(out: Path, manifest: Manifest, work: Path) -> None:
    q: Quarter = CTX["quarter"]
    # Follow-up runs past the quarter end so cohort CVEs get up to 90 days of scores.
    end = min(q.end + dt.timedelta(days=92), CTX["yesterday"])
    table, notes, models = epss.build_table(q.start, end, min_year=q.start.year - 1, step_days=CTX["epss_step"])
    dest = out / "epss"
    dest.mkdir(parents=True, exist_ok=True)
    pq = dest / "epss_scores.parquet"
    table.to_parquet(pq, index=False)
    days = table["date"].nunique() if len(table) else 0
    model_versions = sorted({m.split(",")[0].replace("model_version:", "") for m in models})
    manifest.add_file("epss", pq, f"FIRST EPSS model {', '.join(model_versions) or 'n/a'}",
                      status="ok" if not notes else "partial",
                      note=f"{days} days {q.start}..{end}, step {CTX['epss_step']}d; CVE IDs from {q.start.year - 1} on; {len(notes)} day(s) missing")
    for n in notes:
        manifest.add_gap("epss", n)


def pull_sec(out: Path, manifest: Manifest, work: Path) -> None:
    start, end = _window()
    table = sec.filings_105(start, end)
    print(f"[pull] sec search diagnostics: {json.dumps(sec.DIAG)}")
    regs = sec.registrant_count()
    dest = out / "sec"
    dest.mkdir(parents=True, exist_ok=True)
    pq = dest / "sec_8k_item105.parquet"
    table.to_parquet(pq, index=False)
    summary = dest / "sec_summary.json"
    summary.write_text(json.dumps({
        "window": [start.isoformat(), end.isoformat()],
        "filings_item_1_05": int(len(table)),
        "original_8k": int((table["form"] == "8-K").sum()) if len(table) else 0,
        "registrants_company_tickers": regs,
        "search_diagnostics": sec.DIAG,
        "per_1000_registrants": round(1000 * int((table["form"] == "8-K").sum()) / regs, 3) if regs and len(table) else 0.0,
    }, indent=2))
    manifest.add_file("sec_edgar", pq, f"EDGAR full-text search, retrieved {utcnow()}", note=f"{len(table)} filings")
    try:                                           # T6(b) since 22 Dec 2026: Items 1.05, 8.01, 7.01, filtered
        cyber = sec.filings_cyber(start, end)
    except Exception as exc:                       # the Item 1.05 table above is kept either way
        manifest.add_gap("sec_edgar", f"cyber-incident 8-K search failed: {type(exc).__name__}: {exc}")
        return
    pq2 = dest / "sec_8k_cyber.parquet"
    cyber.to_parquet(pq2, index=False)
    n_cyber = int(cyber["counted"].sum()) if len(cyber) else 0
    failed = sec.DIAG.get("cyber_failed_queries") or []
    manifest.add_file("sec_edgar", pq2, f"EDGAR full-text search and filing text, retrieved {utcnow()}",
                      status="ok" if not failed else "partial",
                      note=f"{n_cyber} counted cyber-incident 8-Ks of {len(cyber)} matched"
                           + (f"; {len(failed)} search(es) failed" if failed else ""))
    for f in failed:
        manifest.add_gap("sec_edgar", f"cyber-incident search failed: {f}")
    manifest.add_file("sec_edgar", summary, f"company_tickers.json, retrieved {utcnow()}", note=f"{regs} registrants")


def pull_radar(out: Path, manifest: Manifest, work: Path) -> None:
    start, end = _window()
    dest = out / "radar"
    dest.mkdir(parents=True, exist_ok=True)
    for name, data in radar.fetch(start, end).items():
        path = dest / f"{name}.json"
        path.write_text(json.dumps(data, indent=1))
        manifest.add_file("cloudflare_radar", path, f"Radar API, retrieved {utcnow()}")


def pull_ransomware(out: Path, manifest: Manifest, work: Path) -> None:
    start, end = _window()
    months, d = [], start.replace(day=1)
    while d <= end:
        months.append((d.year, d.month))
        d = (d + dt.timedelta(days=32)).replace(day=1)
    table = ransomware.build_table(months)
    dest = out / "ransomware"
    dest.mkdir(parents=True, exist_ok=True)
    pq = dest / "ransomware_counts.parquet"
    table.to_parquet(pq, index=False)
    # No figures in the note: the manifest is published with the run report, and nothing
    # derived from ransomware.live is published before its permission (config/sources.yaml).
    manifest.add_file("ransomware_live", pq, f"ransomware.live API, retrieved {utcnow()}",
                      note=f"aggregate counts only, no victim names; {len(table)} rows")


def pull_vulncheck(out: Path, manifest: Manifest, work: Path) -> None:
    """VulnCheck KEV (permission 11 Nov 2026: attribution only). The per-CVE table is kept out of
    every public output (config/sources.yaml raw_public: false; snapshot.private); the raw backup
    is not kept at all, only the table the study needs."""
    blob, meta = vulncheck.download()
    table = vulncheck.build_table(vulncheck.records(blob))
    dest = out / "vulncheck"
    dest.mkdir(parents=True, exist_ok=True)
    pq = dest / "vulncheck_kev.parquet"
    table.to_parquet(pq, index=False)
    manifest.add_file("vulncheck_kev", pq, f"VulnCheck backup {meta.get('filename')} (sha256 {meta.get('sha256')}), "
                      f"retrieved {utcnow()}", note="kept privately; derived statistics only are published, credited VulnCheck KEV")


def pull_apnic(out: Path, manifest: Manifest, work: Path) -> None:
    """APNIC Labs per-country DNSSEC and RPKI figures (exploratory X20; leave granted 1 Nov 2026,
    ticket 00177078: credit APNIC Labs, figures as published). Kept out of the public run download
    (config/sources.yaml raw_public: false) because X20 is exploratory; no figures in the note."""
    dest = out / "apnic"
    dest.mkdir(parents=True, exist_ok=True)
    q: Quarter = CTX["quarter"]
    # The whole quarter (author, 19 Nov 2026). APNIC publishes about two days behind, so the
    # quarter is complete from the second day after it ends (the provisional run).
    end = q.end if CTX["yesterday"] - dt.timedelta(days=1) >= q.end else None
    for measure, table in apnic.fetch(end).items():
        pq = dest / f"apnic_{measure}_by_country.parquet"
        table.to_parquet(pq, index=False)
        w = table.iloc[0]
        manifest.add_file("apnic_labs", pq, f"stats.labs.apnic.net/{measure} world-map table, retrieved {utcnow()}",
                          note=f"{len(table)} countries; {w['window_days']}-day {w['window_kind']} "
                               f"{w['window_start']}..{w['window_end']}"
                               + ("" if end else " (quarter not over: latest data)")
                               + (f"; series not read for {len(table.attrs.get('missing', []))}" if table.attrs.get("missing") else "")
                               + f"; {apnic.CREDIT}")


def pull_shadowserver(out: Path, manifest: Manifest, work: Path) -> None:
    """Shadowserver (permission 29 Nov 2026, ticket z25efzfv: by script, non-commercial, cite
    Shadowserver), through its documented API only. The quarter's named CVEs are those CISA first
    listed in the quarter (the race list), read from this run's KEV table. Until
    config/shadowserver.yaml lists a query, only discovery runs. Kept private (raw_public false);
    no figures in the note."""
    key, secret = shadowserver.credentials()
    dest = out / "shadowserver"
    dest.mkdir(parents=True, exist_ok=True)
    queries = shadowserver.load_queries()
    if not queries:
        info = shadowserver.discover(key, secret)
        p = dest / "shadowserver_discovery.json"
        p.write_text(json.dumps(info, indent=1, default=str))
        manifest.add_file("shadowserver", p, f"Shadowserver API discovery, retrieved {utcnow()}",
                          note="discovery only: no query configured yet (config/shadowserver.yaml); " + shadowserver.CREDIT)
        return
    q: Quarter = CTX["quarter"]
    kev_pq = out / "kev" / "kev_entries.parquet"
    if not kev_pq.is_file():
        raise RuntimeError("the KEV table is missing from this run, so the quarter's CVE list is unknown")
    k = pd.read_parquet(kev_pq, columns=["cve_id", "date_added"])
    d = pd.to_datetime(k["date_added"], utc=True, errors="coerce").dt.date
    cves = sorted(k.loc[(d >= q.start) & (d <= q.end), "cve_id"].dropna().unique())
    end = min(q.end, CTX["yesterday"])
    table, summary = shadowserver.fetch(cves, q.start.isoformat(), end.isoformat(), key=key, secret=secret)
    pq = dest / "shadowserver_stats.parquet"
    table.to_parquet(pq, index=False)
    manifest.add_file("shadowserver", pq, f"Shadowserver API, {summary['calls']} calls, retrieved {utcnow()}",
                      note=f"kept privately; {summary['errors']} call errors; "
                           f"{summary['host_fields_dropped']} host-level fields dropped; {shadowserver.CREDIT}")


PULLERS = {"kev": pull_kev, "cve": pull_cve, "nvd": pull_nvd, "epss": pull_epss,
           "sec": pull_sec, "radar": pull_radar, "ransomware": pull_ransomware, "vulncheck": pull_vulncheck,
           "apnic": pull_apnic, "shadowserver": pull_shadowserver}


def _annotate(level: str, source: str, text: str) -> None:
    """On GitHub Actions, post a public run annotation per source (status and duration)."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        msg = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::{level} title=pull {source}::{msg}", flush=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quarter", help="e.g. 2026Q4 (default: previous quarter)")
    ap.add_argument("--run", choices=["provisional", "final", "dry-run"], help="default: inferred from today")
    ap.add_argument("--sources", default="", help=f"comma list from {SOURCES} (default: all whose "
                    "switch in config/sources.yaml is on)")
    ap.add_argument("--out", default="data/raw", help="output root")
    ap.add_argument("--epss-step", type=int, default=1, help="days between EPSS samples (default 1 = daily)")
    args = ap.parse_args(argv)

    today = dt.datetime.now(dt.timezone.utc).date()
    run = args.run or infer_run(today)
    quarter = Quarter.parse(args.quarter) if args.quarter else infer_quarter(today)
    CTX.update(quarter=quarter, yesterday=today - dt.timedelta(days=1), epss_step=args.epss_step)
    out = Path(args.out) / str(quarter) / run
    out.mkdir(parents=True, exist_ok=True)
    manifest = Manifest(quarter, run, out)
    manifest.switches = {k: {f: v[f] for f in ("permission", "collect", "publish")}
                         for k, v in switches.load().items()}
    off = switches.disabled_pulls()
    names = [s.strip() for s in args.sources.split(",") if s.strip()] or list(SOURCES)
    for name in names:
        if name not in PULLERS:
            print(f"unknown source: {name}", file=sys.stderr)
            return 2

    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            if name in off:  # switched off in config/sources.yaml: recorded, not a gap
                print(f"[pull] {name}: switched off in config/sources.yaml; skipped")
                _annotate("notice", name, "switched off in config/sources.yaml; not collected")
                continue
            print(f"[pull] {name} -> {out}")
            t0 = time.monotonic()
            http.PUSHBACK.clear()
            try:
                PULLERS[name](out, manifest, Path(tmp))
                _annotate("notice", name, f"ok in {time.monotonic() - t0:.0f}s")
            except Exception as exc:  # recorded as a gap, never silently skipped
                failures += 1
                traceback.print_exc()
                manifest.add_gap(name, f"{type(exc).__name__}: {exc}")
                _annotate("error", name, f"gap after {time.monotonic() - t0:.0f}s: {type(exc).__name__}: {str(exc)[:500]}")
            if http.PUSHBACK:  # 429/403 replies: an early sign of throttling or a block
                manifest.pushback[name] = dict(http.PUSHBACK)
                print(f"[pull] {name} server pushback: {dict(http.PUSHBACK)}")
    path = manifest.write()
    print(f"[pull] manifest: {path} ({failures} gap(s))")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
