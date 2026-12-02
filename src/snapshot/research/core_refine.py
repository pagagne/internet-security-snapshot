"""Research task: evidence for refining the core rules before the 21 Dec 2026 session
(author's request, 1 Dec 2026: "refine and look for improvements"). Reads a quarterly pull's
frozen bundle (the workflow downloads client_payload.run_id into practice-bundle/) and writes,
privately:

1. Root-cause map: share of CVEs (all, and eligible for the cohort) left 'other_unknown' under
   the locked map v1.0 and the proposed v1.1, and the most common CWEs still unmapped under v1.1
   (decision item 1).
2. Watchlist scan: which signal word fired for each AI-looking credit that matched no term, with
   counts and the distinct credit texts, so real newcomers can be told from noise (item 9).
3. AI credits matched only on a lab name: the distinct credit texts (items 12 and 13).

Credit texts are names published in CVE records; the output stays in the private repository.

    python -m snapshot.research.core_refine --out DIR
"""
from __future__ import annotations

import argparse
import collections
import re
from pathlib import Path

import pandas as pd
import yaml

from snapshot import classify
from snapshot.util import load_config

V11 = Path("proposals/root_cause_map_v1.1.yaml")


def _index(cfg: dict) -> dict[int, str]:
    idx: dict[int, str] = {}
    for cls, spec in cfg["classes"].items():
        for cwe in spec.get("cwe", []) or []:
            idx[int(cwe)] = cls
    return idx


def classify_with(idx: dict[int, str], cwes) -> str:
    for c in list(cwes):
        m = re.search(r"(\d+)", c or "")
        if m and int(m.group(1)) in idx:
            return idx[int(m.group(1))]
    return "other_unknown"


def signal_words(text: str) -> list[str]:
    return sorted({m.group(0) for m in classify._AI_SIGNAL.finditer(text)})


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--bundles", type=Path, default=Path("practice-bundle"))
    ap.add_argument("--start")
    ap.add_argument("--end")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    rec = sorted(a.bundles.rglob("cve_records.parquet"))
    if not rec:
        raise SystemExit(f"no CVE table under {a.bundles}")
    cve = pd.read_parquet(rec[0])
    qs = pd.Timestamp(a.start or "2026-10-01", tz="UTC")   # the 1 Dec dry run's window, Oct-Nov 2026
    qe = pd.Timestamp(a.end or "2026-12-01", tz="UTC")
    cve["date_published"] = pd.to_datetime(cve["date_published"], utc=True)
    qc = cve[(cve["state"] == "PUBLISHED") & (cve["date_published"] >= qs) & (cve["date_published"] < qe)].copy()

    el = load_config("cohort_rules.yaml")["eligibility"]
    sev = qc["cvss_severity"].fillna("").str.upper()
    elig = (qc["cvss_base"] >= el["min_cvss_base"]) | (sev == "CRITICAL")

    v10 = _index(load_config("root_cause_map.yaml"))
    v11 = _index(yaml.safe_load(V11.read_text()))
    qc["rc10"] = qc["cwe_ids"].map(lambda c: classify_with(v10, c))
    qc["rc11"] = qc["cwe_ids"].map(lambda c: classify_with(v11, c))
    L = [f"# Core refinement evidence (bundle {rec[0].parent.parent.name}, {qs.date()} to {qe.date()})", "",
         "## 1. Root-cause map", ""]
    for name, sel in (("all published CVEs", qc.index == qc.index), ("eligible for the cohort", elig)):
        s = qc[sel]
        L.append(f"- {name} ({len(s):,}): other/unknown v1.0 {(s.rc10 == 'other_unknown').mean():.1%}, "
                 f"v1.1 {(s.rc11 == 'other_unknown').mean():.1%}; no CWE at all {(s.cwe_ids.map(len) == 0).mean():.1%}")
    left = collections.Counter()
    for cw in qc.loc[elig & (qc.rc11 == "other_unknown"), "cwe_ids"]:
        for c in list(cw)[:1]:
            left[c] += 1
    L += ["", "Most common first CWE among eligible CVEs still other/unknown under v1.1:", ""]
    L += [f"- {c}: {n}" for c, n in left.most_common(25)]
    L += ["", "v1.1 class shares, eligible CVEs:", ""]
    L += [f"- {k}: {v:.1%}" for k, v in qc.loc[elig, "rc11"].value_counts(normalize=True).items()]

    # 2. watchlist scan
    texts = collections.Counter()
    words = collections.Counter()
    for vals in qc["credit_values"]:
        for t in classify.unmatched_ai_signals(list(vals)):
            texts[t] += 1
    for t, n in texts.items():
        for w in signal_words(t):
            words[w.lower() if not re.search(r"-\d", w) else "<Name-number>"] += n
    L += ["", "## 2. Watchlist scan (AI-looking credits matching no term)", "",
          f"- CVEs with such a credit: {qc['credit_values'].map(lambda v: bool(classify.unmatched_ai_signals(list(v)))).sum():,}; distinct texts: {len(texts):,}",
          "- Signal words (credit occurrences): " + ", ".join(f"{w} {n}" for w, n in words.most_common(20)), ""]
    pd.DataFrame([{"credit": t, "cves": n, "signals": "; ".join(signal_words(t))} for t, n in texts.most_common()]).to_csv(a.out / "watchlist_texts.csv", index=False)

    # 3. lab-name-only matches
    qc["terms"] = qc["credit_values"].map(lambda v: classify.ai_credit_matches(list(v)))
    lab = qc[qc["terms"].map(classify.lab_name_only)]
    rows = collections.Counter()
    for vals, terms in zip(lab["credit_values"], lab["terms"]):
        rows[(" | ".join(vals), ", ".join(terms))] += 1
    L += ["## 3. Candidates matched only on a lab name", "",
          f"- CVEs: {len(lab):,} of {int((qc['terms'].map(len) > 0).sum()):,} candidates; distinct credit sets: {len(rows):,}", ""]
    pd.DataFrame([{"credits": k[0], "lab_terms": k[1], "cves": n} for k, n in rows.most_common()]).to_csv(a.out / "lab_only_credits.csv", index=False)

    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
