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
