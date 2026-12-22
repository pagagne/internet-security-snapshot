"""SEC EDGAR: Form 8-K filings reporting a cybersecurity incident, for T6(b), and the registrant
count used as the denominator.

T6(b) since 22 Dec 2026 (author, freeze decision 2, "All three, filtered"; prereg/DEVIATIONS.md):
initial 8-K filings under Item 1.05, plus Item 8.01 or 7.01 filings whose 8-K text or press release
(EX-99) describes an incident that happened; contracts and other exhibits are skipped. Item 1.05 is
also reported alone, as registered.

The SEC requires a User-Agent naming the requester with a contact email. It is read
from the SEC_USER_AGENT secret (e.g. "Your Name you@example.com"); without it the SEC
refuses requests and this source is recorded as a gap. Company names are not stored.
"""

from __future__ import annotations

import datetime as dt
import os

import pandas as pd

from .http import get

SEARCH = "https://efts.sec.gov/LATEST/search-index"
TICKERS = "https://www.sec.gov/files/company_tickers.json"


def _headers() -> dict:
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        raise RuntimeError("SEC_USER_AGENT not set (the SEC requires a contact User-Agent)")
    return {"User-Agent": ua}


# Two phrasings, unioned: filings cite the item number and/or its title.
QUERIES = ('"Item 1.05"', '"Material Cybersecurity Incidents"')
DIAG: dict = {}


def filings_105(start: dt.date, end: dt.date) -> pd.DataFrame:
    # Each form searched on its own: a combined "8-K,8-K/A" filter returned amendments only.
    frames = [_search(q, start, end, form) for q in QUERIES for form in ("8-K", "8-K/A")]
    df = pd.concat(frames, ignore_index=True)
    return df.drop_duplicates("accession")


def _search(query: str, start: dt.date, end: dt.date, form: str = "8-K") -> pd.DataFrame:
    rows, offset, total, hits_seen, forms = [], 0, None, 0, {}
    while total is None or offset < total:
        params = {"q": query, "forms": form, "dateRange": "custom",
                  "startdt": start.isoformat(), "enddt": end.isoformat(), "from": offset}
        data = get(SEARCH, params=params, headers=_headers(), pause=0.2).json()
        hits = data["hits"]["hits"]
        total = min(data["hits"]["total"]["value"], 10000)
        for h in hits:
            s = h["_source"]
            hits_seen += 1
            f = s.get("form") or s.get("file_type") or "?"
            forms[f] = forms.get(f, 0) + 1
            items = s.get("items") or []
            if "1.05" not in items:
                continue
            rows.append({
                "accession": s.get("adsh") or h["_id"].split(":")[0],
                "form": s.get("form") or s.get("file_type"),
                "file_date": s.get("file_date"),
                "items": items,
                "cik": (s.get("ciks") or [None])[0],
            })
        if not hits:
            break
        offset += len(hits)
    DIAG[f"{query} [{form}]"] = {"total_hits": total, "hits_read": hits_seen, "forms": forms, "with_item_1_05": len(rows)}
    df = pd.DataFrame(rows, columns=["accession", "form", "file_date", "items", "cik"])
    return df.drop_duplicates("accession")


def registrant_count() -> int:
    data = get(TICKERS, headers=_headers()).json()
    return len({v["cik_str"] for v in data.values()})


# --- All cyber-incident 8-Ks (Items 1.05, 8.01, 7.01), filtered (freeze decision 2, 22 Dec 2026) ---
import re  # noqa: E402

PHRASES = ('"cybersecurity incident"', '"cyber incident"', '"ransomware attack"', '"unauthorized access"',
           '"unauthorized third party"', '"threat actor"', '"Material Cybersecurity Incidents"', '"Item 1.05"')
STRONG = re.compile(r"cybersecurity incident|cyber incident|ransomware attack", re.I)
HAPPENED = re.compile(r"\b(detected|discovered|identified|became aware|determined that|was the (?:target|victim) of|"
                      r"experienced a|unauthorized (?:third party|actor|access to)[^.]{0,80}\b(?:on|between|in) "
                      r"(?:January|February|March|April|May|June|July|August|September|October|November|December))", re.I)
BOILER = re.compile(r"forward[- ]looking|safe harbor|risk factors|could adversely|may adversely|"
                    r"no assurance|including, but not limited to|such as", re.I)


def doc_kept(file_type: str | None) -> bool:
    """Only the 8-K's own text and press releases (EX-99.x) are read; contracts (EX-10) and
    other exhibits are skipped (the 22 Dec hand check found every false match was one)."""
    t = (file_type or "").upper()
    return t.startswith("8-K") or t.startswith("EX-99")


def describes_incident(text: str) -> bool:
    """True when a sentence that is not boilerplate names an incident and says it happened."""
    for sent in re.split(r"(?<=[.;])\s+", text):
        if STRONG.search(sent) or re.search(r"unauthorized|threat actor", sent, re.I):
            if HAPPENED.search(sent) and not BOILER.search(sent):
                return True
    return False


def item_kind(items: str) -> str:
    it = set((items or "").split(","))
    for k in ("1.05", "8.01", "7.01"):
        if k in it:
            return k
    return "other"


def _search_docs(query: str, start: dt.date, end: dt.date, form: str) -> list[dict]:
    rows, offset, total = [], 0, None
    while total is None or offset < total:
        params = {"q": query, "forms": form, "dateRange": "custom",
                  "startdt": start.isoformat(), "enddt": end.isoformat(), "from": offset}
        data = get(SEARCH, params=params, headers=_headers(), pause=0.2).json()
        hits = data["hits"]["hits"]
        total = min(data["hits"]["total"]["value"], 10000)
        for h in hits:
            src = h["_source"]
            rows.append({"accession": src.get("adsh") or h["_id"].split(":")[0], "form": form,
                         "doc": h["_id"].split(":", 1)[1] if ":" in h["_id"] else "",
                         "file_type": src.get("file_type") or "",
                         "file_date": src.get("file_date"), "items": ",".join(src.get("items") or []),
                         "cik": (src.get("ciks") or [None])[0]})
        if not hits:
            break
        offset += len(hits)
    return rows


def doc_text(cik, accession: str, doc: str) -> str:
    """A filing document as plain text (one request, 0.2 s pause); empty on failure."""
    if not (cik and doc):
        return ""
    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{doc}"
    try:
        html = get(url, headers=_headers(), pause=0.2).text
    except Exception:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def filings_cyber(start: dt.date, end: dt.date) -> pd.DataFrame:
    """One row per filing: kind (1.05, 8.01, 7.01, other) and counted (True for initial-8-K Item 1.05
    filings, and for initial Item 8.01/7.01 filings with a kept document describing an incident)."""
    cols = ["accession", "form", "file_date", "items", "cik", "kind", "counted", "doc"]
    rows, failed = [], []
    for q in PHRASES:
        for form in ("8-K", "8-K/A"):
            try:
                rows += _search_docs(q, start, end, form)
            except Exception as exc:   # one failing phrase must not lose the rest; recorded
                failed.append(f"{q} [{form}]: {type(exc).__name__}")
    DIAG["cyber_failed_queries"] = failed
    if failed and len(failed) == 2 * len(PHRASES):
        raise RuntimeError("every SEC full-text query failed: " + "; ".join(failed))
    if not rows:
        return pd.DataFrame(columns=cols)
    df = pd.DataFrame(rows)
    df["kept_doc"] = df["file_type"].map(doc_kept)
    out = []
    for acc, g in df.groupby("accession"):
        first = g.iloc[0]
        kind = item_kind(first["items"])
        docs = g[g["kept_doc"]].drop_duplicates("doc")
        counted = kind == "1.05" and first["form"] == "8-K"
        used = ""
        if first["form"] == "8-K" and kind in ("8.01", "7.01"):
            for d in docs.itertuples():
                if describes_incident(doc_text(first["cik"], acc, d.doc)):
                    counted, used = True, d.doc
                    break
        out.append({"accession": acc, "form": first["form"], "file_date": first["file_date"],
                    "items": first["items"], "cik": first["cik"], "kind": kind, "counted": bool(counted), "doc": used})
    return pd.DataFrame(out, columns=cols)

