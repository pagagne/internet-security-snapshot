"""X26 quarterly reading: how much people hand over to AI (author's decisions 19 Nov 2026, cards;
schedule item x26-build). Exploratory, never scored; private output; first reading with the
Q1 2027 report. Built on the 19 Nov probe (snapshot.research.x26_probe).

For a quarter (--start, --end):

1. Software work (GitHub search, counts only): for each month, all pull requests opened, and
   for each AI coding agent the pull requests it opened and how many were merged. Agents with
   their own app account are the main, exact figure; branch-name prefixes are a marked estimate.
   For each exact agent, a sample of up to 100 merged pull requests in the quarter is checked
   for commits by anyone other than the agent ("merged with no human change"). No repository or
   user names are kept.
2. Web tasks (Cloudflare Radar, CC BY-NC 4.0): AI bot traffic by crawl purpose, the summary for
   the quarter and the daily series, dated.
3. OpenRouter's task classification (CC BY 4.0), saved as read, dated.
4. The Anthropic Economic Index's release metadata (conflict of interest: Claude does the
   study's analysis; never reported alone).

    python -m snapshot.research.x26_reading --start 2027-01-01 --end 2027-03-31 --out DIR
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path

from snapshot.research import x26_probe as P

SAMPLE = 100
WAITS = (60, 120, 240)   # 2 Dec trial: GitHub's search API answered 403 (secondary limit) to some searches


def _patient(url: str, headers: dict, params: dict | None = None, pause: float = 1.0):
    """P._get, waiting and trying again (at most three more times) when GitHub answers 403 or 429."""
    import time
    body, st = P._get(url, headers, params, pause)
    for w in WAITS:
        if st not in (403, 429):
            break
        time.sleep(w)
        body, st = P._get(url, headers, params, pause)
    return body, st
CREDITS = ["GitHub search (counts only)", "Cloudflare Radar, CC BY-NC 4.0",
           "OpenRouter, CC BY 4.0", "Anthropic Economic Index (conflict of interest: Claude does the analysis)"]


def months(start: str, end: str) -> list[tuple[str, str]]:
    s, e = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    out, d = [], s.replace(day=1)
    while d <= e:
        nxt = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
        out.append((max(d, s).isoformat(), min(nxt - dt.timedelta(days=1), e).isoformat()))
        d = nxt
    return out


def github(start: str, end: str, get=_patient, pause: float = P.SEARCH_PAUSE) -> dict:
    h = P.gh_headers()
    res = {"months": {}, "sample": {}}
    for a, b in months(start, end):
        body, st = get(f"{P.GH}/search/issues", h, {"q": f"is:pr created:{a}..{b}", "per_page": 1}, pause)
        m = {"all_prs": (body or {}).get("total_count") if st == "ok" else f"error {st}", "agents": {}}
        for name, ag in P.AGENTS.items():
            b1, s1 = get(f"{P.GH}/search/issues", h, {"q": P.query(ag, a, b), "per_page": 1}, pause)
            b2, s2 = get(f"{P.GH}/search/issues", h, {"q": P.query(ag, a, b, True), "per_page": 1}, pause)
            m["agents"][name] = {"kind": "exact" if "author" in ag else "estimate",
                                 "opened": (b1 or {}).get("total_count") if s1 == "ok" else f"error {s1}",
                                 "merged": (b2 or {}).get("total_count") if s2 == "ok" else f"error {s2}"}
        res["months"][a[:7]] = m
    for name, ag in P.AGENTS.items():
        if "author" not in ag:
            continue
        body, st = get(f"{P.GH}/search/issues", h, {"q": P.query(ag, start, end, True), "per_page": SAMPLE,
                                                     "sort": "created", "order": "desc"}, pause)
        checked = changed = errors = 0
        for it in (body or {}).get("items", [])[:SAMPLE] if st == "ok" else []:
            url = (it.get("pull_request") or {}).get("url")
            if not url:
                continue
            commits, sc = get(url + "/commits", h, {"per_page": 100}, 1.0)
            if sc != "ok" or not isinstance(commits, list):
                errors += 1
                continue
            checked += 1
            changed += P.human_changed(commits)
        res["sample"][name] = {"checked": checked, "with_human_commit": changed, "errors": errors,
                               "note": "newest merged pull requests in the quarter as search returns them; not random"}
    return res


def radar(start: str, end: str, get=P._get) -> dict:
    t = os.environ.get("CLOUDFLARE_TOKEN", "")
    if not t:
        return {"status": "no CLOUDFLARE_TOKEN"}
    h = {"Authorization": f"Bearer {t}"}
    span = {"dateStart": f"{start}T00:00:00Z", "dateEnd": f"{end}T23:59:59Z", "format": "json"}
    out = {}
    for key, path, extra in (("summary", "/ai/bots/summary/crawl_purpose", {}),
                             ("daily", "/ai/bots/timeseries_groups/crawl_purpose", {"aggInterval": "1d"})):
        body, st = get(P.RADAR + path, h, span | extra)
        out[key] = {"status": st, "result": (body or {}).get("result") if st == "ok" else None}
    return out


def openrouter(get=P._get) -> dict:
    k = os.environ.get("OPENROUTER_API_KEY", "")
    if not k:
        return {"status": "no OPENROUTER_API_KEY"}
    body, st = get("https://openrouter.ai/api/v1/classifications/task", {"Authorization": f"Bearer {k}"})
    return {"status": st, "data": body if st == "ok" else None}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    R = {"read_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "window": [a.start, a.end],
         "credits": CREDITS, "github": github(a.start, a.end), "radar": radar(a.start, a.end),
         "openrouter": openrouter(), "economic_index": P.hf_part()}
    (a.out / "x26.json").write_text(json.dumps(R, indent=1, default=str))
    L = ["# X26 quarterly reading (exploratory, never scored)", "", f"Window {a.start} to {a.end}; read {R['read_at']}.",
         "Credits: " + "; ".join(CREDITS) + ".", "", "## Pull requests by AI coding agents", ""]
    for mo, m in R["github"]["months"].items():
        L.append(f"- {mo}: all pull requests {m['all_prs']}")
        L += [f"  - {n} ({r['kind']}): opened {r['opened']}, merged {r['merged']}" for n, r in m["agents"].items()]
    L += ["", "Merged with no human change (sample):", ""]
    L += [f"- {n}: {s['checked'] - s['with_human_commit']} of {s['checked']} checked" for n, s in R["github"]["sample"].items()]
    L += ["", f"Radar: summary {R['radar'].get('summary', {}).get('status', R['radar'].get('status'))}, "
          f"daily {R['radar'].get('daily', {}).get('status', '-')}; OpenRouter: {R['openrouter']['status']}; "
          f"Economic Index: {R['economic_index'].get('status')}."]
    (a.out / "summary.md").write_text("\n".join(L) + "\n")
    print("x26_reading done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
