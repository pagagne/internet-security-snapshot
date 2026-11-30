"""Research probe for the Shadowserver collector (author's decisions 29-30 Nov 2026).

Permission (ticket z25efzfv): 29 Nov "You can use a script to download the set of results needed
for the project and not for any commercial use. Please cite Shadowserver as the source." and
30 Nov "It may be easiest if you just scrape for such an amount, though you may end up triggering
a block, in that case try manually or maybe we can whitelist you when that happens." The scan API
is not offered; a honeypot API key is offered if scripted reading does not work.

Mode "dashboard" (default; the route the author chose on 30 Nov): read the public dashboard pages
for two named CVEs, slowly, to learn how the figures are laid out before the reader is written.
Fetches each CVE's statistics pages (time series by country for the vulnerable-device scans and
the honeypot exploitation view), saves the HTML privately, lists the same-site data addresses the
pages' scripts name, and fetches at most four of those. At most 12 requests in all, one every
6 seconds, every request naming the project. ANY refusal (HTTP 403 or 429, a challenge page, or a
connection reset) stops the probe at once: it is never retried or worked around; the next step is
to ask Shadowserver to allow-list the study.

Mode "api": the documented API with SHADOWSERVER_API_KEY and SHADOWSERVER_API_SECRET (the honeypot
key Shadowserver offered as a fallback): ping, key info, and each candidate method's help.

Private: results go to the private repository. Host-level data is never kept: anything that looks
like an IP address is blanked before saving.

    python -m snapshot.research.shadowserver_probe --out DIR [--mode dashboard|api]
"""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import socket

import requests

from ..collect import shadowserver as ss
from ..collect.http import UA

SITE = "https://dashboard.shadowserver.org"
SAMPLE = ("cve-2025-5777", "cve-2026-1281")   # two widely tracked attacked flaws (Citrix, Ivanti)
PAGES = (
    "/statistics/combined/time-series/?date_range=90&source=http_vulnerable&tag={tag}%2B&dataset=unique_ips&limit=100&group_by=geo&style=stacked",
    "/statistics/honeypot/vulnerability/time-series/?date_range=90&vulnerability={tag}&dataset=unique_ips&limit=100&group_by=geo&style=stacked",
)
PAUSE = 6.0
MAX_REQUESTS = 12
DATA_URL = re.compile(r"""["'](/[^"' ]*(?:json|data|api|export|csv)[^"' ]*)["']""", re.I)


class Refused(RuntimeError):
    pass


def _get(session, url: str, log: list) -> requests.Response:
    r = session.get(url, headers={"User-Agent": UA + " research probe, with permission (ticket z25efzfv)"}, timeout=(30, 90))
    challenge = r.status_code == 200 and re.search(r"captcha|cf-chl|challenge-platform|access denied", r.text[:4000], re.I)
    log.append({"url": url.replace(SITE, ""), "status": r.status_code, "bytes": len(r.content),
                "type": r.headers.get("content-type", ""), "challenge": bool(challenge)})
    if r.status_code in (401, 403, 429) or challenge:
        raise Refused(f"{r.status_code} on {url.replace(SITE, '')}")
    return r


def reach(session=None) -> dict:
    """Rebuilt 30 Nov 2026 after the first run's connect timeout: is the name resolvable, does the
    dashboard's front page answer, and does Shadowserver's main website answer? Two requests."""
    s = session or requests.Session()
    out = {}
    for host in ("dashboard.shadowserver.org", "www.shadowserver.org"):
        try:
            out[host + " addresses"] = sorted({a[4][0].count(":") and "ipv6" or "ipv4" for a in socket.getaddrinfo(host, 443)})
        except OSError as exc:
            out[host + " addresses"] = f"no address: {exc}"
    for url in (SITE + "/", "https://www.shadowserver.org/"):
        try:
            r = s.get(url, headers={"User-Agent": UA + " research probe, with permission (ticket z25efzfv)"}, timeout=(30, 90))
            out[url] = r.status_code
        except (requests.ConnectionError, requests.Timeout) as exc:
            out[url] = type(exc).__name__
        time.sleep(PAUSE)
    return out


def dashboard(out: Path, session=None, pause: float = PAUSE) -> dict:
    s = session or requests.Session()
    log, found, n = [], set(), 0
    res = {"site": SITE, "requests": log, "stopped": None, "data_urls": []}
    if session is None:
        res["reach"] = reach(s)
        n = 2
        if res["reach"].get(SITE + "/") != 200:
            res["stopped"] = f"dashboard front page did not answer ({res['reach'].get(SITE + '/')}). Not retried."
            return res
    try:
        for tag in SAMPLE:
            for k, tmpl in enumerate(PAGES):
                if n >= MAX_REQUESTS:
                    break
                url = SITE + tmpl.format(tag=tag)
                r = _get(s, url, log); n += 1
                (out / f"page-{tag}-{k}.html").write_text(ss.IP_RE.sub("[removed]", r.text))
                for m in DATA_URL.findall(r.text):
                    if urlparse(urljoin(SITE, m)).netloc == urlparse(SITE).netloc:
                        found.add(m)
                time.sleep(pause)
        res["data_urls"] = sorted(found)
        for m in sorted(found)[:4]:
            if n >= MAX_REQUESTS:
                break
            r = _get(s, urljoin(SITE, m), log); n += 1
            name = re.sub(r"[^A-Za-z0-9]+", "-", m)[:80]
            (out / f"data-{name}.txt").write_text(ss.IP_RE.sub("[removed]", r.text[:200000]))
            time.sleep(pause)
    except Refused as exc:
        res["stopped"] = f"refused: {exc}. Not retried. Next: ask Shadowserver to allow-list the study."
    except (requests.ConnectionError, requests.Timeout) as exc:
        res["stopped"] = f"connection problem: {type(exc).__name__}. Not retried."
    return res


def api(out: Path) -> dict:
    key, secret = ss.credentials()
    return {"discovery": ss.discover(key, secret)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["dashboard", "api"], default="dashboard")
    ap.add_argument("--start", default="")
    ap.add_argument("--end", default="")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.mode == "api":
        try:
            res = api(out)
        except ss.ShadowserverError as exc:
            res = {"not_run": str(exc)}
    else:
        res = dashboard(out)
    (out / "shadowserver_probe.json").write_text(json.dumps(res, indent=1, default=str))
    reqs = res.get("requests", [])
    print(f"shadowserver_probe ({a.mode}): {len(reqs)} requests; "
          f"{'stopped: ' + res['stopped'] if res.get('stopped') else 'no refusal'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
