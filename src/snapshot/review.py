"""Monthly cohort draw over real data and the author's review list.

    python -m snapshot.review --cve data/raw/2026Q3/dry-run/cve/cve_records.parquet \
        --months 2026-07 2026-08 2026-09 --out review/2026Q3.csv

For each month: eligible CVEs (cohort_rules.yaml), one pick per slot by the seeded
random draw (snapshot.cohort). Slots a and b need no judgment. For slots c and d the
review list shows the top three in draw order: mark them in order until one is "yes";
rows after the first "yes" are ignored, so a "no" never needs a second round. Every
pick's fix date is pre-filled (snapshot.fixdates) with its source; the author confirms or
corrects it. Separately, every distinct AI-credit text in the
period is listed once for the T7 check.
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import pandas as pd

from .classify import lab_name_only, product_category
from .cohort import draw_order
from .fixdates import prefill
from .autoaccept import auto_accept, spot_check
from .util import Quarter, load_config

BACKUPS = 3
CARRIED: dict[str, str] = {}   # credit texts carried over from earlier decisions (last run)
RETEST_N = 20                    # earlier author decisions shown again, unmarked, each quarter
                                 # (5 until 24 Oct 2026; 20 supports consistency of at least 89% if all match)


def eligible(cve: pd.DataFrame, month: str) -> pd.DataFrame:
    el = load_config("cohort_rules.yaml")["eligibility"]
    d = cve.copy()
    d["date_published"] = pd.to_datetime(d["date_published"], utc=True, errors="coerce")
    sev = d["cvss_severity"].fillna("").str.upper()
    m = (d["state"] == "PUBLISHED") & (d["date_published"].dt.strftime("%Y-%m") == month) \
        & (d["date_published"].dt.day <= el["publish_day_max"]) \
        & ((d["cvss_base"] >= el["min_cvss_base"]) | (sev == "CRITICAL"))
    e = d[m].copy()
    e["slot"] = e["affected"].map(lambda a: product_category(list(a)))
    e["ai_candidate"] = e["ai_credit_terms"].map(lambda x: len(x) > 0)
    return e


def _links(r) -> list[str]:
    fix = list(r.get("fix_links", []) if r.get("fix_links") is not None else [])
    ref = list(r.get("ref_links", []) if r.get("ref_links") is not None else [])
    return (fix if len(fix) else ref)[:3]


def _links_all(r) -> list[str]:
    out = []
    for key in ("fix_links", "ref_links"):
        v = r.get(key)
        if v is not None:
            out += [u for u in list(v) if u not in out]
    return out


def _row(month, slot, rank, r, task, question):
    fix_date, fix_source = prefill(_links_all(r), str(r["date_published"]))
    return {
        "month": month, "slot": slot, "draw_rank": rank, "cve_id": r["cve_id"],
        "product": "; ".join(list(r["affected"])[:2]), "cvss": r["cvss_base"],
        "published": str(r["date_published"])[:10], "task": task, "question": question,
        "credit": " | ".join(list(r["credit_values"])[:3]),
        "links": " ".join(_links(r)),
        "answer": "", "patch_date": fix_date, "patch_source": fix_source, "notes": "",
    }


def month_rows(cve: pd.DataFrame, month: str) -> tuple[list[dict], dict]:
    e = eligible(cve, month)
    taken, rows, stats = set(), [], {"month": month}
    pools = {"a_edge": e[e.slot == "a_edge"], "b_web_collab": e[e.slot == "b_web_collab"],
             "c_other": e[e.slot == "c_other"], "d_ai_credited": e[e.ai_candidate]}
    for slot, pool in pools.items():
        stats[slot] = len(pool)
        order = [c for c in draw_order(month, slot, pool["cve_id"]) if c not in taken]
        if not order:
            rows.append({"month": month, "slot": slot, "draw_rank": "", "cve_id": "(empty)", "task": "none",
                         "question": "No eligible CVE this month; slot stays empty."})
            continue
        by_id = pool.set_index("cve_id")
        if slot in ("a_edge", "b_web_collab"):
            r = by_id.loc[order[0]].copy(); r["cve_id"] = order[0]
            rows.append(_row(month, slot, 1, r, "patch_date", "Find the vendor's fix date."))
            taken.add(order[0])
        else:
            q = ("Is this product reachable from the internet in normal use? If yes, also find the fix date."
                 if slot == "c_other" else
                 "Did an AI tool take part in finding this flaw (per the credit)? If yes, also find the fix date.")
            for i, cid in enumerate(order[:BACKUPS], 1):
                r = by_id.loc[cid].copy(); r["cve_id"] = cid
                rows.append(_row(month, slot, i, r, "yes_no_then_patch_date", q))
            taken.add(order[0])  # provisional; a "no" releases it to the next rank
    return rows, stats


def credit_rows(cve: pd.DataFrame, months: list[str], already: dict[str, str] | None = None) -> list[dict]:
    """One row per distinct AI-credit text. Texts already decided in an earlier scored
    batch (review/decisions.csv) are carried over and not asked again."""
    d = cve.copy()
    d["m"] = pd.to_datetime(d["date_published"], utc=True, errors="coerce").dt.strftime("%Y-%m")
    d = d[d["m"].isin(months) & d["ai_credit_terms"].map(lambda x: len(x) > 0)]
    groups = {}
    for _, r in d.iterrows():
        key = " | ".join(list(r["credit_values"]))
        g = groups.setdefault(key, {"n": 0, "terms": list(r["ai_credit_terms"]), "example": r["cve_id"], "ids": [], "types": set()})
        g["types"].update(list(r["credit_types"]) if r.get("credit_types") is not None else [])
        g["n"] += 1
        if len(g["ids"]) < 5:
            g["ids"].append(r["cve_id"])
    already = already or {}
    CARRIED.clear()
    CARRIED.update({k: already[k[:300]] for k in groups if k[:300] in already})
    groups = {k: g for k, g in groups.items() if k[:300] not in already}
    rules = {k: auto_accept(k, g["types"]) for k, g in groups.items()}
    spots = spot_check([k for k, r in rules.items() if r], seed=f"spot|{','.join(months)}")
    return [{"month": ",".join(months), "slot": "T7", "draw_rank": "", "cve_id": g["example"],
             "task": ("auto_accept" if rules[k] and k not in spots else "ai_credit"),
             "auto_rule": rules[k] or "", "spot_check": k in spots,
             "question": f"Does this credit say an AI tool took part? Applies to {g['n']} CVE(s)."
             + (" Lab name only: counts as AI involvement unless it is a name collision or a non-AI company." if lab_name_only(g["terms"]) else ""),
             "credit": k[:300], "terms": "; ".join(g["terms"]), "examples": " ".join(g["ids"]),
             "answer": "", "notes": ""} for k, g in sorted(groups.items(), key=lambda x: -x[1]["n"])]


def retest_rows(cve: pd.DataFrame, earlier: list[dict], months: list[str]) -> list[dict]:
    """Review rows that show earlier decisions again, unmarked, looking like any other item.

    Fix-date items show the pre-fill the author saw the first time, never the earlier answer.
    """
    by_id = cve.set_index("cve_id") if "cve_id" in cve else None
    out = []
    for d in earlier:
        if d["kind"] == "credit":
            # carry the CVE the credit was first seen on, so the card looks like any other
            # (a blank CVE list showed "Covers 0 CVEs" and gave the re-shown item away; 5 Dec 2026)
            cid = d.get("cve_id", "")
            out.append({"month": ",".join(months), "slot": "T7", "draw_rank": "", "cve_id": cid, "task": "ai_credit",
                        "retest": True, "auto_rule": "", "spot_check": False,
                        "question": "Does this credit say an AI tool took part?" + (" Applies to 1 CVE(s)." if cid else ""),
                        "credit": d["credit"], "terms": "", "examples": cid})
            continue
        cid = d["cve_id"]
        if by_id is None or cid not in by_id.index:
            continue
        rec = by_id.loc[cid].copy(); rec["cve_id"] = cid
        if d["kind"] == "fix":
            row = _row(d.get("month", ""), d.get("slot", ""), d.get("rank", "") or 1, rec, "patch_date", "Find the vendor's fix date.")
        else:  # slot_c
            row = _row(d.get("month", ""), "c_other", 1, rec, "yes_no_then_patch_date",
                       "Is this product reachable from the internet in normal use? If yes, also find the fix date.")
        if d.get("prefill_date"):
            row["patch_date"], row["patch_source"] = d["prefill_date"], d.get("prefill_source", "")
        row["retest"] = True
        out.append(row)
    return out


def race_rows(cve: pd.DataFrame, kev: pd.DataFrame, quarter: str, pause: float = 0.3) -> list[dict]:
    """The race list (option a, decided 23 Oct 2026): every flaw first added to CISA KEV in the
    quarter, with its fix date pre-filled by snapshot.fixdates.prefill_exploited (vendor sources,
    OSV fixing commits, deps.dev releases, dated advisory links, the CVE disclosure date) for the
    author to confirm or correct. Built into the pull on 1 Nov 2026 (quality check finding)."""
    import time
    from .fixdates import prefill_exploited
    q = Quarter.parse(quarter)
    qs, qe = pd.Timestamp(q.start), pd.Timestamp(q.end) + pd.Timedelta(days=1)
    added = pd.to_datetime(kev["date_added"], utc=True, errors="coerce").dt.tz_localize(None)
    kq = kev[(added >= qs) & (added < qe)].assign(added_ts=added)
    recs = cve.set_index("cve_id")
    lst = lambda x: [] if x is None or (isinstance(x, float) and pd.isna(x)) else list(x)
    rows = []
    for k in kq.sort_values(["added_ts", "cve_id"]).itertuples():
        r = recs.loc[k.cve_id] if k.cve_id in recs.index else None
        if isinstance(r, pd.DataFrame):
            r = r.iloc[0]
        refs = (lst(r.get("fix_links")) + lst(r.get("ref_links"))) if r is not None else []
        pub = str(r["date_published"])[:10] if r is not None and pd.notna(r["date_published"]) else ""
        dp = r.get("date_public") if r is not None else None
        dp = str(dp)[:10] if dp is not None and pd.notna(dp) else ""
        d, src, hand = prefill_exploited(k.cve_id, refs, str(getattr(k, "vendor", "") or ""), pub or str(k.added_ts)[:10], dp)
        rows.append({"month": str(k.added_ts)[:7], "slot": "race", "draw_rank": "", "cve_id": k.cve_id,
                     "product": f"{getattr(k, 'vendor', '')} {getattr(k, 'product', '')}".strip(), "published": pub,
                     "task": "patch_date",
                     "question": f"Race list: when was the fix first available? (attacked by {str(k.added_ts)[:10]}, CISA KEV)"
                                 + (" Check this one." if hand else ""),
                     "links": " ".join(refs[:3]), "answer": "", "patch_date": d, "patch_source": src, "notes": ""})
        time.sleep(pause)
    return rows


EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def mask_emails(text: str) -> str:
    """The name part of an email address is hidden; the domain stays, because it can show where a
    finder works (author, 1 Dec 2026)."""
    def one(m):
        a = m.group(0)
        if a.lower().endswith(("noreply.github.com", "@example.org", "@example.com")):
            return a
        return "[name removed]@" + a.split("@", 1)[1]
    return EMAIL.sub(one, text)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cve", required=True, type=Path)
    ap.add_argument("--months", nargs="+", help="YYYY-MM months (or use --quarter)")
    ap.add_argument("--quarter", help="e.g. 2026Q3: its three months")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--kev", type=Path, help="kev_entries.parquet: adds the race list (every flaw first added to KEV)")
    ap.add_argument("--decisions", type=Path, default=Path("review/decisions.csv"),
                    help="earlier scored decisions; decided credit texts are not asked again")
    a = ap.parse_args(argv)
    if a.quarter and not a.months:
        q = Quarter.parse(a.quarter)
        a.months = [f"{q.start.year}-{q.start.month + i:02d}" for i in range(3)]
    if not a.months:
        ap.error("give --months or --quarter")
    cve = pd.read_parquet(a.cve)
    rows, stats = [], []
    for m in a.months:
        r, s = month_rows(cve, m)
        rows += r; stats.append(s)
    from .decisions import decided_credits, no_fix_rechecks, retest_items
    for r in no_fix_rechecks(a.decisions, a.months[-1]):
        rows.append({"month": r["month"], "slot": r["slot"], "draw_rank": r["rank"], "cve_id": r["cve_id"],
                     "task": "patch_date", "question": f"Re-check: no fix found on {r['checked_on']}. Has the vendor released one?",
                     "patch_date": "", "patch_source": f"no fix yet as of {r['checked_on']}"})
    rows += credit_rows(cve, a.months, decided_credits(a.decisions))
    rows += retest_rows(cve, retest_items(a.decisions, RETEST_N, seed=",".join(a.months)), a.months)
    if a.kev and a.kev.exists() and a.quarter:
        rows += race_rows(cve, pd.read_parquet(a.kev), a.quarter)
    if CARRIED:
        print(f"{len(CARRIED)} credit texts carried over from earlier decisions")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["month", "slot", "draw_rank", "cve_id", "product", "cvss", "published", "task", "question",
              "credit", "terms", "examples", "auto_rule", "spot_check", "retest", "links", "answer", "patch_date", "patch_source", "notes"]
    # Contact details stay out of every copy (1 Dec 2026, privacy issue #109): credit texts copied
    # from CVE records can carry reporters' email addresses; the list (published in the run report
    # and the public data download) never does.
    rows = [{k: mask_emails(v) if isinstance(v, str) else v for k, v in r.items()} for r in rows]
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print(pd.DataFrame(stats).to_string(index=False))
    print(pd.DataFrame(rows)["task"].value_counts().to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
