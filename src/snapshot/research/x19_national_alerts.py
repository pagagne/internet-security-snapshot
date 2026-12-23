"""X19 reading: national exploitation alerts against CISA KEV (author, 23 Dec 2026, card "Autonomy
now + three collectors"; exploratory, private, never scored).

The two agencies adopted on 28-29 Oct 2026: CERT-FR (alert feed, Licence ouverte) and JPCERT/CC
(注意喚起 alerts; quoting with source allowed, courtesy notice confirmed 3 Nov). For each alert:
agency, alert id, alert date and the CVEs it names; then, per CVE, whether and when CISA KEV listed
it, and the days between (negative: the agency alerted first). Requests are few and spaced
(2 seconds), with the study's User-Agent. Each alert page is read once.

Sources: https://www.cert.ssi.gouv.fr/alerte/feed/ (CERT-FR moved to cert.cyber.gouv.fr; the feed
lists all alerts, each linking its page) and https://www.jpcert.or.jp/at/<year>.html (the yearly
alert index, each linking /at/<year>/at<yy><nnnn>.html).
"""
from __future__ import annotations

import argparse
import re
import time
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests

from ..collect.http import UA
from .kevlite import kev_table, quarter

CERTFR_FEED = "https://www.cert.ssi.gouv.fr/alerte/feed/"
JPCERT_INDEX = "https://www.jpcert.or.jp/at/{year}.html"
CVE = re.compile(r"CVE-\d{4}-\d{4,7}", re.I)
NOTES: list[str] = []


def _get(url: str):
    time.sleep(2)
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
        if r.ok:
            return r
        NOTES.append(f"{url}: HTTP {r.status_code}")
    except requests.RequestException as e:
        NOTES.append(f"{url}: {type(e).__name__}")
    return None


def certfr(since: pd.Timestamp) -> list[dict]:
    r = _get(CERTFR_FEED)
    if r is None:
        return []
    rows = []
    for item in ET.fromstring(r.content).iter("item"):
        link = (item.findtext("link") or "").strip()
        try:
            date = pd.Timestamp(parsedate_to_datetime(item.findtext("pubDate") or ""))
        except (TypeError, ValueError):
            continue
        if date < since or not link:
            continue
        page = _get(link)
        text = (item.findtext("description") or "") + (page.text if page is not None else "")
        for c in sorted(set(x.upper() for x in CVE.findall(text))):
            rows.append({"agency": "CERT-FR", "alert": link.rstrip("/").rsplit("/", 1)[-1], "alert_date": date, "cve_id": c})
    NOTES.append(f"CERT-FR alerts since {since.date()}: {len({r['alert'] for r in rows})} with CVEs")
    return rows


def jpcert(years: list[int]) -> list[dict]:
    rows = []
    for y in years:
        idx = _get(JPCERT_INDEX.format(year=y))
        if idx is None:
            continue
        idx.encoding = idx.apparent_encoding or "utf-8"
        links = sorted(set(re.findall(rf'href="(/at/{y}/at\d{{6}}\.html)"', idx.text)))
        for l in links:
            page = _get(urljoin("https://www.jpcert.or.jp", l))
            if page is None:
                continue
            page.encoding = page.apparent_encoding or "utf-8"
            m = re.search(r"(20\d\d)-(\d\d)-(\d\d)", page.text)
            date = pd.Timestamp(f"{m.group(1)}-{m.group(2)}-{m.group(3)}", tz="UTC") if m else pd.NaT
            for c in sorted(set(x.upper() for x in CVE.findall(page.text))):
                rows.append({"agency": "JPCERT/CC", "alert": l.rsplit("/", 1)[-1].removesuffix(".html"), "alert_date": date, "cve_id": c})
        NOTES.append(f"JPCERT/CC {y}: {len(links)} alerts listed")
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start"); ap.add_argument("--end")   # accepted for the research workflow; unused
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    since = pd.Timestamp("2025-01-01", tz="UTC")
    rows = certfr(since) + jpcert([2025, 2026])
    t = pd.DataFrame(rows, columns=["agency", "alert", "alert_date", "cve_id"])
    t["alert_date"] = pd.to_datetime(t["alert_date"], errors="coerce", utc=True)
    kev = kev_table()[["cve_id", "date_added"]].rename(columns={"date_added": "kev_added"})
    t = t.merge(kev, on="cve_id", how="left")
    t["in_kev"] = t["kev_added"].notna()
    t["days_alert_minus_kev"] = (t["alert_date"] - t["kev_added"]).dt.days
    t["alert_quarter"] = t["alert_date"].map(quarter)
    t.to_csv(a.out / "x19_national_alerts.csv", index=False)
    L = ["# X19: national exploitation alerts against CISA KEV (exploratory, private)", "",
         "Notes: " + " | ".join(NOTES), "",
         "Per agency and quarter: CVEs alerted / also in KEV / alerted before KEV listed them", ""]
    for (ag, q), g in t.groupby(["agency", "alert_quarter"]):
        L.append(f"- {ag} {q}: {g['cve_id'].nunique()} / {int(g.loc[g['in_kev'], 'cve_id'].nunique())} / "
                 f"{int(g.loc[g['days_alert_minus_kev'] < 0, 'cve_id'].nunique())}")
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print(f"x19 done: {len(t)} alert-CVE rows")
    return 0 if len(t) else 1


if __name__ == "__main__":
    raise SystemExit(main())
