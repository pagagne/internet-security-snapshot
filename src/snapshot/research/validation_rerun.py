"""Research task: re-run the validation (pre-registration Section 11) with VulnCheck KEV dates
(schedule item validation-rerun, issue #103; added 17 Nov 2026).

The 17 Nov run passed 4 of 5 cases with T_exploit = the CISA KEV date for every case, because
VulnCheck was not yet collected. VulnCheck KEV was first collected in the 1 Dec 2026 dry run.
This task reads the current VulnCheck KEV backup (token from the VULNCHECK_TOKEN secret) and
CISA's KEV catalog (cisagov/kev-data), takes T_exploit = the earliest of the two listing dates
(the registered definition; Shadowserver still awaited), and compares with the reference file
using snapshot.validate.compare. The author's blind fix dates (review/validation-decisions.csv,
16 Nov) are used unchanged.

Writes result.csv and summary.md: only the reference CVEs' dates (attribution: VulnCheck KEV).

    python -m snapshot.research.validation_rerun --out DIR
"""
from __future__ import annotations

import argparse
import csv
import tempfile
from pathlib import Path

import pandas as pd

from snapshot import validate
from snapshot.collect import kev, vulncheck

REF = Path("prereg/ground_truth_reference.csv")
DECISIONS = Path("review/validation-decisions.csv")


def _day(col: pd.Series) -> pd.Series:
    """Calendar dates (UTC) as naive timestamps at midnight."""
    return pd.to_datetime(col, utc=True).dt.tz_convert(None).dt.normalize()


def events(ref_ids: list[str], cisa: pd.DataFrame, vc: pd.DataFrame, decisions: Path) -> pd.DataFrame:
    dec = {r["cve_id"]: r for r in csv.DictReader(open(decisions, newline=""))}
    rows = []
    for cve in ref_ids:
        d = dec.get(cve, {})
        fix = d.get("fix_date") or None
        k = cisa.loc[cisa["cve_id"] == cve, "date"].min() if len(cisa) else None
        v = vc.loc[vc["cve_id"] == cve, "date"].min() if len(vc) else None
        k = None if k is None or pd.isna(k) else pd.Timestamp(k)
        v = None if v is None or pd.isna(v) else pd.Timestamp(v)
        dates = [x for x in (k, v) if x is not None]
        x = min(dates) if dates else None
        src = "none" if x is None else ("vulncheck_kev" if v is not None and x == v and (k is None or v < k) else "cisa_kev")
        rows.append({"cve_id": cve, "t_patch": pd.Timestamp(fix) if fix else None,
                     "t_patch_source": "author" if fix else f"author:{d.get('fix_status', 'none')}",
                     "t_kev": k, "t_exploit": x, "t_exploit_source": src,
                     "cisa_kev_date": k.date() if k is not None else None, "vulncheck_kev_date": v.date() if v is not None else None})
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--start")   # accepted for the research workflow; unused
    ap.add_argument("--end")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    ref_ids = [r["cve_id"] for r in csv.DictReader(open(REF, newline=""))]

    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "kev-data"
        kev.clone(repo)
        cat = kev.catalog_table(repo)
    cisa = pd.DataFrame({"cve_id": cat["cve_id"], "date": _day(cat["date_added"])})

    blob, _meta = vulncheck.download()
    vc = vulncheck.exploit_rows(vulncheck.build_table(vulncheck.records(blob)))
    vc = vc.assign(date=_day(vc["date"]))

    ev = events(ref_ids, cisa, vc, DECISIONS)
    df, s = validate.compare(REF, ev)
    df.to_csv(a.out / "result.csv", index=False)
    ev.to_csv(a.out / "events.csv", index=False)
    lines = ["# Validation re-run with VulnCheck KEV dates", "",
             f"Result: {'PASS' if s['pass'] else 'FAIL'}, {s['passed']} of {s['cases']} cases; failed: {s['failed_cases']}", "",
             "Exploitation date used per CVE (earliest of CISA KEV and VulnCheck KEV):", ""]
    for _, r in ev.iterrows():
        lines.append(f"- {r['cve_id']}: CISA KEV {r['cisa_kev_date']}, VulnCheck KEV {r['vulncheck_kev_date']}, used {r['t_exploit_source']}")
    lines += ["", "Rows:", "", df.to_string(index=False), "", "Data: VulnCheck KEV (attribution: VulnCheck); CISA KEV."]
    (a.out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:3]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
