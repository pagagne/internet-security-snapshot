from pathlib import Path

from snapshot import golive, publish


def _root(tmp_path: Path, approvals: str = "approvals: []\n") -> Path:
    (tmp_path / "review").mkdir()
    (tmp_path / "review/approvals.yaml").write_text(approvals)
    return tmp_path


def test_refuses_without_approval_and_with_holds(tmp_path):
    golive.REPORTS.clear(); golive.REPORTS["latest"] = "2027Q1-provisional"
    why = publish.reasons(_root(tmp_path), "2027Q1-provisional", {"README.md": "fine"}, [], 1, False)
    assert any("no approval" in w for w in why) and any("release-hold" in w for w in why)


def test_refuses_simulation_and_uncleared_sections(tmp_path):
    root = _root(tmp_path, "approvals:\n  - {report: switch, approved: 2027-01-02, by: author}\n")
    why = publish.reasons(root, "switch", {"results.md": "> **SIMULATION, not a result.**"},
                          ["draft section not cleared by the author: x25"], 0, False)
    assert any("SIMULATION" in w for w in why) and any("not cleared" in w for w in why)


def test_passes_when_every_guard_holds(tmp_path):
    golive.REPORTS.clear(); golive.REPORTS["latest"] = "2027Q1-provisional"
    root = _root(tmp_path, "approvals:\n  - {report: 2027Q1-provisional, approved: 2027-04-03, by: author}\n")
    assert publish.reasons(root, "2027Q1-provisional", {"README.md": "Results."}, [], 0, False) == []


def test_only_the_author_approves(tmp_path):
    root = _root(tmp_path, "approvals:\n  - {report: switch, approved: 2027-01-02, by: claude}\n")
    assert publish.approval(root, "switch") is None


def test_rehearsal_marks_reasons(tmp_path):
    why = publish.reasons(_root(tmp_path), "switch", {"r.md": "SIMULATION"}, [], 0, True)
    assert why and all(w.startswith("(rehearsal)") for w in why)


def test_private_pictures_are_copied_and_relinked(tmp_path):
    root = tmp_path / "root"; (root / "exploratory/feed_charts").mkdir(parents=True)
    (root / "exploratory/feed_charts/attack-log.png").write_bytes(b"png")
    out = publish._bring_figures(root, "![a](../exploratory/feed_charts/attack-log.png)", tmp_path / "stage")
    assert out == "![a](figures/feed_charts-attack-log.png)"
    assert (tmp_path / "stage/figures/feed_charts-attack-log.png").exists()
