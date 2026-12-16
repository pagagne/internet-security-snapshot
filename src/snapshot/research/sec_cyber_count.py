"""Test count for T6(b) (author, 15 Dec 2026: count all cyber-incident 8-K filings, Items 1.05, 8.01
and 7.01, with Item 1.05 also shown alone; final on 21 Dec as a deviation).

SEC EDGAR full-text search for initial Form 8-K filings (amendments counted apart) whose text
mentions a cyber incident, split by the items they report. Item 1.05 filings are taken as cyber by
definition; an Item 8.01 or 7.01 filing counts only when its text matches one of the incident
phrases below. Company names are not stored (CIK only). Exploratory until decided; never scored.
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import pandas as pd

from ..collect.sec import SEARCH, _headers
from ..collect.http import get  # noqa: E402

PHRASES = ('"cybersecurity incident"', '"cyber incident"', '"ransomware attack"', '"unauthorized access"',
           '"unauthorized third party"', '"threat actor"', '"Material Cybersecurity Incidents"', '"Item 1.05"')


def search(query: str, start: dt.date, end: dt.date, form: str) -> list[dict]:
    rows, offset, total = [], 0, None
    while total is None or offset < total:
        params = {"q": query, "forms": form, "dateRange": "custom",
                  "startdt": start.isoformat(), "enddt": end.isoformat(), "from": offset}
        data = get(SEARCH, params=params, headers=_headers(), pause=0.2).json()
        hits = data["hits"]["hits"]
        total = min(data["hits"]["total"]["value"], 10000)
        for h in hits:
            s = h["_source"]
            rows.append({"accession": s.get("adsh") or h["_id"].split(":")[0], "form": form,
                         "doc": h["_id"].split(":", 1)[1] if ":" in h["_id"] else "",
                         "file_date": s.get("file_date"), "items": ",".join(s.get("items") or []),
                         "cik": (s.get("ciks") or [None])[0], "phrase": query})
        if not hits:
            break
        offset += len(hits)
    return rows


import re

STRONG = re.compile(r"cybersecurity incident|cyber incident|ransomware attack", re.I)
HAPPENED = re.compile(r"\b(detected|discovered|identified|became aware|determined that|was the (?:target|victim) of|"
                      r"experienced a|unauthorized (?:third party|actor|access to)[^.]{0,80}\b(?:on|between|in) "
                      r"(?:January|February|March|April|May|June|July|August|September|October|November|December))", re.I)
BOILER = re.compile(r"forward[- ]looking|safe harbor|risk factors|could adversely|may adversely|"
                    r"no assurance|including, but not limited to|such as", re.I)


def doc_text(cik, accession: str, doc: str) -> str:
    """The filing's main document as plain text (SEC_USER_AGENT; one request, 0.2 s pause)."""
    if not (cik and doc):
        return ""
    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{doc}"
    try:
        html = get(url, headers=_headers(), pause=0.2).text
    except Exception:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def describes_incident(text: str) -> bool:
    """True when a sentence that is not boilerplate names an incident and says it happened."""
    for sent in re.split(r"(?<=[.;])\s+", text):
        if STRONG.search(sent) or re.search(r"unauthorized|threat actor", sent, re.I):
            if HAPPENED.search(sent) and not BOILER.search(sent):
                return True
    return False


def classify(items: str) -> str:
    it = set(items.split(","))
    if "1.05" in it:
        return "1.05"
    if "8.01" in it:
        return "8.01"
    if "7.01" in it:
        return "7.01"
    return "other"


def count(start: dt.date, end: dt.date) -> tuple[pd.DataFrame, dict]:
    rows = [r for q in PHRASES for form in ("8-K", "8-K/A") for r in search(q, start, end, form)]
    df = pd.DataFrame(rows)
    if df.empty:
        return df, {}
    df = (df.groupby("accession").agg(form=("form", "first"), file_date=("file_date", "first"), doc=("doc", "first"),
                                     items=("items", "first"), cik=("cik", "first"),
                                     phrases=("phrase", lambda s: " ".join(sorted(set(s)))))
            .reset_index())
    df["kind"] = df["items"].map(classify)
    df["strict"] = df["kind"] == "1.05"
    cand = (df["form"] == "8-K") & df["kind"].isin(["8.01", "7.01"])
    for i in df.index[cand]:
        df.at[i, "strict"] = describes_incident(doc_text(df.at[i, "cik"], df.at[i, "accession"], df.at[i, "doc"]))
    init = df[df["form"] == "8-K"]
    strict = init[init["strict"]]
    summ = {"initial_1_05": int((init["kind"] == "1.05").sum()),
            "initial_8_01": int((init["kind"] == "8.01").sum()),
            "initial_7_01": int((init["kind"] == "7.01").sum()),
            "initial_other_items": int((init["kind"] == "other").sum()),
            "amendments": int((df["form"] == "8-K/A").sum()),
            "companies_initial_cyber": int(init[init["kind"] != "other"]["cik"].nunique()),
            "strict_1_05": int((strict["kind"] == "1.05").sum()),
            "strict_8_01": int((strict["kind"] == "8.01").sum()),
            "strict_7_01": int((strict["kind"] == "7.01").sum())}
    return df, summ


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", type=Path, default=Path("research-out"))
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    s, e = dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.end)
    lines = ["# SEC cyber-incident 8-K test count", ""]
    q = s
    while q <= e:                                    # quarter by quarter
        qe = min(e, (pd.Timestamp(q) + pd.offsets.QuarterEnd(0)).date())
        df, summ = count(q, qe)
        df.to_csv(a.out / f"filings_{q}_{qe}.csv", index=False)
        kept = df[(df["form"] == "8-K") & df["strict"] & df["kind"].isin(["8.01", "7.01"])]
        sample = kept.sample(min(20, len(kept)), random_state=1) if len(kept) else kept
        lines_s = [f"- {r.file_date} Item {r.kind}: https://www.sec.gov/Archives/edgar/data/{int(r.cik)}/"
                   f"{r.accession.replace('-', '')}/{r.doc}" for r in sample.itertuples()]
        (a.out / f"handcheck_sample_{q}_{qe}.md").write_text(
            "# Hand-check sample: does each filing report a real cyber incident? (yes / no)\n\n" + "\n".join(lines_s) + "\n")
        lines += [f"## {q} to {qe}", ""] + [f"- {k}: {v}" for k, v in summ.items()] + [""]
        q = qe + dt.timedelta(days=1)
    lines += ["Initial filings only in the item counts; 8.01 and 7.01 filings matched an incident phrase "
              "(a hand check of a sample is needed before the decision). Company names not stored."]
    (a.out / "README.md").write_text("\n".join(lines) + "\n")
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
