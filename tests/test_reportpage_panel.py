"""Freeze item 24 (22 Dec 2026): the 'AI in attacks' panel beside T7, never labelled."""
from pathlib import Path

from snapshot.reportpage import ai_attacks_panel


def test_panel_counts(tmp_path: Path):
    (tmp_path / "ai_attack_campaigns.csv").write_text(
        "date_reported,source_grade,ai_evidence,way_in,ai_victim\n"
        "2026-10-02,primary,confirmed,known_flaw,\n"
        "2026-11-03,primary,assessed,credentials,\n"
        "2026-11-04,corroborated,assessed,other,\n"
        "2026-12-05,primary,assessed,prompt_injection,yes\n"
        "2026-07-01,primary,confirmed,known_flaw,\n")
    text = "\n".join(ai_attacks_panel({"quarter": "2026Q4"}, tmp_path))
    assert "(X3): 2; confirmed by technical evidence: 1; got in through a known flaw: 1" in text
    assert "not counted (no primary report, confirmed by two independent outlets): 1" in text
    assert "marked apart: 1" in text
    assert "never labelled" in text


def test_what_changed_rule():
    """Freeze item 26: big = label change, >20% or half the interval, or case count >20% / crossing 10."""
    from snapshot.reportpage import what_changed, what_changed_md
    prov = {"I3": {"median_days_fix_to_exploit": 10, "ci90": [4, 20], "n_measured": 40},
            "I2": {"median_days_t0_to_exploit": 5, "ci90": [2, 8], "n": 9}, "I8": {"hand_pct": 1.0, "floor_pct": 0.5, "hand": 100, "floor": 50}}
    final = {"I3": {"median_days_fix_to_exploit": 13, "ci90": [5, 22], "n_measured": 44},
             "I2": {"median_days_t0_to_exploit": 5, "ci90": [2, 8], "n": 12}, "I8": {"hand_pct": 1.0, "floor_pct": 0.5, "hand": 100, "floor": 50}}
    rows = {r["measure"]: r for r in what_changed(prov, final, {"T3 median days from publication to first attack": "late data"})}
    assert not rows["T1 median days from fix to first attack"]["big"]          # +3 < max(2, 8)
    t3 = rows["T3 median days from publication to first attack"]
    assert t3["big"] and "case count" in t3["why"] and t3["cause"] == "late data"   # 9 -> 12 crosses 10
    assert "What changed since the provisional report" in what_changed_md(list(rows.values()))[0]
