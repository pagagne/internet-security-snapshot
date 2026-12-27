"""Data quality report for one frozen bundle (data/raw/<quarter>/<run>).

Checks completeness, agreement between sources, whether the cohort rules can be
applied, reporting delays, harm-data cleanliness and the AI-credit review load. It
reports rates and counts about the data, never study results, and nothing in it
feeds a label.

    python -m snapshot.quality data/raw/2026Q3/dry-run
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

import pandas as pd

from .classify import lab_name_only, product_category, unmatched_ai_signals
from . import sources as switches
from .util import Quarter, load_config


def pct(n, d) -> str:
    return f"{100 * n / d:.1f}%" if d else "n/a"


def _read(path: Path) -> pd.DataFrame | None:
    return pd.read_parquet(path) if path.exists() else None


def _has_names(affected) -> bool:
    """True if any vendor|product entry has a real name (not blank or 'n/a')."""
    junk = {"", "n/a", "na", "unknown", "-"}
    return any(any(part.strip().lower() not in junk for part in str(x).split("|")) for x in affected)


def _utc(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, utc=True, errors="coerce")


NVD_API = "https://services.nvd.nist.gov/rest/json/cves/2.0"
COUNT_TOLERANCE = 0.05   # flag when our count and NVD's differ by more than 5% (author, 1 Nov 2026)


def nvd_published_count(start: dt.date, end: dt.date, pause: float = 7.0) -> int | None:
    """Independent count of CVEs published in [start, end] (rejected excluded), from the NVD API
    (one light request; the API allows windows up to 120 days). None if it cannot be read."""
    import os
    import time
    import requests
    from .collect.http import UA
    params = {"pubStartDate": f"{start}T00:00:00.000", "pubEndDate": f"{end}T23:59:59.999",
              "noRejected": "", "resultsPerPage": 1}
    headers = {"User-Agent": UA}
    if os.environ.get("NVD_API_KEY"):
        headers["apiKey"] = os.environ["NVD_API_KEY"]
    for attempt in range(3):
        try:
            time.sleep(pause)
            r = requests.get(NVD_API, params=params, headers=headers, timeout=90)
            if r.ok:
                return int(r.json().get("totalResults"))
        except Exception:  # noqa: BLE001
            pass
    return None


def count_check(cve: pd.DataFrame, q, years: int = 4, nvd=None) -> tuple[list[str], dict]:
    """I5 cross-check, part of every pull (author, 1 Nov 2026): CVE records published in this
    quarter and the same quarter of earlier years, from our bundle and independently from NVD.
    The NVD lookup runs only when SNAPSHOT_COUNT_CHECK=1 (set by the pull workflow), so tests and
    offline rebuilds make no network requests."""
    import os
    if nvd is None:
        nvd = nvd_published_count if os.environ.get("SNAPSHOT_COUNT_CHECK") == "1" else (lambda s, e: None)
    pub = cve[cve["state"] == "PUBLISHED"]
    d = _utc(pub["date_published"])
    rows, flags = [], []
    for k in range(years - 1, -1, -1):
        s, e = dt.date(q.start.year - k, q.start.month, q.start.day), dt.date(q.end.year - k, q.end.month, q.end.day)
        ours = int(((d >= pd.Timestamp(s, tz="UTC")) & (d < pd.Timestamp(e, tz="UTC") + pd.Timedelta(days=1))).sum())
        theirs = nvd(s, e)
        diff = None if not theirs else round((ours - theirs) / theirs, 3)
        if diff is not None and abs(diff) > COUNT_TOLERANCE:
            flags.append(f"{s.year}: ours {ours:,}, NVD {theirs:,} ({diff:+.1%})")
        rows.append({"year": s.year, "ours": ours, "nvd": theirs, "diff": diff})
    L = ["## 2b. Published-count cross-check (I5)", "",
         "CVE records published in this quarter and the same quarter of earlier years: our count from the "
         "CVE List against NVD's own count for the same dates (rejected records excluded). A difference over "
         f"{COUNT_TOLERANCE:.0%} is flagged; dates can differ by a day between the two.", "",
         "| Year | Our count | NVD count | Difference |", "|---|---|---|---|"]
    L += [f"| {r['year']} | {r['ours']:,} | {r['nvd'] if r['nvd'] is None else format(r['nvd'], ',')} | "
          f"{'-' if r['diff'] is None else format(r['diff'], '+.1%')} |" for r in rows]
    if all(r["nvd"] is None for r in rows):
        verdict = "- **Not checked:** NVD's counts were not fetched (offline rebuild, or the lookup failed)."
    elif flags:
        verdict = "- **Flagged:** " + "; ".join(flags)
    else:
        verdict = "- Counts agree within tolerance" + ("" if all(r["nvd"] is not None for r in rows) else " where NVD gave a count") + "."
    L += ["", verdict, ""]
    return L, {"rows": rows, "flags": flags, "checked": any(r["nvd"] is not None for r in rows)}


def build(bundle: Path) -> tuple[str, dict]:
    man = json.loads((bundle / "manifest.json").read_text())
    q = Quarter.parse(man["quarter"])
    qs, qe = pd.Timestamp(q.start, tz="UTC"), pd.Timestamp(q.end, tz="UTC") + pd.Timedelta(days=1)
    L: list[str] = [f"# Data quality: {q} ({man['run']})", ""]
    M: dict = {"quarter": str(q), "run": man["run"]}

    # 1. Completeness ------------------------------------------------------------
    # One row per file (a source can deliver several), so the file is named (deep dive, 17 Dec 2026).
    L += ["## 1. Sources", "", "| Source | File | Status | Note |", "|---|---|---|---|"]
    for e in man["files"]:
        L.append(f"| {e['source']} | {e.get('file_path', '')} | {e['status']} | {(e.get('note') or '')[:140]} |")
    M["gaps"] = [e["source"] for e in man["files"] if e["status"] != "ok"]
    L.append("")
    pb = man.get("server_pushback")
    if pb is not None:  # manifests from 27 Oct 2026 on record 429/403 replies per source
        if pb:
            L.append("**Server pushback** (\"too many requests\" 429 or \"forbidden\" 403 replies; an early "
                     "sign of throttling or a block):")
            for src, counts in pb.items():
                L.append(f"- {src}: " + ", ".join(f"{k} x{v}" for k, v in sorted(counts.items())))
        else:
            L.append("Server pushback: none (no 429 or 403 replies from any source).")
        L.append("")
    M["pushback"] = sum(sum(c.values()) for c in (pb or {}).values())

    cve = _read(bundle / "cve/cve_records.parquet")
    nvd = _read(bundle / "nvd/nvd_cves.parquet")
    kev = _read(bundle / "kev/kev_entries.parquet")

    qc = None
    if cve is not None:
        cve["date_published"] = _utc(cve["date_published"])
        qc = cve[(cve["state"] == "PUBLISHED") & (cve["date_published"] >= qs) & (cve["date_published"] < qe)].copy()
        n = len(qc)
        M["cve_published"] = n
        L += ["## 2. CVE records published in the quarter", "",
              f"- Published: **{n:,}**; rejected in the same window: {int(((cve['state'] == 'REJECTED') & (cve['date_published'] >= qs) & (cve['date_published'] < qe)).sum()):,}"]
        has_cvss = qc["cvss_base"].notna()
        has_cwe = qc["cwe_ids"].map(len) > 0
        has_aff = qc["affected"].map(_has_names)
        L += [f"- With a CVSS score in the CVE record: {pct(has_cvss.sum(), n)}",
              f"- With a CWE (weakness) ID: {pct(has_cwe.sum(), n)}; root cause 'other_unknown': {pct((qc['root_cause'] == 'other_unknown').sum(), n)}",
              f"- With vendor/product names: {pct(has_aff.sum(), n)}",
              f"- With CISA Vulnrichment (ADP): {pct(qc['has_cisa_adp'].sum(), n)}"]
        if "ssvc_exploitation" in qc:
            vc = qc["ssvc_exploitation"].fillna("none recorded").value_counts()
            L.append("- CISA exploitation status: " + ", ".join(f"{k} {v:,}" for k, v in vc.items()))
            lag = (_utc(qc["ssvc_timestamp"]) - qc["date_published"]).dt.total_seconds() / 86400
            if lag.notna().any():
                L.append(f"- Days from publication to CISA scoring: median {lag.median():.1f}, 90th percentile {lag.quantile(.9):.1f}")
        M.update(cvss_rate=float(has_cvss.mean()) if n else None, cwe_rate=float(has_cwe.mean()) if n else None)
        L.append("")
        try:
            cl, cm = count_check(cve, q)
            L += cl
            M["count_check"] = cm
        except Exception as exc:  # never hide the rest of the report
            L += ["## 2b. Published-count cross-check (I5)", "", f"- Not run: {type(exc).__name__}", ""]

    # 3. NVD agreement and delays -------------------------------------------------
    if nvd is not None and qc is not None:
        ids_c, ids_n = set(qc["cve_id"]), set(nvd["cve_id"])
        L += ["## 3. NVD compared with CVE.org", "",
              f"- NVD CVEs published in the window: {len(ids_n):,}; in both: {len(ids_c & ids_n):,}; CVE.org only: {len(ids_c - ids_n):,}; NVD only: {len(ids_n - ids_c):,}"]
        st = nvd["nvd_status"].value_counts()
        L.append("- NVD status: " + ", ".join(f"{k} {v:,}" for k, v in st.items()))
        nvd["pub_month"] = pd.to_datetime(nvd["nvd_published"], errors="coerce").dt.to_period("M").astype(str)
        by = nvd.groupby("pub_month")["nvd_status"].apply(lambda s: (s == "Analyzed").mean())
        L.append("- Share analyzed by NVD, by publication month: " + ", ".join(f"{m} {v:.0%}" for m, v in by.items()))
        j = qc.merge(nvd, on="cve_id", how="inner")
        nvd_score = j["nvd_cvss40"].fillna(j["nvd_cvss31"])
        fill = (j["cvss_base"].isna() & nvd_score.notna()).sum()
        both = j["cvss_base"].notna() & nvd_score.notna()
        diff = (j.loc[both, "cvss_base"] - nvd_score[both]).abs()
        L += [f"- CVE record has no CVSS but NVD does: {fill:,} (NVD could fill these)",
              f"- Both scored: {both.sum():,}; differ by 1.0 or more: {pct((diff >= 1).sum(), both.sum())}; cross the 8.0 line differently: {((j.loc[both, 'cvss_base'] >= 8) != (nvd_score[both] >= 8)).sum():,}"]
        no_aff = ~j["affected"].map(_has_names)
        L.append(f"- No product names in CVE record but NVD has CPE products: {(no_aff & (j['nvd_products'].map(len) > 0)).sum():,}")
        L.append("")

    # 4. KEV dates agree? -----------------------------------------------------------
    if kev is not None:
        L += ["## 4. CISA KEV dates across sources", "", f"- KEV entries: {len(kev):,}"]
        if nvd is not None:
            k = kev.merge(nvd[["cve_id", "nvd_kev_added"]].dropna(), on="cve_id")
            if len(k):
                kd = pd.to_datetime(k["date_added"], utc=True).dt.date
                nd = pd.to_datetime(k["nvd_kev_added"], utc=True).dt.date
                L.append(f"- In KEV and NVD with a KEV date: {len(k):,}; same date: {pct((kd == nd).sum(), len(k))}")
        if qc is not None and "ssvc_exploitation" in qc:
            kq = set(kev["cve_id"]) & set(qc["cve_id"])
            act = set(qc.loc[qc["ssvc_exploitation"] == "active", "cve_id"])
            L.append(f"- Quarter CVEs in KEV: {len(kq):,}; marked 'active' by CISA Vulnrichment: {len(act):,}; in both: {len(kq & act):,}")
        L.append("")

    # 5. Can the cohort rules be applied? -----------------------------------------
    if qc is not None and len(qc):
        el = load_config("cohort_rules.yaml")["eligibility"]
        sev = qc["cvss_severity"].fillna("").str.upper()
        elig = qc[((qc["cvss_base"] >= el["min_cvss_base"]) | (sev == "CRITICAL"))
                  & (qc["date_published"].dt.day <= el["publish_day_max"])].copy()
        elig["slot"] = elig["affected"].map(product_category) if len(elig) else pd.Series(dtype=str)
        elig["month"] = elig["date_published"].dt.strftime("%Y-%m") if len(elig) else pd.Series(dtype=str)
        L += ["## 5. Cohort pools (eligible CVEs per month)", "",
              "Slot c still needs the internet-facing hand check, slot d the AI-credit check.", ""]
        if len(elig):
            piv = elig.pivot_table(index="month", columns="slot", values="cve_id", aggfunc="count", fill_value=0)
            d = elig[elig["ai_credit_terms"].map(lambda x: len(x) > 0)].groupby("month").size()
            L += ["| Month | a edge | b web/collab | c other | d AI candidates |", "|---|---|---|---|---|"]
            for m in piv.index:
                L.append(f"| {m} | {piv.loc[m].get('a_edge', 0)} | {piv.loc[m].get('b_web_collab', 0)} | {piv.loc[m].get('c_other', 0):,} | {int(d.get(m, 0))} |")
            no_names = (~elig["affected"].map(_has_names)).sum()
            L += ["", f"- Eligible CVEs without product names (fall to slot c by default): {no_names:,} of {len(elig):,}", ""]
            M["pools"] = {m: {k: int(v) for k, v in piv.loc[m].items()} | {"d": int(d.get(m, 0))} for m in piv.index}
        else:
            L += ["- No eligible CVEs in this bundle.", ""]
        # X5 (flaws in AI software) is exploratory: never in this public report (author's rule,
        # 31 Oct 2026; section removed 1 Dec 2026). It is counted in the private repository.

        # 6. AI-credit review load
        cand = qc[qc["ai_credit_terms"].map(lambda x: len(x) > 0)]
        strings = {tuple(v) for v in cand["credit_values"]}
        unmatched = qc["credit_values"].map(lambda v: bool(unmatched_ai_signals(list(v)))).sum()
        L += ["## 6. AI-credit review load", "",
              f"- Candidates: {len(cand):,} ({pct(len(cand), len(qc))} of CVEs); distinct credit texts to review: {len(strings):,}",
              f"- Matched only on a lab name (stricter review): {cand['ai_credit_terms'].map(lab_name_only).sum():,}",
              f"- AI-looking credits matching no term (watchlist scan): {unmatched:,}", ""]

    # 7. EPSS ----------------------------------------------------------------------
    ep = _read(bundle / "epss/epss_scores.parquet")
    if ep is not None:
        days = pd.to_datetime(ep["date"]).dt.date.nunique()
        L += ["## 7. EPSS", "", f"- Days captured: {days}; rows: {len(ep):,}; file size: {(bundle / 'epss/epss_scores.parquet').stat().st_size / 1e6:.1f} MB"]
        if qc is not None and len(ep):
            last = ep[ep["date"] == ep["date"].max()]
            L.append(f"- Quarter CVEs with a score on the last day: {pct(len(set(qc['cve_id']) & set(last['cve'].astype(str))), len(qc))}")
        L.append("")

    # 8. Harm data -----------------------------------------------------------------
    rw = _read(bundle / "ransomware/ransomware_counts.parquet")
    if rw is not None and not switches.may_publish("ransomware_live"):
        # The quality report is public; figures wait for written permission.
        L += ["## 8. Ransomware leak-site counts (aggregates)", "",
              f"- Collected ({len(rw):,} aggregate rows); figures withheld until ransomware.live gives written permission (config/sources.yaml).", ""]
        rw = None
    if rw is not None:
        L += ["## 8. Ransomware leak-site counts (aggregates)", "",
              "_Source: ransomware.live (https://www.ransomware.live), used with permission; aggregate counts only._", ""]
        for m, g in rw.groupby("month"):
            tot = int(g.query("dimension == 'all'")["count"].sum())
            unk_c = int(g.query("dimension == 'country' and value in ['UNKNOWN', '']")["count"].sum())
            unk_s = int(g.query("dimension == 'sector' and value in ['unknown', 'Not Found', '']")["count"].sum())
            L.append(f"- {m}: {tot:,} postings, {g.query('dimension == \"group\"').shape[0]} groups; unknown country {pct(unk_c, tot)}, unknown sector {pct(unk_s, tot)}")
        L.append("")
    sec = bundle / "sec/sec_summary.json"
    if sec.exists():
        s = json.loads(sec.read_text())
        L += ["## 9. SEC 8-K Item 1.05", "", f"- {s['filings_item_1_05']} filings ({s['original_8k']} original 8-Ks) against {s['registrants_company_tickers']:,} registrants: {s['per_1000_registrants']} per 1,000"]
        for sq, d in (s.get("search_diagnostics") or {}).items():
            L.append(f"- Search {sq}: {d.get('total_hits')} hits, {d.get('hits_read')} read, forms {d.get('forms')}, with Item 1.05: {d.get('with_item_1_05')}")
        L.append("")
    radar = sorted((bundle / "radar").glob("*.json")) if (bundle / "radar").exists() else []
    if radar:
        L += ["## 10. Cloudflare Radar", ""]
        for p in radar:
            ok = json.loads(p.read_text()).get("success")
            L.append(f"- {p.stem}: {'ok' if ok else 'error'}")
        L.append("")
    M["counts"], M["fields"] = source_counts(bundle)
    M["window_fraction"] = window_fraction(q, man)
    return "\n".join(L), M


# Fields each source must keep providing; a missing or all-empty field is flagged.
EXPECTED_FIELDS = {
    "cve/cve_records.parquet": ["cve_id", "state", "date_published", "cvss_base", "cwe_ids", "affected",
                                "credit_values", "has_cisa_adp", "ssvc_exploitation"],
    "nvd/nvd_cves.parquet": ["cve_id", "nvd_published", "nvd_status", "nvd_cvss31", "nvd_cwe_ids", "nvd_products"],
    "kev/kev_entries.parquet": ["cve_id", "date_added", "vendor", "product"],
    "epss/epss_scores.parquet": ["cve", "date", "epss", "percentile"],
    "sec/sec_8k_item105.parquet": ["accession", "form", "file_date", "items"],
    "ransomware/ransomware_counts.parquet": ["month", "dimension", "value", "count"],
}
DROP_FLAG = 0.5   # flag a count that falls below half (or more than doubles) the previous run's


def source_counts(bundle: Path) -> tuple[dict, dict]:
    counts, fields = {}, {}
    for rel, cols in EXPECTED_FIELDS.items():
        p = bundle / rel
        if not p.exists():
            continue
        df = pd.read_parquet(p)
        counts[rel] = len(df)
        fields[rel] = {c: ("missing" if c not in df.columns else "empty" if df[c].isna().all() else "ok") for c in cols}
    # Sources kept privately leave their row counts behind (snapshot.private, 19 Nov 2026)
    pc = bundle / "private_counts.json"
    if pc.exists():
        for rel, n in json.loads(pc.read_text()).items():
            counts.setdefault(rel, int(n))
    radar = bundle / "radar"
    if radar.exists():
        counts["radar/series_ok"] = sum(1 for f in radar.glob("*.json") if json.loads(f.read_text()).get("success"))
    return counts, fields


def drift_section(metrics: dict, previous: dict | None) -> list[str]:
    L = ["## 11. Drift checks", ""]
    flags = []
    for rel, cols in (metrics.get("fields") or {}).items():
        for c, st in cols.items():
            if st != "ok":
                flags.append(f"**{rel}: field `{c}` is {st}** (source format may have changed)")
    if previous:
        prev_counts = previous.get("counts") or {}
        same_q = previous.get("quarter") == metrics.get("quarter")
        for rel, n in (metrics.get("counts") or {}).items():
            p = prev_counts.get(rel)
            if p in (None, 0):
                continue
            ratio = n / p
            if same_q and (ratio < DROP_FLAG or ratio > 1 / DROP_FLAG):
                flags.append(f"**{rel}: {n:,} rows vs {p:,} in the previous run of {previous.get('quarter')}**")
            elif not same_q and n == 0:
                flags.append(f"**{rel}: 0 rows** (previous run had {p:,})")
        for src in metrics.get("gaps", []):
            if src not in (previous.get("gaps") or []):
                flags.append(f"**{src}: gap this run, ok in the previous run**")
        L.append(f"Compared with the previous run ({previous.get('quarter')} {previous.get('run')}).")
    else:
        L.append("No previous run to compare with; field checks only.")
    L += [""] + ([f"- {f}" for f in flags] if flags else ["- No drift flagged."]) + [""]
    metrics["drift_flags"] = flags
    return L


# Row counts against history (risk R9, watch-list W1; schedule item risk-r9-row-check).
# Each source's rows are compared with the average of the last four quarters before this one:
# the latest run per quarter (final, then provisional, then dry run) from the run reports, plus
# backfilled counts in config/row_history.yaml for quarters without a run. Window-based sources
# are prorated to the share of the quarter this run covers. Zero rows, or below half the average
# (when the average is at least HOLD_FLOOR), means "hold the release": check the source by hand,
# and the author decides a rerun or a gap note.
HISTORY_QUARTERS = 4
HOLD_FLOOR = 20
WINDOW_BASED = ("nvd/", "epss/", "sec/", "ransomware/")
RUN_RANK = {"final": 3, "provisional": 2, "dry-run": 1}
BACKFILL = Path(__file__).resolve().parents[2] / "config" / "row_history.yaml"


def window_fraction(q, man: dict) -> float:
    """Share of the quarter covered by this run (1.0 once the quarter is over)."""
    stamps = [e.get("retrieved_at") for e in man.get("files", []) if e.get("retrieved_at")]
    if not stamps:
        return 1.0
    got = pd.Timestamp(max(stamps)).date() - dt.timedelta(days=1)
    total = (q.end - q.start).days + 1
    return round(max(0.0, min(1.0, ((got - q.start).days + 1) / total)), 3)


def load_history(folder: Path | None, backfill: Path = BACKFILL) -> list[dict]:
    runs = []
    if folder and folder.exists():
        for f in sorted(folder.glob("*.json")):
            try:
                d = json.loads(f.read_text())
            except ValueError:
                continue
            if d.get("quarter") and d.get("counts"):
                runs.append(d)
    if backfill.exists():
        import yaml
        for qtr, counts in ((yaml.safe_load(backfill.read_text()) or {}).get("quarters") or {}).items():
            if counts:
                runs.append({"quarter": str(qtr), "run": "backfill", "counts": counts, "window_fraction": 1.0})
    return runs


def history_section(metrics: dict, history: list[dict]) -> list[str]:
    L = ["## 12. Row counts against history (W1)", ""]
    cur_q = metrics.get("quarter") or ""
    best: dict[str, dict] = {}
    for h in history:
        hq = h.get("quarter") or ""
        if not hq or hq >= cur_q:
            continue
        rank = RUN_RANK.get(h.get("run"), 2)   # backfill sits with provisional
        if hq not in best or rank > RUN_RANK.get(best[hq].get("run"), 2):
            best[hq] = h
    quarters = sorted(best)[-HISTORY_QUARTERS:]
    frac = metrics.get("window_fraction") or 1.0
    flags = []
    if not quarters:
        L.append("No earlier quarter to compare with yet (no run and no backfilled counts).")
    else:
        L.append(f"Compared with {len(quarters)} earlier quarter(s): {', '.join(quarters)}"
                 + (f"; window-based sources prorated to {frac:.0%} of the quarter." if frac < 1 else "."))
        L += ["", "| Rows | This run | History average | Expected | Status |", "|---|---|---|---|---|"]
        for rel, n in sorted((metrics.get("counts") or {}).items()):
            vals = []
            for qq in quarters:
                h = best[qq]
                v = (h.get("counts") or {}).get(rel)
                if v is None:
                    continue
                hf = h.get("window_fraction") or 1.0
                vals.append(v / hf if rel.startswith(WINDOW_BASED) and hf > 0 else v)
            if not vals:
                L.append(f"| {rel} | {n:,} | none | - | no history |")
                continue
            avg = sum(vals) / len(vals)
            exp = avg * frac if rel.startswith(WINDOW_BASED) else avg
            if exp > 0 and n == 0:
                status = "**hold: zero rows**"
            elif exp >= HOLD_FLOOR and n < 0.5 * exp:
                status = "**hold: below half**"
            else:
                status = "ok"
            if status != "ok":
                flags.append(f"{rel}: {n:,} rows, expected about {exp:,.0f}")
            L.append(f"| {rel} | {n:,} | {avg:,.0f} | {exp:,.0f} | {status} |")
    L.append("")
    if flags:
        L += ["**Hold the release:** check each flagged source by hand; the author decides a rerun or "
              "a gap note (risk R9, watch-list W1).", ""] + [f"- {f}" for f in flags] + [""]
    else:
        L += ["- No source below half its history.", ""]
    metrics["history_quarters"] = quarters
    metrics["history_flags"] = flags
    metrics["hold_release"] = bool(flags)
    return L


HOLD_LABEL = "release-hold"


def field_problems(metrics: dict) -> list[str]:
    """Required fields (EXPECTED_FIELDS) that came back missing or all empty. Before 27 Dec 2026
    these were only listed in the drift section; a renamed field (say CISA's dateAdded) would then
    have left rows in place with an empty date and the quarter's count quietly at zero, so since
    27 Dec 2026 (author, "Yes, today") they hold the release too."""
    return [f"{rel}: field {c} is {st}" for rel, cols in (metrics.get("fields") or {}).items()
            for c, st in cols.items() if st != "ok"]


def hold_issue(metrics: dict, run_url: str = "") -> tuple[str, str] | None:
    """Title and body of the GitHub issue a hold opens (author, 19 Nov 2026: an issue assigned
    to the author, and publishing waits until it is closed). None when nothing is held."""
    q, run = metrics.get("quarter"), metrics.get("run")
    if metrics.get("error"):
        # A report that failed checked nothing, so it must not let publishing through (run zero,
        # 23 Nov 2026: the report crashed and the run still looked green).
        return (f"[Author] Release hold: the data-quality report failed",
                "The data-quality report crashed, so the row-count, drift and completeness checks "
                f"did not run.\n\nError: {metrics['error']}\n\nPublishing waits while this issue "
                "is open. Claude fixes the report and reruns it on the frozen bundle; the author "
                "closes the issue.\n" + (f"\nRun: {run_url}\n" if run_url else ""))
    fields = field_problems(metrics)
    if not metrics.get("hold_release") and not fields:
        return None
    if metrics.get("hold_release"):
        title = f"[Author] Release hold: {q} {run} - a source returned too few rows"
    else:
        title = f"[Author] Release hold: {q} {run} - a source's format changed"
    body = "\n".join([
        *([f"The {q} {run} pull returned fewer rows than its history allows (risk R9, watch-list W1: "
           "zero rows, or below half the average of the last four quarters).", "",
           *[f"- {f}" for f in metrics.get("history_flags", [])], ""] if metrics.get("hold_release") else []),
        *(["A field the study needs came back missing or entirely empty, so the source's format "
           "has probably changed and its counts cannot be trusted (added 27 Dec 2026).", "",
           *[f"- {f}" for f in fields], ""] if fields else []),
        "Publishing waits while this issue is open. Claude checks each flagged source by hand and "
        "reports here; the author decides a rerun or a gap note, then closes the issue.",
        "", f"Run: {run_url}" if run_url else ""]).strip() + "\n"
    return title, body


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bundles", nargs="+", type=Path)
    ap.add_argument("--previous", type=Path, help="quality.json from the previous run (drift checks)")
    ap.add_argument("--history", type=Path, help="folder of earlier quality-*.json files (row-count check, W1)")
    ap.add_argument("--hold-issue", type=Path, help="write the hold issue's title and body here (JSON) if held")
    args = ap.parse_args(argv)
    for b in args.bundles:
        try:
            md, metrics = build(b)
            prev = json.loads(args.previous.read_text()) if args.previous and args.previous.exists() else None
            md += "\n" + "\n".join(drift_section(metrics, prev))
            md += "\n" + "\n".join(history_section(metrics, load_history(args.history)))
        except Exception as exc:  # the report must never hide a failed run
            md, metrics = f"# Data quality: {b}\n\nReport failed: {type(exc).__name__}: {exc}\n", {"error": f"{type(exc).__name__}: {exc}"}
            print(f"::error title=Data-quality report failed::{type(exc).__name__}: {exc}")
        (b / "quality.md").write_text(md)
        (b / "quality.json").write_text(json.dumps(metrics, indent=2, default=str))
        if args.hold_issue:
            issue = hold_issue(metrics, os.environ.get("RUN_URL", ""))
            if issue:
                args.hold_issue.write_text(json.dumps({"title": issue[0], "body": issue[1]}))
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
