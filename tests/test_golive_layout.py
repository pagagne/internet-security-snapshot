import json
from pathlib import Path
from snapshot import golive as G

README = "# T\n\nbanner\n\n## Mission\n\nm\n\n## Licence\n\nl\n"


def test_compose_mirror_and_flip(tmp_path, monkeypatch):
    run = tmp_path / "2026-11-01T0000Z-practice_eval"; run.mkdir()
    R = {"quarter": "2026Q3", "I3": {"median_days_fix_to_exploit": 15.0, "ci90": [7.0, 25.6]},
         "I2": {"median_days_t0_to_exploit": 8.0, "ci90": [3.5, 17.5], "share_exploited_on_or_before_t0": 0.23,
                "share_ci90": [0.16, 0.31]}, "I5": {"yoy_growth_pct": 10.0},
         "I8": {"hand_pct": 0.8, "floor_pct": 0.4, "ceiling_pct": 0.8}, "not_computable": {"I1": "", "I4": ""},
         "prefill_assumed": 3, "kev_added_in_quarter": 10}
    (run / "practice_eval.json").write_text(json.dumps(R))
    monkeypatch.setattr(G, "PRACTICE", str(tmp_path))
    layout = {"sections": [{"readme": "top", "status": "live"}, {"draft": "results", "status": "draft", "cleared": False},
                           {"readme": "Mission", "status": "live"}, {"readme": "Licence", "status": "live"}]}
    page, probs = G.compose(tmp_path, README, layout)
    assert not probs and page.index("banner") < page.index("Latest results") < page.index("## Mission")
    assert "DRAFT section" in page and "PRACTICE RUN" in page and "results.md" in page and "results.md" in page
    results = G.results_page(tmp_path)                                     # the results page (author, 5 Nov 2026)
    assert "| 15 |" in results and "How to read this page" in results and "T7 AI's share" in results
    text, flip = G.flip_check(tmp_path, README, layout)
    assert "DRAFT section" not in text
    assert any("not cleared" in p for p in flip) and any("practice run" in p for p in flip)
    layout["sections"].append({"readme": "Gone", "status": "live"})
    assert G.compose(tmp_path, README, layout)[1] == ["README section missing: Gone"]
    layout["sections"] = [x for x in layout["sections"] if x.get("readme") != "Licence"]   # a public section left out
    assert any("not in the layout" in p and "Licence" in p for p in G.compose(tmp_path, README, layout)[1])


def test_real_readme_and_layout_match(tmp_path, monkeypatch):
    """Every public README section is in the landing layout and every layout section exists (5 Nov 2026)."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    monkeypatch.setattr(G, "PRACTICE", str(tmp_path))
    from snapshot.pages import source_path
    _, probs = G.compose(tmp_path, source_path(root).read_text(), G.load_layout(root))
    assert not [p for p in probs if "README section" in p], probs


def test_three_pages_real_layout():
    """Landing, results and appendix pages (author, 6 Nov 2026): each README section on one page."""
    root = Path(__file__).resolve().parents[1]
    from snapshot.pages import source_path
    readme, layout = source_path(root).read_text(), G.load_layout(root)
    pages = {s.get("page", "landing") for s in layout["sections"]}
    assert pages <= {"landing", "results", "appendix", "none"}
    sched = [s for s in layout["sections"] if s.get("readme") == "Schedule"]
    assert sched and sched[0].get("page") == "none"   # off the results page (author, 24 Dec 2026); the timeline shows the dates
    assert {s["readme"] for s in layout["sections"] if s.get("page") == "appendix"} == {
        "Key documents", "Data sources", "Workflow schedule"}


def test_handcheck_progress_line(tmp_path):
    """Author, 23 Dec 2026: the landing page shows hand-check progress (counts only) under a provisional report."""
    from snapshot import golive as G
    (tmp_path / "exploratory/handcheck").mkdir(parents=True)
    (tmp_path / "exploratory/handcheck/progress.yaml").write_text(
        "report: 2026Q4-provisional\ndone: 12\ntotal: 40\nupdated: 2027-01-06\nfinal_due: the final report on 1 Feb 2027\n")
    line = "\n".join(G.handcheck_progress(tmp_path, "2026Q4-provisional"))
    assert "12 of 40 items done" in line and "1 Feb 2027" in line
    assert G.handcheck_progress(tmp_path, "2026Q4-final") == []


def test_results_page_has_date_under_title():
    """results.md carries "*Updated <date>*" under its title (author, 24 Dec 2026)."""
    import re
    from pathlib import Path
    from snapshot import golive
    root = Path(__file__).resolve().parents[1]
    from snapshot.pages import source_path
    text, _ = golive.compose(root, source_path(root).read_text(), golive.load_layout(root), mirror=False, page="results")
    assert re.match(r"# Latest results\n\n\*Updated \d{1,2} [A-Z][a-z]{2} \d{4}\*\n\n\[Back", text)
    assert re.search(r"^\*Updated \d{1,2} [A-Z][a-z]{2} \d{4}\*$", (root / "results.md").read_text(), re.M)
