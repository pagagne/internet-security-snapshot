"""Practice evaluation on a frozen quarterly bundle (author's decision, 1 Nov 2026).

Runs the registered core measures on one quarter's frozen data, the way the quarterly report
will, to test the evaluation method before the 1 Dec and 15 Dec dry runs. **Practice only:**
Q3 2026 is outside the registered study (the Q4 2026 pilot comes first; Q1 2027 is the first
scored quarter), fix dates are the automatic pre-fill without the author's hand check, and no
direction label is given (a label needs four earlier quarters). Results are private (saved to
the private repository like every exploratory task) and are judged only on whether the method
works, not on the figures, so they cannot sway the 21 Dec core-freeze decisions.

Computes what the free sources allow today:
  I2  days from publication (T0) to first exploitation, CVEs first exploited in the quarter
  I3  the race, option (a): days from the fix to first exploitation, every CVE first added to
      CISA KEV in the quarter (median, 90% bootstrap interval, bounds)
  I5  year-over-year growth in published CVE records (rejected excluded)
  I7  ransomware postings (aggregates) and SEC 8-K Item 1.05 filings (per 1,000 registrants
      when the SEC company list can be read)
  I8  AI-credited share as a range (floor, headline, ceiling)
and lists I1, I4 and I6 as not computable (they need Shadowserver or VulnCheck).

    python -m snapshot.research.practice_eval --bundle DIR --out DIR
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import pandas as pd

from ..events import build_events
from ..fixdates import prefill_exploited
from ..race import t1_kev_race, t3_time_to_exploit
from ..t7 import t7_range
from ..util import Quarter
from .prefill_coverage import CVE_RAW, bucket


def _cve_record(cve_id: str) -> dict:
    import requests
    y, n = cve_id.split("-")[1:]
    try:
        r = requests.get(CVE_RAW.format(y=y, b=n[:-3] + "xxx", c=cve_id), timeout=30)
        return r.json() if r.ok else {}
    except (requests.RequestException, ValueError):
        return {}


def _find_bundle(root: Path) -> Path:
    hits = sorted(root.rglob("manifest.json"))
    if not hits:
        raise SystemExit(f"no manifest.json under {root}")
    return hits[0].parent


def _utc(s):
    return pd.to_datetime(s, utc=True, errors="coerce")


def _fmt(v):
    if isinstance(v, float):
        return f"{v:,.1f}"
    if isinstance(v, (tuple, list)):
        return "(" + ", ".join(_fmt(x) if x is not None else "-" for x in v) + ")"
    return f"{v:,}" if isinstance(v, int) else str(v)


def registrants() -> int | None:
    ua = os.environ.get("SEC_USER_AGENT", "")
    if not ua:
        return None
    import requests
    try:
        r = requests.get("https://www.sec.gov/files/company_tickers.json", headers={"User-Agent": ua}, timeout=60)
        return len({v["cik_str"] for v in r.json().values()}) if r.ok else None
    except Exception:  # noqa: BLE001
        return None


def i6_agreement(kev: pd.DataFrame, vc: pd.DataFrame, qs: pd.Timestamp, qe: pd.Timestamp) -> dict:
    """The CISA KEV / VulnCheck KEV part of I6 (registered methods check, never labelled): agreement
    over CVEs with an exploitation signal in the trailing two quarters (the quarter and the one
    before), Cohen's kappa, and the median lag between the two listings. Shadowserver joins (and
    Fleiss' kappa replaces Cohen's) when its data arrives."""
    lo = (qs - pd.offsets.QuarterBegin(startingMonth=1)).normalize()
    hi = qe + pd.Timedelta(days=1)
    c = kev.groupby("cve_id")["added"].min()
    v = pd.to_datetime(vc.set_index("cve_id")["vc_date_added"], utc=True).dt.tz_localize(None)
    cw, vw = c[(c >= lo) & (c < hi)], v[(v >= lo) & (v < hi)]
    pop = sorted(set(cw.index) | set(vw.index))
    if not pop:
        return {"n": 0}
    on_c = pd.Series([x in c.index for x in pop])
    on_v = pd.Series([x in v.index for x in pop])
    n = len(pop)
    po = float((on_c == on_v).mean())
    pc, pv = float(on_c.mean()), float(on_v.mean())
    pe = pc * pv + (1 - pc) * (1 - pv)
    kappa = None if pe == 1 else round((po - pe) / (1 - pe), 3)
    both = [x for x in pop if x in c.index and x in v.index]
    lag = (c[both] - v[both]).dt.days if both else pd.Series(dtype=float)
    # Author, 15 Dec 2026 (deviation): kappa is not reported. In the 15 Dec dry run CISA's list was
    # wholly inside VulnCheck's, so kappa is 0 whatever the real agreement; the overlap shares and
    # the lead time are reported instead (kappa kept in the record only, as a check).
    return {"n": n, "on_cisa": int(on_c.sum()), "on_vulncheck": int(on_v.sum()), "on_both": len(both),
            "share_cisa_also_on_vulncheck": round(len(both) / int(on_c.sum()), 3) if int(on_c.sum()) else None,
            "share_vulncheck_only": round((int(on_v.sum()) - len(both)) / n, 3) if n else None,
            "cohen_kappa_not_reported": kappa,
            "median_days_vulncheck_before_cisa": float(lag.median()) if len(lag) else None,
            "share_vulncheck_first": round(float((lag > 0).mean()), 3) if len(lag) else None,
            "note": "VulnCheck KEV and CISA KEV; Shadowserver pending. Credit: VulnCheck KEV."}


def _vulncheck(bundle: Path, private: Path | None) -> pd.DataFrame | None:
    for base in (private, bundle):
        if base is not None and (base / "vulncheck/vulncheck_kev.parquet").exists():
            return pd.read_parquet(base / "vulncheck/vulncheck_kev.parquet")
    return None


def evaluate(bundle: Path, pause: float = 0.3, nvd=None, private: Path | None = None) -> tuple[dict, pd.DataFrame]:
    man = json.loads((bundle / "manifest.json").read_text())
    q = Quarter.parse(man["quarter"])
    qs, qe = pd.Timestamp(q.start), pd.Timestamp(q.end)
    cve = pd.read_parquet(bundle / "cve/cve_records.parquet")
    kev = pd.read_parquet(bundle / "kev/kev_entries.parquet")
    cve["pub"] = _utc(cve["date_published"]).dt.tz_localize(None)
    kev["added"] = _utc(kev["date_added"]).dt.tz_localize(None)
    R: dict = {"quarter": str(q), "run": man["run"]}

    # I5: published CVE records per quarter, same quarter in earlier years
    pubd = cve[cve["state"] == "PUBLISHED"]
    def count(year):
        s, e = qs.replace(year=year), qe.replace(year=year) + pd.Timedelta(days=1)
        return int(((pubd["pub"] >= s) & (pubd["pub"] < e)).sum())
    yrs = {y: count(y) for y in range(qs.year - 3, qs.year + 1)}
    R["I5"] = {"published_by_year": yrs,
               "yoy_growth_pct": round(100 * (yrs[qs.year] / yrs[qs.year - 1] - 1), 1) if yrs.get(qs.year - 1) else None}
    # T5 as scored (decision item 25, option 1, and the series settings, author 19 Dec 2026):
    # the seasonally adjusted level against the registered baseline, breaks flagged
    from .. import series
    try:
        R["I5"]["t5"] = series.t5(pubd.loc[pubd["pub"] <= qe + pd.Timedelta(days=1), "pub"], qe, R["I5"]["yoy_growth_pct"])
        R["I5"]["t5"]["sentence"] = series.label_sentence(R["I5"]["t5"])
    except Exception as exc:   # reported, never silently dropped
        R["I5"]["t5"] = {"error": f"{type(exc).__name__}: {exc}"}
    # Cross-checks of the count (author, 1 Nov 2026): NVD's own count for the same windows, and
    # whole calendar years, which published reviews quote (e.g. 2024 and 2025 totals)
    from .. import quality
    _, R["I5_count_check"] = quality.count_check(cve, q, nvd=nvd or quality.nvd_published_count)
    R["I5_calendar_years"] = {y: int(((pubd["pub"] >= pd.Timestamp(f"{y}-01-01")) & (pubd["pub"] < pd.Timestamp(f"{y + 1}-01-01"))).sum())
                              for y in range(qs.year - 3, qs.year)}

    # I8: AI-credited share (range)
    qc = pubd[(pubd["pub"] >= qs) & (pubd["pub"] < qe + pd.Timedelta(days=1))]
    R["I8"] = t7_range(qc)
    # T7 seasonally adjusted share, floor and headline (author, 19 Dec 2026, "Adjust now")
    try:
        from .. import series
        from ..autoaccept import auto_accept
        allp = pubd.loc[pubd["pub"] <= qe + pd.Timedelta(days=1)].copy()
        allp["month"] = allp["pub"].dt.to_period("M")
        allp = allp[allp["month"] >= pd.Period(series.START, "M")]
        cand = allp[allp["ai_credit_terms"].map(lambda x: len(x) > 0)]
        txt = cand["credit_values"].map(lambda v: " | ".join(list(v)))
        fl = [auto_accept(t, list(ty), tools_only=True) is not None for t, ty in zip(txt, cand["credit_types"])]
        hd = [auto_accept(t, list(ty)) is not None for t, ty in zip(txt, cand["credit_types"])]
        tot_m = allp.groupby("month").size()
        tot_m = tot_m.reindex(pd.period_range(series.START, qe.to_period("M"), freq="M"), fill_value=0)
        R["I8"]["t7_adjusted"] = {
            name: series.t7_adjusted_share(cand.loc[mask, "month"].value_counts(), tot_m, qe, name)
            for name, mask in (("floor", pd.Series(fl, index=cand.index, dtype=bool)),
                               ("headline", pd.Series(hd, index=cand.index, dtype=bool)))}
    except Exception as exc:   # reported, never silently dropped
        R["I8"]["t7_adjusted"] = {"error": f"{type(exc).__name__}: {exc}"}

    # I2 and I3: CVEs first added to CISA KEV in the quarter, with pre-filled fix dates
    kq = kev[(kev["added"] >= qs) & (kev["added"] < qe + pd.Timedelta(days=1))]
    sub = cve[cve["cve_id"].isin(set(kq["cve_id"]))].drop(columns=["pub"])
    vend = dict(zip(kq["cve_id"], kq["vendor"]))
    prefills, sources = {}, {}
    # Bundles frozen before 1 Nov 2026 lack the CNA disclosure date and keep only five links;
    # for those, the CVE record is read live, as the worksheet does (noted in the report)
    live = "date_public" not in cve.columns
    R["fix_inputs"] = "CVE records read live (bundle predates the disclosure-date field)" if live else "frozen bundle"
    for r in sub.itertuples():
        lst = lambda x: [] if x is None else list(x)
        refs = lst(getattr(r, "fix_links", None)) + lst(getattr(r, "ref_links", None))
        pub = str(r.date_published)[:10] if pd.notna(r.date_published) else ""
        dp = getattr(r, "date_public", None)   # in bundles from 1 Nov 2026 on
        dp = str(dp)[:10] if dp is not None and pd.notna(dp) else ""
        if live and nvd is None:   # tests pass nvd and stay offline
            rec = _cve_record(r.cve_id)
            cna = (rec.get("containers") or {}).get("cna") or {}
            refs = refs + [x.get("url", "") for x in cna.get("references") or [] if x.get("url") not in refs]
            dp = str(cna.get("datePublic") or "")[:10]
        d, src, hand = prefill_exploited(r.cve_id, refs, vend.get(r.cve_id, ""), pub or "", dp)
        prefills[r.cve_id] = (d, src, hand)
        sources[r.cve_id] = bucket(src)
        time.sleep(pause)
    vc = _vulncheck(bundle, private)   # VulnCheck KEV (permission 11 Nov 2026), from the private part
    other = None
    if vc is not None and len(vc):
        from ..collect.vulncheck import exploit_rows
        other = exploit_rows(vc)
    ev = build_events(sub, kq.rename(columns={"date_added": "date_added"}), prefills=prefills, other_exploit=other)
    for c in ("t0", "t_patch", "t_exploit", "t_kev", "fix_lo", "fix_hi", "exploit_hi"):
        ev[c] = pd.to_datetime(ev[c], errors="coerce")
    ev["prefill_source"] = ev["cve_id"].map(sources)
    R["kev_added_in_quarter"] = int(len(kq))
    R["prefill_assumed"] = int(sum(v == "assumed" for v in sources.values()))
    R["prefill_sources"] = dict(pd.Series(list(sources.values()), dtype=str).value_counts().items())
    R["I3"] = t1_kev_race(ev, qs, qe)
    R["I2"] = t3_time_to_exploit(ev, qs, qe)
    R["X5"] = x5_block(qc, kq, cve, ev, qs, qe)

    # I7: ransomware postings and SEC 8-K Item 1.05 filings
    rw_path = bundle / "ransomware/ransomware_counts.parquet"
    if rw_path.exists():
        rw = pd.read_parquet(rw_path)
        tot = rw[rw["dimension"] == "all"]
        R["I7a_ransomware_postings"] = {m: int(c) for m, c in zip(tot["month"], tot["count"])}
        grp = rw[(rw["dimension"] == "group") & (rw["value"] != "unknown")]
        if len(grp):                         # group names only, never victims (author, 15 Dec 2026)
            top = grp.groupby("value")["count"].sum().sort_values(ascending=False).head(10)
            R["I7a_ransomware_by_group"] = {g: int(c) for g, c in top.items()}
            R["I7a_ransomware_groups_active"] = int(grp["value"].nunique())
    # T6 (a) seasonally adjusted series: the published background series (data/background/),
    # extended each quarter, with this bundle's months on top (author, 19 Dec 2026)
    try:
        from .. import series
        from ..util import _repo_root
        hist = {}
        for f in sorted((_repo_root() / "data" / "background").glob("ransomware_monthly_*.csv")):
            b = pd.read_csv(f)
            hist.update({str(m): int(c) for m, c in zip(b["month"], b["count"])})
        hist.update({str(m)[:7]: int(c) for m, c in (R.get("I7a_ransomware_postings") or {}).items()})
        R["T6_ransomware_adjusted"] = (series.t6_ransomware(pd.Series(hist), qe) if hist else
                                       {"error": "no ransomware history (data/background/ missing)"})
    except Exception as exc:   # reported, never silently dropped
        R["T6_ransomware_adjusted"] = {"error": f"{type(exc).__name__}: {exc}"}
    sec_path = bundle / "sec/sec_8k_item105.parquet"
    if sec_path.exists():
        sec = pd.read_parquet(sec_path).drop_duplicates("accession")
        sec["fd"] = pd.to_datetime(sec["file_date"], errors="coerce")
        n8k = int(((sec["fd"] >= qs) & (sec["fd"] <= qe)).sum())
        reg = registrants()
        R["I7b_sec_8k_item105"] = {"filings": n8k, "registrants": reg,
                                   "per_1000": round(1000 * n8k / reg, 3) if reg else None}
    cyber_path = bundle / "sec/sec_8k_cyber.parquet"   # T6(b) since 22 Dec 2026 (freeze decision 2)
    if cyber_path.exists():
        cy = pd.read_parquet(cyber_path).drop_duplicates("accession")
        cy["fd"] = pd.to_datetime(cy["file_date"], errors="coerce")
        cy = cy[(cy["fd"] >= qs) & (cy["fd"] <= qe) & cy["counted"]]
        reg = registrants()
        n = int(len(cy))
        R["I7b_sec_cyber"] = {"filings": n, "by_item": {k: int((cy["kind"] == k).sum()) for k in ("1.05", "8.01", "7.01")},
                              "registrants": reg, "per_1000": round(1000 * n / reg, 3) if reg else None}
    R["not_computable"] = {"I1": "exposure half-life needs Shadowserver scan data (awaiting permission)",
                           "I4": "share of attacks on old flaws needs Shadowserver honeypot data (awaiting permission)"}
    # I6 as registered needs all three lists; without Shadowserver it is "not available" (author,
    # 29 Oct 2026: no substitutes inside the registered indicators). The VulnCheck-CISA part is
    # computed for the record, privately, and is never reported as I6.
    R["not_computable"]["I6"] = "agreement among CISA KEV, VulnCheck KEV and Shadowserver needs Shadowserver (awaiting permission)"
    if vc is not None and len(vc):
        R["I6_part_vulncheck_cisa"] = i6_agreement(kev, vc, qs, qe)
        R["exploit_sources"] = "CISA KEV and VulnCheck KEV"
    return R, ev


def x5_block(qc: pd.DataFrame, kq: pd.DataFrame, cve: pd.DataFrame, ev: pd.DataFrame, qs, qe) -> dict:
    """Exploratory X5 (never scored; widened 19 Nov 2026, author's decisions folding the retired X29):
    flaws in AI software among the quarter's published CVEs and its new KEV entries, the race for
    the AI-stack KEV entries, the shared control and data planes on a separate line, and AI flaws
    the vendor disputes or never patches on a third line. Private until the author's review."""
    from ..classify import disputed_ai_flaws, is_ai_software, is_shared_plane
    if "affected" not in cve.columns:   # small test bundles carry no product names
        return {"not_available": "no affected-product field in this bundle"}
    aff = dict(zip(cve["cve_id"], cve["affected"]))
    def names(cid, vendor="", product=""):
        a = aff.get(cid)
        a = list(a) if a is not None and len(a) else []
        return a + ([f"{vendor}|{product}"] if vendor or product else [])
    kev_ai, kev_shared = set(), set()
    for r in kq.itertuples():
        n = names(r.cve_id, getattr(r, "vendor", ""), getattr(r, "product", ""))
        if is_ai_software(n):
            kev_ai.add(r.cve_id)
        elif is_shared_plane(n):
            kev_shared.add(r.cve_id)
    def race(ids):
        sub = ev[ev["cve_id"].isin(ids)] if len(ev) else ev
        return t1_kev_race(sub, qs, qe) if len(sub) else {"n": 0}
    q_ai = qc["affected"].map(is_ai_software)
    q_sh = qc["affected"].map(is_shared_plane) & ~q_ai
    disputed = disputed_ai_flaws()
    out = {"published_ai": int(q_ai.sum()), "published_shared": int(q_sh.sum()), "published_all": int(len(qc)),
           "kev_ai": sorted(kev_ai), "kev_shared": sorted(kev_shared), "kev_all": int(len(kq)),
           "race_ai": race(kev_ai), "race_shared": race(kev_shared),
           "disputed_in_kev": sorted(set(kq["cve_id"]) & set(disputed)),
           "disputed_listed": sorted(disputed)}
    return out


PLAIN = {
    "n": "Flaws counted", "n_measured": "Flaws with both dates",
    "median_days_t0_to_exploit": "Median days from publication to first attack",
    "share_exploited_on_or_before_t0": "Share attacked on or before publication",
    "median_days_fix_to_exploit": "Median days from fix to first attack",
    "zero_day_share_x10": "Share attacked before a fix existed (exploratory X10)",
    "ci90": "90% interval", "share_ci90": "90% interval", "zero_day_ci90": "90% interval",
    "yoy_growth_pct": "Growth on the same quarter last year (%)",
    "cves": "Flaws published in the quarter", "floor": "Floor: credit names an AI tool in a clear role",
    "hand": "Headline: credit mentions an AI tool or AI lab", "ceiling": "Ceiling: every possible AI mention",
    "floor_pct": "Floor (%)", "hand_pct": "Headline (%)", "ceiling_pct": "Ceiling (%)",
}
BOUNDS = {"n_fix_date_bounded": "Flaws whose fix date is a range, not a day",
          "n_exploit_before_kev": "Flaws with attack evidence before the KEV listing",
          "median_days_low": "Median days allowing for fix-date ranges, low end",
          "median_days_high": "Median days using the earliest attack evidence (an upper bound on the true median)",
          "zero_day_share_low": "Zero-day share, low end", "zero_day_share_high": "Zero-day share, high end"}
SOURCE_ORDER = ["GitHub", "Microsoft", "Cisco", "Linux kernel", "Siemens", "Red Hat", "Palo Alto",
                "OSV fixing commit", "deps.dev release", "dated advisory link", "CNA disclosure date", "assumed", "other"]


def _none_text(k: str) -> str:
    """Plain words for a bound that has no value (15 Dec 2026 dry-run review: a bare '-' read like
    a missing figure)."""
    if k == "median_days_low":
        return "no lower bound (most fix dates are open-ended until the hand check)"
    return "not available"


def _pct(v):
    return f"{100 * v:.0f}%" if isinstance(v, float) and v <= 1 else _fmt(v)


def _block(d: dict, skip=()) -> list[str]:
    out = []
    for k, v in d.items():
        if k in skip or k == "note":
            continue
        name = PLAIN.get(k, k.replace("_", " "))
        if "share" in k and not isinstance(v, (tuple, list)):
            v = _pct(v)
        elif "share" in k or k in ("share_ci90", "zero_day_ci90"):
            v = "(" + ", ".join(_pct(x) for x in v) + ")"
        out.append(f"- {name}: {_fmt(v) if not isinstance(v, str) else v}")
    return out


def report(R: dict) -> str:
    L = [f"# Practice evaluation: {R['quarter']} ({R['run']} run)", "",
         "> **Practice, not a result.** Q3 2026 is outside the registered study (the Q4 2026 pilot "
         "comes first; labels start with Q1 2027). Fix dates are the automatic pre-fill, before the "
         "author's hand check. Judged only on whether the method works (author's decision, 1 Nov 2026).", "",
         "## Fix dates behind the race measures", "",
         f"- Flaws first added to CISA KEV in the quarter: {R['kev_added_in_quarter']}",
         f"- Where the fix dates came from ({R.get('fix_inputs', 'frozen bundle')}):"]
    src = R.get("prefill_sources", {})
    L += [f"  - {k}: {src[k]}" for k in SOURCE_ORDER if k in src]
    L += [f"- Still an assumed date (no source; the hand check fills these): {R['prefill_assumed']}", ""]
    L += ["## I2. How fast newly published flaws are attacked", ""] + _block(R["I2"]) + [""]
    L += ["## I3. The race: days from the fix to the first attack", ""] + _block(R["I3"], skip=("bounds",))
    b = R["I3"].get("bounds") or {}
    if b:
        L += ["", "Range allowing for uncertain dates:"] + [
            f"- {BOUNDS[k]}: {_pct(v) if 'share' in k else (_none_text(k) if v is None else _fmt(v))}" for k, v in b.items() if k in BOUNDS]
        if b.get("note"):
            L += ["", f"_{b['note']}_"]
    L += ["", "## I5. Growth in published CVE records", "",
          "Published records in the same quarter of each year:"]
    L += [f"- {y}: {_fmt(c)}" for y, c in R["I5"]["published_by_year"].items()]
    L += [f"- {PLAIN['yoy_growth_pct']}: {_fmt(R['I5']['yoy_growth_pct'])}", "",
          "Count check against NVD (quality report section 2b; flagged above 5%):"]
    cc = R.get("I5_count_check") or {}
    L += [f"- {r['year']}: ours {_fmt(r['ours'])}, NVD {_fmt(r['nvd']) if r['nvd'] is not None else 'no answer'}"
          + (f", difference {100 * r['diff']:.1f}%" if r.get("diff") is not None else "") for r in cc.get("rows", [])]
    L += [f"- Flagged: {', '.join(map(str, cc['flags'])) if cc.get('flags') else 'none'}", "",
          "Whole calendar years (to compare with published annual totals):"]
    L += [f"- {y}: {_fmt(c)}" for y, c in R["I5_calendar_years"].items()]
    L += ["", "How I5 is scored with the 2026 surge in its baseline is core-freeze item 25 (21 Dec).", "",
          "## I8. Share of flaws credited to AI (range)", ""] + _block(R["I8"], skip=("ceiling", "ceiling_pct")) + ["", "## I7. Breaches and ransomware", ""]
    if "I7a_ransomware_postings" in R:
        L.append("- Ransomware postings by month (ransomware.live, totals only): " + ", ".join(
            f"{m} {_fmt(c)}" for m, c in R["I7a_ransomware_postings"].items()))
    if "I7b_sec_cyber" in R:
        c = R["I7b_sec_cyber"]
        b = c["by_item"]
        L.append(f"- SEC cyber-incident 8-K filings (T6 b; Items 1.05, 8.01 and 7.01, filtered): {_fmt(c['filings'])} "
                 f"(1.05: {b['1.05']}, 8.01: {b['8.01']}, 7.01: {b['7.01']})")
    if "I7b_sec_8k_item105" in R:
        s = R["I7b_sec_8k_item105"]
        L.append(f"- SEC 8-K Item 1.05 cyber-incident filings: {_fmt(s['filings'])}"
                 + (f" of {_fmt(s['registrants'])} registrants, {s['per_1000']} per 1,000" if s.get("registrants") else ""))
    if "I6_part_vulncheck_cisa" in R:
        i6 = R["I6_part_vulncheck_cisa"]
        L += ["", "## VulnCheck KEV and CISA KEV (part of I6, for the record; I6 itself needs Shadowserver)", "",
              f"- Flaws with an exploitation signal in the two quarters: {_fmt(i6.get('n'))}",
              f"- On CISA KEV: {_fmt(i6.get('on_cisa'))}; on VulnCheck KEV: {_fmt(i6.get('on_vulncheck'))}; on both: {_fmt(i6.get('on_both'))}",
              f"- Share of CISA KEV flaws also on VulnCheck KEV: {_pct(i6['share_cisa_also_on_vulncheck']) if i6.get('share_cisa_also_on_vulncheck') is not None else '-'}",
              f"- Share on VulnCheck KEV only: {_pct(i6['share_vulncheck_only']) if i6.get('share_vulncheck_only') is not None else '-'}",
              f"- Median days VulnCheck KEV listed a shared flaw before CISA: {_fmt(i6.get('median_days_vulncheck_before_cisa'))}",
              f"- Share listed first by VulnCheck KEV: {_pct(i6['share_vulncheck_first']) if i6.get('share_vulncheck_first') is not None else '-'}",
              "", "Source: VulnCheck KEV (community data), with CISA KEV; Shadowserver pending."]
    if R.get("X5") and "not_available" not in R["X5"]:
        x = R["X5"]
        L += ["", "## X5 (exploratory, never scored): flaws in AI software", "",
              f"- Published in the quarter: AI software {_fmt(x['published_ai'])}, shared planes {_fmt(x['published_shared'])}, of {_fmt(x['published_all'])}",
              f"- New in CISA KEV: AI software {len(x['kev_ai'])}, shared planes {len(x['kev_shared'])}, of {x['kev_all']}"
              + (f" ({', '.join(x['kev_ai'])})" if x["kev_ai"] else ""),
              "- Race for the AI-software KEV entries:"] + _block(x["race_ai"], skip=("bounds",)) + [
              "- Race for the shared-plane KEV entries (separate line):"] + _block(x["race_shared"], skip=("bounds",)) + [
              f"- Disputed or never-patched AI flaws newly in KEV: {', '.join(x['disputed_in_kev']) or 'none'} (listed: {', '.join(x['disputed_listed'])})"]
    L += ["", "## Not computable yet", ""] + [f"- {k}: {v}" for k, v in R["not_computable"].items()]
    L += ["", "No Improving or Worsening labels: this is a practice quarter outside the study.", "",
          "Files: `practice_eval.json` (all figures) and `events.csv` (one row per flaw first added to "
          "KEV, with its dates and fix-date source: the worksheet input for I2 and I3)."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start"); ap.add_argument("--end")      # unused; kept for the Research workflow
    ap.add_argument("--bundle", type=Path, default=Path(os.environ.get("PRACTICE_BUNDLE", "practice-bundle")))
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    R, ev = evaluate(_find_bundle(a.bundle))
    (a.out / "practice_eval.json").write_text(json.dumps(R, indent=1, default=str))
    ev.to_csv(a.out / "events.csv", index=False)
    (a.out / "summary.md").write_text(report(R))
    print(f"practice evaluation {R['quarter']}: done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
