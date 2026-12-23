"""The AI-attack log's six quarterly questions (author, 20 Dec 2026; exploratory)."""
from snapshot import x3questions as x

ROWS = [
    {"date_reported": "2026-10-10", "attack_date": "2026-10-01", "source_grade": "primary", "way_in": "known_flaw",
     "cve_ids": "CVE-2026-1111", "ai_role": "agents_operated_intrusion", "human_approval_step": "no",
     "model_weights": "open-weight", "found_routes": "trackers;feed_screen"},
    {"date_reported": "2026-11-02", "attack_date": "to check", "source_grade": "primary", "way_in": "credentials",
     "cve_ids": "", "ai_role": "ai_assisted_operator", "human_approval_step": "not stated",
     "model_weights": "closed", "found_routes": "trackers"},
    {"date_reported": "2026-11-05", "source_grade": "corroborated", "way_in": "known_flaw", "found_routes": "sweep"},
    {"date_reported": "2026-12-01", "source_grade": "primary", "ai_victim": "yes", "way_in": "prompt_injection", "found_routes": "sweep"},
    {"date_reported": "2026-07-01", "source_grade": "primary", "way_in": "known_flaw", "found_routes": "sweep"},
]


def test_answers(monkeypatch):
    monkeypatch.setattr(x, "MIN_DATED", 1)
    A = x.answer(ROWS, "2026Q4", published={"CVE-2026-1111": "2025-06-01"}, fixed={"CVE-2026-1111": "2025-06-20"},
                 ai_credited={"CVE-2026-1111"})
    assert A["cases"] == 2                                          # corroborated, victim, other quarter left out
    assert A["q2_known_flaw"] == {"cases": 2, "known_flaw": 1, "share": 0.5}
    assert A["q1_race"]["median_days_from_publication"] == 487 and A["q1_race"]["median_days_from_fix"] == 468
    assert A["q1_race"]["share_over_a_year_old"] == 1.0
    assert A["q3_found_and_used"]["also_ai_credited"] == 1
    assert A["q4_autonomy"]["agent_run"] == 1 and A["q4_autonomy"]["models"]["open-weight"] == 1
    q5 = A["q5_unreported"]
    assert (q5["found_by_a"], q5["found_by_b"], q5["found_by_both"]) == (2, 1, 1)
    assert A["q6_lag"] == {"cases_with_attack_date": 1, "of_cases": 2, "month_only": 0, "median_days": 9}
    md = "\n".join(x.answer_md(A))
    assert "never labelled" in md and "Reporting lag" in md


def test_without_quarter_data():
    md = "\n".join(x.answer_md(x.answer(ROWS)))
    assert "computed with the quarterly run" in md


def test_too_few_dated_cves_give_no_median():
    """22 Dec 2026: the dry run had 1 of 9 CVEs dated; a median of one case said nothing."""
    A = x.answer(ROWS, "2026Q4", published={"CVE-2026-1111": "2025-06-01"}, fixed={})
    assert A["q1_race"]["median_days_from_publication"] is None
    assert "under the 5 needed for a median" in "\n".join(x.answer_md(A))


def test_month_only_attack_date_counts_as_15th():
    rows = [{"date_reported": "2026-08-14", "attack_date": "2026-07", "source_grade": "primary"}]
    assert x.q6_lag(rows) == {"cases_with_attack_date": 1, "of_cases": 1, "month_only": 1, "median_days": 30}


def test_attack_date_values_in_the_log_are_allowed():
    import csv, pathlib
    p = pathlib.Path(__file__).resolve().parents[2] / "snapshot-manual" / "exploratory" / "ai_attack_campaigns.csv"
    for v in ["2026-07", "2026-07-06", "not stated", "not read", "to check"]:
        assert x.attack_date_ok(v)
    for v in ["July 2026", "2026-13", "unknown", ""]:
        assert not x.attack_date_ok(v)
    if p.exists():   # the private clone sits beside this one only where it is checked out
        bad = [r["attack_date"] for r in csv.DictReader(p.open()) if not x.attack_date_ok(r["attack_date"])]
        assert bad == []


def test_two_counts_same_and_all_sources():
    import datetime as dt
    starts = {"sweep": dt.date(2026, 10, 26), "trackers": dt.date(2026, 11, 18)}
    rows = [{"found_routes": "sweep"}, {"found_routes": "trackers"}, {"found_routes": "sweep;trackers"}, {"found_routes": "new_route"}]
    c = x.two_counts(rows, "2027Q1", starts)
    assert (c["all_sources"], c["same_sources"], c["unknown_routes"], c["w14_flag"]) == (4, 3, ["new_route"], False)
    c = x.two_counts(rows, "2026Q4", starts)
    assert (c["same_sources"], c["w14_flag"]) == (0, True)


def test_route_starts_read_from_config():
    s = x._route_starts()
    assert {"author", "sweep", "feed_screen", "trackers", "newsletter", "claude_research"} <= set(s)


def test_later_tracker_counts_on_the_trackers_side():
    rows = [{"found_routes": "trackers_greynoise;sweep"}, {"found_routes": "trackers"}]
    q5 = x.q5_unreported(rows)
    assert (q5["found_by_a"], q5["found_by_b"], q5["found_by_both"]) == (2, 1, 1)
