"""X25 sweep addition: the Official MCP Registry (author's decision 30 Nov 2026, BUILD_OUT item
59d, option A; schedule item mcp-registry-sweep). Run with each AI tool sweep (task mcp_registry,
first with the 6 Jan 2027 pilot sweep); output private.

Reads registry.modelcontextprotocol.io /v0/servers with cursor paging, no key, one request a
second at most (the terms ask that the service is not disrupted; the data is CC0, credited "data
comes from the Official MCP Registry"; a preview service whose data may reset). For each server
name the earliest publishedAt seen across its versions is its listing date. Counts, never names:

- new servers listed per month;
- the share of servers whose latest version is marked deprecated (or deleted), by listing month;
- publishers by namespace kind: a GitHub account (io.github.*) or a verified own domain.

It shows how fast agents gain new abilities, not harm: the registry flags nothing. Conflict of
interest, labelled wherever it is reported: the MCP standard was created by Anthropic, whose
model does the study's analysis.

    python -m snapshot.research.mcp_registry --out DIR [--max-pages 400]
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import time
from pathlib import Path

import requests

URL = "https://registry.modelcontextprotocol.io/v0/servers"
UA = "internet-security-snapshot research (X25 MCP Registry count; github.com/pagagne/internet-security-snapshot)"
OFFICIAL = "io.modelcontextprotocol.registry/official"
CREDIT = "Data comes from the Official MCP Registry."
PAUSE = 1.0


def official(entry: dict) -> dict:
    """The registry's own metadata for one entry: it sits under _meta['io.modelcontextprotocol.
    registry/official'], a key with dots and a slash (the 16 Nov probe split it wrongly)."""
    for meta in (entry.get("_meta"), (entry.get("server") or {}).get("_meta")):
        if isinstance(meta, dict) and isinstance(meta.get(OFFICIAL), dict):
            return meta[OFFICIAL]
    return {}


def name_of(entry: dict) -> str:
    return (entry.get("server") or entry).get("name", "") or ""


def namespace_kind(name: str) -> str:
    """Reverse-DNS namespace: io.github.<account>/... (or any namespace naming GitHub) is a GitHub
    account; anything else a verified domain. The 2 Dec trial counted no GitHub accounts at all,
    so the first labels are also counted (diagnostic, never a publisher's name)."""
    ns = name.split("/", 1)[0].lower()
    if not ns:
        return "unknown"
    return "github_account" if ("github" in ns.split(".")[:2] or ns.startswith("io.github")) else "own_domain"


def first_label(name: str) -> str:
    return name.split("/", 1)[0].split(".", 1)[0].lower() or "-"


def _date(v) -> dt.date | None:
    try:
        return dt.datetime.fromisoformat(str(v).replace("Z", "+00:00")).date()
    except (TypeError, ValueError):
        return None


def summarise(entries: list[dict]) -> dict:
    first: dict[str, dt.date] = {}
    latest_status: dict[str, str] = {}
    for e in entries:
        n, m = name_of(e), official(e)
        if not n:
            continue
        d = _date(m.get("publishedAt"))
        if d and (n not in first or d < first[n]):
            first[n] = d
        if m.get("isLatest") or n not in latest_status:
            latest_status[n] = (m.get("status") or "active").lower()
    months = collections.Counter(f"{d:%Y-%m}" for d in first.values())
    dep = collections.Counter(f"{first[n]:%Y-%m}" for n, s in latest_status.items()
                              if n in first and s in ("deprecated", "deleted"))
    kinds = collections.Counter(namespace_kind(n) for n in first)
    labels = collections.Counter(first_label(n) for n in first)
    return {"servers": len(first), "entries": len(entries), "by_month": dict(sorted(months.items())),
            "deprecated_by_month": dict(sorted(dep.items())), "namespace_kinds": dict(kinds), "first_labels": dict(labels.most_common(15)),
            "deprecated_share": (sum(dep.values()) / len(first)) if first else None}


def fetch(max_pages: int, session=None) -> tuple[list[dict], bool]:
    """All entries, paging with the registry's cursor; (entries, complete)."""
    s = session or requests.Session()
    s.headers["User-Agent"] = UA
    out, cursor = [], None
    for _ in range(max_pages):
        params = {"limit": 100, "version": "latest"} | ({"cursor": cursor} if cursor else {})
        for attempt in range(3):
            r = s.get(URL, params=params, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(float(r.headers.get("Retry-After", 30 * (attempt + 1))))
                continue
            break
        r.raise_for_status()
        body = r.json()
        out += body.get("servers") or []
        cursor = (body.get("metadata") or {}).get("nextCursor") or (body.get("metadata") or {}).get("next_cursor")
        if not cursor:
            return out, True
        time.sleep(PAUSE)
    return out, False


def _latest_previous(folder: Path) -> Path | None:
    files = sorted(folder.glob("*-names.sha256.txt")) if folder.exists() else []
    return files[-1] if files else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--max-pages", type=int, default=1500)
    ap.add_argument("--previous", type=Path, default=None, help="the previous sweep's names file (hashed)")
    ap.add_argument("--start")   # accepted for the research workflow; unused
    ap.add_argument("--end")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    entries, complete = fetch(a.max_pages)
    S = summarise(entries) | {"complete": complete, "read_at": f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC",
                              "not_latest_entries": sum(1 for e in entries if official(e).get("isLatest") is False)}
    # 2 Dec trials: every version is its own entry (150,000 entries in 1,500 pages and still not
    # complete), so the read asks for latest versions only; a server's listing month is then the
    # date of its latest version, so new servers per quarter come from comparing sweeps: each
    # sweep keeps its servers' names as hashes only (private), and the next sweep counts the new.
    hashes = sorted({hashlib.sha256(name_of(e).encode()).hexdigest()[:16] for e in entries if name_of(e)})
    (a.out / "names.sha256.txt").write_text("\n".join(hashes) + "\n")
    prev = None
    prev_file = a.previous or _latest_previous(Path("exploratory/mcp_registry_sweeps"))
    if prev_file and prev_file.exists():
        old = set(prev_file.read_text().split())
        prev = {"previous": prev_file.name, "new_since": len(set(hashes) - old), "gone_since": len(old - set(hashes))}
    S["since_previous_sweep"] = prev
    (a.out / "mcp_registry.json").write_text(json.dumps(S, indent=1))
    with open(a.out / "compact.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "new_servers", "now_deprecated"])
        for m, n in S["by_month"].items():
            w.writerow([m, n, S["deprecated_by_month"].get(m, 0)])
    L = ["# Official MCP Registry count (X25, exploratory)", "", CREDIT,
         "Conflict of interest: the MCP standard was created by Anthropic, whose model does the study's analysis.", "",
         f"Read {S['read_at']}: {S['entries']:,} entries, {S['servers']:,} servers"
         + ("" if complete else f" (stopped after {a.max_pages} pages; not complete)") + ".", "",
         f"Publishers: {S['namespace_kinds'].get('github_account', 0):,} GitHub-account namespaces, "
         f"{S['namespace_kinds'].get('own_domain', 0):,} own-domain namespaces "
         f"(first labels: {', '.join(f'{k} {v}' for k, v in S['first_labels'].items())}).",
         f"Deprecated or deleted now: {S['deprecated_share']:.1%}." if S["deprecated_share"] is not None else "", "",
         ("New servers since the previous sweep ({previous}): {new_since:,}; gone: {gone_since:,}.".format(**S["since_previous_sweep"])
          if S["since_previous_sweep"] else "No previous sweep to compare with (first reading)."),
         f"Entries that were not a latest version: {S['not_latest_entries']:,} (0 means the registry honoured version=latest).", "",
         "Servers by month of their latest version (now deprecated):", ""]
    L += [f"- {m}: {n} ({S['deprecated_by_month'].get(m, 0)})" for m, n in S["by_month"].items()]
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print(f"MCP registry: {S['servers']} servers ({'complete' if complete else 'partial'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
