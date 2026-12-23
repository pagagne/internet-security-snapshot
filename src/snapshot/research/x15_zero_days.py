"""X15 reading: zero-day check against Project Zero's list (author, 23 Dec 2026, card "Autonomy
now + three collectors"; exploratory, private, never scored).

Reads Google Project Zero's public "0day In the Wild" sheet (the same reader the 25 Oct KEV-lag
back-test used) and joins it to CISA KEV: for each quarter, KEV additions that Project Zero also
lists as zero-days in the wild. The share that the study's own race measure (X10) classes as
exploited on or before the fix is computed later in the private evaluation, which holds the fix
dates; this task only collects.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from . import kev_lag
from .kevlite import kev_table, quarter

CVE = re.compile(r"CVE-\d{4}-\d{4,7}", re.I)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start"); ap.add_argument("--end")   # accepted for the research workflow; unused
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    p0 = kev_lag.p0()
    cve_col = next((c for c in p0.columns if "cve" in c.lower()), None)
    rows = []
    if cve_col:
        for _, r in p0.iterrows():
            for c in CVE.findall(str(r[cve_col])):
                rows.append({"cve_id": c.upper(), "p0_tab": r.get("tab", "")})
    p = pd.DataFrame(rows, columns=["cve_id", "p0_tab"]).drop_duplicates("cve_id")
    kev = kev_table()
    t = kev.merge(p, on="cve_id", how="left")
    t["in_p0"] = t["p0_tab"].notna()
    t["kev_quarter"] = t["date_added"].map(quarter)
    t = t[t["date_added"] >= pd.Timestamp("2023-01-01", tz="UTC")]
    t.to_csv(a.out / "x15_zero_days.csv", index=False)
    L = ["# X15: KEV additions on Project Zero's zero-day list (exploratory, private)", "",
         f"Project Zero CVEs read: {len(p)}; notes: " + " | ".join(kev_lag.NOTES[:6]), "",
         "Per quarter of KEV listing: additions / also on Project Zero's list", ""]
    for q, g in t.groupby("kev_quarter"):
        L.append(f"- {q}: {len(g)} / {int(g['in_p0'].sum())}")
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print(f"x15 done: {len(p)} Project Zero CVEs, {int(t['in_p0'].sum())} matched to KEV since 2023")
    return 0 if len(p) else 1


if __name__ == "__main__":
    raise SystemExit(main())
