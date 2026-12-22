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
    assert A["q6_lag"] == {"cases_with_attack_date": 1, "of_cases": 2, "median_days": 9}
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
