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


def test_refuses_practice_run_and_uncleared_sections(tmp_path):
    root = _root(tmp_path, "approvals:\n  - {report: switch, approved: 2027-01-02, by: author}\n")
    why = publish.reasons(root, "switch", {"results.md": "> **PRACTICE RUN, not a result.**"},
                          ["draft section not cleared by the author: x25"], 0, False)
    assert any("PRACTICE RUN" in w for w in why) and any("not cleared" in w for w in why)


def test_passes_when_every_guard_holds(tmp_path):
    golive.REPORTS.clear(); golive.REPORTS["latest"] = "2027Q1-provisional"
    root = _root(tmp_path, "approvals:\n  - {report: 2027Q1-provisional, approved: 2027-04-03, by: author}\n")
    assert publish.reasons(root, "2027Q1-provisional", {"README.md": "Results."}, [], 0, False) == []


def test_only_the_author_approves(tmp_path):
    root = _root(tmp_path, "approvals:\n  - {report: switch, approved: 2027-01-02, by: claude}\n")
    assert publish.approval(root, "switch") is None


def test_rehearsal_marks_reasons(tmp_path):
    why = publish.reasons(_root(tmp_path), "switch", {"r.md": "PRACTICE RUN"}, [], 0, True)
    assert why and all(w.startswith("(rehearsal)") for w in why)


def test_private_pictures_are_copied_and_relinked(tmp_path):
    root = tmp_path / "root"; (root / "exploratory/feed_charts").mkdir(parents=True)
    (root / "exploratory/feed_charts/attack-log.png").write_bytes(b"png")
    out = publish._bring_figures(root, "![a](../exploratory/feed_charts/attack-log.png)", tmp_path / "stage")
    assert out == "![a](figures/feed_charts-attack-log.png)"
    assert (tmp_path / "stage/figures/feed_charts-attack-log.png").exists()


def test_switch_may_show_the_labelled_practice_run(tmp_path):
    """Author, 23 Dec 2026: the flip moves before the pilot and shows the labelled practice run."""
    root = _root(tmp_path, "approvals:\n  - {report: switch, approved: 2026-12-30, by: author}\n")
    (root / "config").mkdir()
    (root / "config/landing_layout.yaml").write_text("practice_results_at_switch: 2026-12-23\nsections: []\n")
    assert publish.reasons(root, "switch", {"results.md": "> **PRACTICE RUN, not a result.**"}, [], 0, False) == []
    golive.REPORTS.clear(); golive.REPORTS["latest"] = "2026Q4-provisional"
    why = publish.reasons(root, "2026Q4-provisional", {"results.md": "PRACTICE RUN"}, [], 0, False)
    assert any("PRACTICE RUN" in w for w in why)          # only the switch may carry it
    golive.REPORTS.clear()


def test_guard_flags_exploratory_figures_like_the_full_scan(tmp_path):
    """24 Dec 2026: the build-time guard checks exploratory figures too, as the Publish step does."""
    from snapshot import publish
    page = "## Monthly news feed screen (X3)\n\nThe feed screen found 12 new cases this month.\n"
    r = publish.reasons(tmp_path, "switch", {"results.md": page}, [], 0, True)
    assert any("exploratory figure" in x for x in r)
    ok = page.replace("this month.", "this month. <!-- public-figure -->")
    r2 = publish.reasons(tmp_path, "switch", {"results.md": ok}, [], 0, True)
    assert not any("exploratory figure" in x for x in r2)


def test_publish_step_adds_each_existing_page_separately():
    """24 Dec 2026: one 'git add' with a missing path staged nothing, so the switch published nothing."""
    from pathlib import Path
    wf = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "publish-results.yml").read_text()
    assert "git add README.md results.md appendix.md reports figures" not in wf
    assert 'do [ -e "$p" ] && git add -- "$p"; done' in wf and "LANDING_SOURCE.md" in wf


def test_publish_step_waits_for_the_required_checks_before_main():
    """24 Dec 2026: main needs the checks test and container (ruleset); the robot pushes a branch,
    starts Checks there, waits for both, then moves main to that commit."""
    from pathlib import Path
    wf = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "publish-results.yml").read_text()
    assert "secrets.PUBLISH_TOKEN" in wf and "PUBLISH_TOKEN secret missing" in wf
    assert 'test=completed/success' in wf and 'container=completed/success' in wf
    assert 'git push origin "${sha}:refs/heads/main"' in wf
    assert "\n          git push\n" not in wf


def test_report_index_keeps_every_report(tmp_path):
    """The report index lists old and new pages, grouped (author, 26 Dec 2026)."""
    from snapshot import publish
    r = tmp_path / "reports"
    r.mkdir()
    (r / "2026Q4-dry-run.md").write_text("# x — PRACTICE RUN\n")
    (r / "2026Q4-dry-run-news-2026-12.md").write_text("# n\n")
    (r / "2026Q4-provisional.md").write_text("# Internet Security Snapshot: 2026Q4 report (provisional)\n")
    (r / "2027Q1-final.md").write_text("# Internet Security Snapshot: 2027Q1 report (final)\n")
    publish.write_index(tmp_path)
    t = (r / "README.md").read_text()
    q, p, pr = t.index("## Quarterly reports"), t.index("## Pilot run"), t.index("## Practice runs")
    assert q < t.index("2027Q1-final.md") < p < t.index("2026Q4-provisional.md") < pr < t.index("2026Q4-dry-run.md")
    assert "2026Q4-dry-run-news-2026-12.md" in t


def test_report_index_current():
    from pathlib import Path
    from snapshot import publish
    root = Path(__file__).resolve().parents[1]
    assert (root / "reports" / "README.md").read_text() == publish.reports_index(root / "reports")
