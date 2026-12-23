"""The AI-attack log's quarterly questions (X3; author, 20 Dec 2026, BUILD_OUT item 62).

Exploratory: never scored, never a label. Written down before the 29 Dec 2026 freeze and locked
with the sweep lists, so each new quarter tests the same questions:

1. The race case by case: for each case naming a CVE, days from the flaw going public and from
   its fix to the first reported AI use, and the age of the flaws used (over a year old or not).
2. The share of cases that got in through a known flaw.
3. AI-found versus AI-used: CVEs counted in the AI-credit measure (T7) that later appear in a case.
4. Autonomy and model type: the agent-run share, the human-approval step, open versus closed models.
5. A rough estimate of unreported cases from the overlap of two finding routes (Chapman's
   capture-recapture estimator; the routes are not fully independent, so it is a rough guide).
6. The reporting lag: days from the attack to its public report, where the attack date is known
   (a month-only date counts as the 15th; 23 Dec 2026).

Beside them, the two counts of risk R7 (23 Dec 2026): cases found by routes already in use before the
quarter, and by all routes, so a wider search is not read as more attacks.

Only counted cases (primary reports) enter; corroborated-only cases are listed beside, never
counted (author, 19 Dec 2026). Cases marked as AI systems being attacked (ai_victim, freeze item
N3) and evaluation escapes (logged beside since 26 Oct 2026) are kept apart from the attack counts.
"""
from __future__ import annotations

import datetime as dt
import re
from statistics import median


def _d(s) -> dt.date | None:
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def _quarter_of(day: dt.date) -> str:
    return f"{day.year}Q{(day.month - 1) // 3 + 1}"


def cases(rows: list[dict], quarter: str | None = None) -> list[dict]:
    """Counted, non-victim cases, optionally only those reported in `quarter` (e.g. '2026Q4')."""
    out = [r for r in rows if r.get("source_grade", "primary") != "corroborated"
           and str(r.get("ai_victim", "")).lower() != "yes"
           and r.get("ai_role") != "evaluation_escape"]          # logged beside, never counted (26 Oct 2026)
    if quarter:
        out = [r for r in out if (d := _d(r.get("date_reported"))) and _quarter_of(d) == quarter]
    return out


def _cves(r: dict) -> list[str]:
    return re.findall(r"CVE-\d{4}-\d{4,}", r.get("cve_ids", "") or "")


ATTACK_DATE_WORDS = {"not stated", "not read", "to check"}


def attack_date_ok(s) -> bool:
    """Allowed attack_date values: YYYY-MM-DD, YYYY-MM, or one of ATTACK_DATE_WORDS (23 Dec 2026)."""
    s = str(s or "").strip()
    return s in ATTACK_DATE_WORDS or bool(re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?", s))


def _attack_d(s) -> dt.date | None:
    """An attack date; a month-only date ("2026-07") counts as the 15th (23 Dec 2026: about half
    the reports give only a month; the 15th keeps the error within about two weeks either way)."""
    s = str(s or "").strip()
    if re.fullmatch(r"\d{4}-\d{2}", s):
        s += "-15"
    return _d(s)


def _use_date(r: dict) -> tuple[dt.date | None, str]:
    """The attack date where known, else the report date (labelled)."""
    a = _attack_d(r.get("attack_date"))
    return (a, "attack date") if a else (_d(r.get("date_reported")), "report date")


def q1_race(rows: list[dict], published: dict[str, str], fixed: dict[str, str]) -> dict:
    """Days from publication and from fix to the first reported AI use, per case naming a CVE."""
    items = []
    for r in rows:
        use, basis = _use_date(r)
        for c in _cves(r):
            p, f = _d(published.get(c)), _d(fixed.get(c))
            items.append({"cve": c, "use_basis": basis,
                          "days_from_publication": (use - p).days if use and p else None,
                          "days_from_fix": (use - f).days if use and f else None,
                          "over_a_year_old": ((use - p).days > 365) if use and p else None})
    pub = [i["days_from_publication"] for i in items if i["days_from_publication"] is not None]
    fix = [i["days_from_fix"] for i in items if i["days_from_fix"] is not None]
    old = [i for i in items if i["over_a_year_old"] is not None]
    ok = lambda xs: len(xs) >= MIN_DATED                 # too few dated CVEs say nothing (22 Dec 2026)
    return {"cves": len(items), "dated_publication": len(pub), "dated_fix": len(fix),
            "median_days_from_publication": median(pub) if ok(pub) else None,
            "median_days_from_fix": median(fix) if ok(fix) else None,
            "share_over_a_year_old": round(sum(i["over_a_year_old"] for i in old) / len(old), 3) if ok(old) else None,
            "items": items}


MIN_DATED = 5


def q2_known_flaw(rows: list[dict]) -> dict:
    n = len(rows)
    k = sum(r.get("way_in") == "known_flaw" for r in rows)
    return {"cases": n, "known_flaw": k, "share": round(k / n, 3) if n else None}


def q3_found_and_used(rows: list[dict], ai_credited: set[str]) -> dict:
    used = sorted({c for r in rows for c in _cves(r)})
    both = [c for c in used if c in ai_credited]
    return {"cves_in_cases": len(used), "also_ai_credited": len(both), "cves": both}


def q4_autonomy(rows: list[dict]) -> dict:
    n = len(rows)
    count = lambda key, val: sum(str(r.get(key, "")).lower() == val for r in rows)
    agent = sum(str(r.get("ai_role", "")).startswith("agents_operated") for r in rows)
    return {"cases": n, "agent_run": agent, "agent_run_share": round(agent / n, 3) if n else None,
            "human_approval": {v: count("human_approval_step", v) for v in ("yes", "no", "not stated")},
            "models": {v: count("model_weights", v) for v in ("closed", "open-weight", "both", "not named")}}


def q5_unreported(rows: list[dict], route_a: str = "trackers") -> dict:
    """Chapman estimate of all cases from two routes: `route_a` and every other route together."""
    # Each outside tracker added later is its own route named trackers_<name> (dated in route_starts,
    # so the R7 counts see it as new) and still sits on the trackers side here (23 Dec 2026).
    routes = [{route_a if x.startswith(route_a + "_") else x for x in filter(None, str(r.get("found_routes", "")).split(";"))}
              for r in rows]
    a = sum(route_a in s for s in routes)
    b = sum(bool(s - {route_a}) for s in routes)
    m = sum(route_a in s and bool(s - {route_a}) for s in routes)
    est = (a + 1) * (b + 1) / (m + 1) - 1 if (a or b) else None
    return {"route_a": route_a, "route_b": "all other routes", "found_by_a": a, "found_by_b": b, "found_by_both": m,
            "cases_seen": len(rows), "estimated_total": round(est) if est is not None else None,
            "note": "rough: the routes are not independent (outside trackers and news feeds read many of the same reports)"}


def q6_lag(rows: list[dict]) -> dict:
    lags, month_only = [], 0
    for r in rows:
        a, rep = _attack_d(r.get("attack_date")), _d(r.get("date_reported"))
        if a and rep and rep >= a:
            lags.append((rep - a).days)
            month_only += len(str(r.get("attack_date", "")).strip()) == 7
    return {"cases_with_attack_date": len(lags), "of_cases": len(rows),
            "month_only": month_only, "median_days": median(lags) if lags else None}


def _route_starts() -> dict[str, dt.date]:
    import yaml
    from pathlib import Path
    cfg = yaml.safe_load((Path(__file__).resolve().parents[2] / "config" / "exploratory.yaml").read_text())
    found = {}
    def walk(o):
        if isinstance(o, dict):
            if "route_starts" in o and isinstance(o["route_starts"], dict):
                found.update(o["route_starts"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(cfg)
    return {k: _d(v) for k, v in found.items() if _d(v)}


def two_counts(rows: list[dict], quarter: str | None, starts: dict[str, dt.date] | None = None) -> dict | None:
    """R7 / W14: cases found by routes already in use before the quarter began, and by all routes.

    The flag is raised when fewer than half the quarter's cases come from the older routes."""
    if not quarter:
        return None
    starts = _route_starts() if starts is None else starts
    y, q = int(quarter[:4]), int(quarter[5])
    begin = dt.date(y, 3 * q - 2, 1)
    same, unknown = 0, set()
    for r in rows:
        routes = [x for x in str(r.get("found_routes", "")).split(";") if x]
        unknown |= {x for x in routes if x not in starts}
        same += any(x in starts and starts[x] < begin for x in routes)
    n = len(rows)
    return {"all_sources": n, "same_sources": same, "routes_in_use_before": sorted(k for k, v in starts.items() if v < begin),
            "unknown_routes": sorted(unknown), "w14_flag": bool(n) and same * 2 < n}


def answer(rows: list[dict], quarter: str | None = None, published: dict | None = None,
           fixed: dict | None = None, ai_credited: set[str] | None = None) -> dict:
    cs = cases(rows, quarter)
    out = {"quarter": quarter or "all", "cases": len(cs),
           "q2_known_flaw": q2_known_flaw(cs), "q4_autonomy": q4_autonomy(cs),
           "q5_unreported": q5_unreported(cs), "q6_lag": q6_lag(cs)}
    out["counts"] = two_counts(cs, quarter)
    out["q1_race"] = q1_race(cs, published, fixed or {}) if published else None
    out["q3_found_and_used"] = q3_found_and_used(cs, ai_credited) if ai_credited is not None else None
    return out


def _pct(x) -> str:
    return "-" if x is None else f"{100 * x:.0f}%"


def answer_md(A: dict) -> list[str]:
    q2, q4, q5, q6 = A["q2_known_flaw"], A["q4_autonomy"], A["q5_unreported"], A["q6_lag"]
    L = [f"### The attack log's six questions ({A['quarter']}; exploratory, never labelled)", "",
         f"Cases counted: {A['cases']}."]
    q1 = A.get("q1_race")
    if not q1:
        L.append("1. **The race, case by case:** needs the quarter's CVE and fix dates (computed with the quarterly run).")
    elif q1["median_days_from_publication"] is None:
        L.append(f"1. **The race, case by case:** {q1['cves']} CVEs named; publication dates found for "
                 f"{q1['dated_publication']} and fix dates for {q1['dated_fix']}, under the {MIN_DATED} needed for a median.")
    else:
        fx = (f"{q1['median_days_from_fix']} days from the fix" if q1["median_days_from_fix"] is not None
              else f"too few fix dates ({q1['dated_fix']})")
        L.append(f"1. **The race, case by case:** {q1['cves']} CVEs named ({q1['dated_publication']} with a publication "
                 f"date); median {q1['median_days_from_publication']} days from publication to the first reported AI use, "
                 f"{fx}; {_pct(q1['share_over_a_year_old'])} of the dated flaws were over a year old.")
    L.append(f"2. **Known flaws:** {q2['known_flaw']} of {q2['cases']} cases got in through a known flaw ({_pct(q2['share'])}).")
    q3 = A.get("q3_found_and_used")
    L.append("3. **AI-found versus AI-used:** " + (
        f"{q3['also_ai_credited']} of the {q3['cves_in_cases']} CVEs used were earlier counted as AI-credited (T7)."
        if q3 else "needs the AI-credited CVE list (computed with the quarterly run)."))
    hm, mo = q4["human_approval"], q4["models"]
    L.append(f"4. **Autonomy and models:** AI agents ran the intrusion in {q4['agent_run']} cases ({_pct(q4['agent_run_share'])}); "
             f"a human approval step: yes {hm['yes']}, no {hm['no']}, not stated {hm['not stated']}; models: closed "
             f"{mo['closed']}, open-weight {mo['open-weight']}, both {mo['both']}, not named {mo['not named']}.")
    L.append(f"5. **Unreported cases (rough):** outside trackers found {q5['found_by_a']}, the other routes {q5['found_by_b']}, "
             f"both {q5['found_by_both']}; estimated total about {q5['estimated_total']} against {q5['cases_seen']} seen. "
             f"Rough, because the routes read many of the same reports.")
    L.append(f"6. **Reporting lag:** " + (f"median {q6['median_days']} days from attack to report, over "
             f"{q6['cases_with_attack_date']} of {q6['of_cases']} cases with a known attack date "
             f"({q6.get('month_only', 0)} known only to the month, counted as the 15th)."
             if q6["median_days"] is not None else "no attack dates recorded yet (back-fill in progress)."))
    c = A.get("counts")
    if c and not c["routes_in_use_before"]:
        L.append(f"Two counts (risk R7): {c['all_sources']} cases from all routes; the log began this quarter, "
                 "so there is no earlier set of routes to compare with yet.")
    elif c:
        L.append(f"Two counts (risk R7): {c['same_sources']} cases found by routes already in use before the quarter "
                 f"({', '.join(c['routes_in_use_before']) or 'none'}), {c['all_sources']} from all routes."
                 + (" More than half come from routes added this quarter, so growth here is partly wider looking, not more attacks."
                    if c["w14_flag"] else ""))
    return L + [""]
