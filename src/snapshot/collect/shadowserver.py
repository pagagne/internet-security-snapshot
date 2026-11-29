"""Shadowserver: exposure and honeypot statistics for the quarter's named CVEs, through
Shadowserver's documented API.

Permission (29 Nov 2026, ticket z25efzfv, docs/PERMISSIONS.md): "You can use a script to download
the set of results needed for the project and not for any commercial use. Please cite
Shadowserver as the source." The study also keeps to what it offered: aggregate, CVE-level and
country-level figures only; no host-level data, no IP addresses, nothing resold, no scanning of
its own. The public dashboard has no download route and its terms forbid scraping, so the study
uses only the documented API (author's decision, 29 Nov 2026), with a key Shadowserver issues.

API mechanics (github.com/The-Shadowserver-Foundation/api_utils/wiki, "call_api Documentation"):
every call is an HTTP POST of a JSON body to https://transform.shadowserver.org/api2/<method>;
the body carries the field "apikey"; the header HMAC2 carries the hex HMAC-SHA256 of the exact
body bytes, keyed with the client's secret. Most methods answer {"help": true} with their fields.

Two stages, because the method and fields for each measure are only known once the key works:
  discover()  test/ping, key/info, and {"help": true} on each candidate method. No data rows.
  fetch()     the queries listed in config/shadowserver.yaml, one call per named CVE, rows kept
              only as aggregates (any host-level field is dropped and counted).
Until config/shadowserver.yaml lists a query, the pull runs discover() only and says so.

Needs the GitHub secrets SHADOWSERVER_API_KEY and SHADOWSERVER_API_SECRET (never printed).
Everything it writes stays in the private part of the bundle (config/sources.yaml raw_public
false); figures derived from it are published credited to Shadowserver after the author's review.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import time
from pathlib import Path

import pandas as pd
import requests
import yaml

from .http import UA, note_status

BASE = "https://transform.shadowserver.org/api2/"
CREDIT = "Source: The Shadowserver Foundation (https://www.shadowserver.org), used with permission for non-commercial research"
CONFIG = Path(__file__).resolve().parents[3] / "config" / "shadowserver.yaml"
PAUSE = 1.0   # seconds between calls: a polite rate for a volunteer organisation

# Methods asked for their fields in discovery. Names from Shadowserver's published API listing;
# a method the key may not use simply answers with an error, which is recorded, not retried.
CANDIDATES = ("honeypot/common-vulnerabilities", "honeypot/exploited-vulnerabilities",
              "honeypot/vulnerability-count", "scan/stats", "reports/stats", "reports/types")

# Field names that would carry host-level data. Rows are aggregates; any such field is dropped.
HOST_FIELD = re.compile(r"^(ip|ipaddr|ip_address|src_ip|dst_ip|source_ip|dest_ip|ipv4|ipv6|hostname|host"
                        r"|url|http_url|domain|mac|serial|device_id)$", re.I)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\b(?:[0-9a-f]{1,4}:){3,7}[0-9a-f]{1,4}\b", re.I)


class ShadowserverError(RuntimeError):
    pass


def credentials() -> tuple[str, str]:
    key, secret = os.environ.get("SHADOWSERVER_API_KEY"), os.environ.get("SHADOWSERVER_API_SECRET")
    if not key or not secret:
        raise ShadowserverError("SHADOWSERVER_API_KEY and SHADOWSERVER_API_SECRET are not set: the "
                                "Shadowserver pull needs the key and secret Shadowserver issues "
                                "(GitHub secrets; docs/PERMISSIONS.md)")
    return key, secret


def body_bytes(key: str, fields: dict | None = None) -> bytes:
    """The exact request body: compact JSON with the API key first, then the method's fields."""
    return json.dumps({"apikey": key, **(fields or {})}, separators=(",", ":")).encode()


def sign(body: bytes, secret: str) -> str:
    """Hex HMAC-SHA256 of the body bytes, keyed with the secret (the HMAC2 header)."""
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def call(method: str, fields: dict | None = None, *, key: str, secret: str,
         tries: int = 3, timeout: int = 60, session=None):
    """One signed POST; JSON answer. Retries only on 429 and 5xx, with growing pauses."""
    if not re.fullmatch(r"[a-z0-9_-]+(/[a-z0-9_-]+)+", method):
        raise ValueError(f"bad method name: {method!r}")
    s = session or requests
    url = BASE + method
    body = body_bytes(key, fields)
    headers = {"User-Agent": UA, "Content-Type": "application/json", "HMAC2": sign(body, secret)}
    last = None
    for i in range(tries):
        try:
            r = s.post(url, data=body, headers=headers, timeout=timeout)
        except (requests.ConnectionError, requests.Timeout) as exc:
            last = exc
            time.sleep(min(60, 5 * 2 ** i))
            continue
        note_status(url, r.status_code)
        if r.status_code in (429, 500, 502, 503, 504):
            last = ShadowserverError(f"{method}: HTTP {r.status_code}")
            time.sleep(min(60, 5 * 2 ** i))
            continue
        if r.status_code != 200:
            raise ShadowserverError(f"{method}: HTTP {r.status_code}")
        try:
            return r.json()
        except ValueError:
            raise ShadowserverError(f"{method}: answer is not JSON")
    raise ShadowserverError(f"{method}: no answer after {tries} tries ({last})")


def scrub(x):
    """Remove host-level fields and anything that looks like an IP address, at any depth."""
    if isinstance(x, dict):
        return {k: scrub(v) for k, v in x.items() if not HOST_FIELD.match(str(k))}
    if isinstance(x, list):
        return [scrub(v) for v in x]
    if isinstance(x, str) and IP_RE.search(x):
        return "[removed]"
    return x


def discover(key: str, secret: str, methods=CANDIDATES, session=None, pause: float = PAUSE) -> dict:
    """What the key can reach: ping, key info (scrubbed), and each candidate's help. No data rows."""
    out: dict = {"base": BASE, "methods": {}}
    for name, fields in (("test/ping", None), ("key/info", None)):
        try:
            out[name] = scrub(call(name, fields, key=key, secret=secret, session=session))
        except ShadowserverError as exc:
            out[name] = {"error": str(exc)}
        time.sleep(pause)
    for m in methods:
        try:
            out["methods"][m] = scrub(call(m, {"help": True}, key=key, secret=secret, session=session))
        except ShadowserverError as exc:
            out["methods"][m] = {"error": str(exc)}
        time.sleep(pause)
    return out


def load_queries(path: Path = CONFIG) -> list[dict]:
    """The configured queries: [{measure, method, fields}], fields may use {cve}, {tag}, {start},
    {end}. Empty until discovery has shown the right method and fields."""
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text()) or {}
    qs = data.get("queries") or []
    for q in qs:
        if not {"measure", "method"} <= set(q):
            raise ValueError(f"config/shadowserver.yaml: a query needs measure and method: {q}")
    return qs


def _fill(v, ctx: dict):
    if isinstance(v, str):
        return v.format(**ctx)
    if isinstance(v, list):
        return [_fill(x, ctx) for x in v]
    if isinstance(v, dict):
        return {k: _fill(x, ctx) for k, x in v.items()}
    return v


def rows_from(answer) -> list[dict]:
    """Flatten an answer into rows: a list of dicts, or {"data"|"results"|"rows": [...]}, or a
    two-dimensional array whose first row is a header."""
    if isinstance(answer, dict):
        for k in ("data", "results", "rows", "result"):
            if isinstance(answer.get(k), list):
                return rows_from(answer[k])
        return [answer]
    if isinstance(answer, list) and answer:
        if all(isinstance(r, dict) for r in answer):
            return answer
        if all(isinstance(r, list) for r in answer) and all(isinstance(c, str) for c in answer[0]):
            head = answer[0]
            return [dict(zip(head, r)) for r in answer[1:]]
    return []


def fetch(cves: list[str], start: str, end: str, *, key: str, secret: str, queries=None,
          session=None, pause: float = PAUSE) -> tuple[pd.DataFrame, dict]:
    """One call per (query, CVE). Returns the aggregate rows and a summary (calls, errors, and how
    many host-level fields were dropped)."""
    queries = load_queries() if queries is None else queries
    rows, summary = [], {"calls": 0, "errors": 0, "host_fields_dropped": 0, "measures": {}}
    for q in queries:
        n = 0
        for cve in cves:
            ctx = {"cve": cve.upper(), "tag": cve.lower(), "start": start, "end": end}
            try:
                ans = call(q["method"], _fill(q.get("fields") or {}, ctx), key=key, secret=secret, session=session)
            except ShadowserverError:
                summary["errors"] += 1
                ans = None
            summary["calls"] += 1
            for r in rows_from(ans) if ans is not None else []:
                kept = {k: v for k, v in r.items() if not HOST_FIELD.match(str(k))}
                summary["host_fields_dropped"] += len(r) - len(kept)
                kept = scrub(kept)
                rows.append({"measure": q["measure"], "cve_id": cve.upper(), **kept})
                n += 1
            time.sleep(pause)
        summary["measures"][q["measure"]] = n
    return pd.DataFrame(rows), summary
