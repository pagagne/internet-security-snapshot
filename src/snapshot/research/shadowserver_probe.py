"""Research probe (schedule item shadowserver-collector, author 29 Nov 2026): what Shadowserver's
documented API returns for the study, before any query is fixed in config/shadowserver.yaml.

Permission 29 Nov 2026 (ticket z25efzfv): by script, the results the study needs, non-commercial,
citing Shadowserver. Documented API only; the dashboard pages are never read by a script.

Steps: discovery (test/ping, key/info, {"help": true} on each candidate method; no data rows),
then, only if config/shadowserver.yaml already lists queries, one sample call per query for two
CVEs. About ten calls in all, one a second. Every answer is scrubbed of host-level fields and
IP-like strings before it is written. Needs SHADOWSERVER_API_KEY and SHADOWSERVER_API_SECRET; with
neither it writes a note and stops. Private: results go to the private repository.

    python -m snapshot.research.shadowserver_probe --out DIR
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ..collect import shadowserver as ss

SAMPLE = ("CVE-2025-55182", "CVE-2026-1281")   # two recent, widely tracked attacked flaws


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", default="")
    ap.add_argument("--end", default="")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        key, secret = ss.credentials()
    except ss.ShadowserverError as exc:
        (out / "shadowserver_probe.md").write_text(f"# Shadowserver probe\n\nNot run: {exc}\n")
        print("shadowserver_probe: no key yet")
        return 0
    res = {"discovery": ss.discover(key, secret)}
    queries = ss.load_queries()
    if queries:
        table, summary = ss.fetch(list(SAMPLE), a.start or "2026-10-01", a.end or "2026-11-30",
                                  key=key, secret=secret, queries=queries)
        res["sample_summary"] = summary
        res["sample_columns"] = list(table.columns)
        table.head(50).to_csv(out / "shadowserver_sample.csv", index=False)
    (out / "shadowserver_probe.json").write_text(json.dumps(res, indent=1, default=str))
    d = res["discovery"]
    lines = ["# Shadowserver probe", "", f"- ping: {'ok' if 'error' not in d.get('test/ping', {}) else d['test/ping']['error']}",
             f"- key info: {'ok' if 'error' not in d.get('key/info', {}) else d['key/info']['error']}", ""]
    for m, v in d["methods"].items():
        lines.append(f"- {m}: " + (f"error: {v['error']}" if isinstance(v, dict) and 'error' in v else "answered help"))
    (out / "shadowserver_probe.md").write_text("\n".join(lines) + "\n")
    ok = sum(1 for v in d["methods"].values() if not (isinstance(v, dict) and "error" in v))
    print(f"shadowserver_probe: {ok} of {len(d['methods'])} methods answered")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
