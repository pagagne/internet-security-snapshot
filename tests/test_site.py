"""The project website (snapshot.site): home page current, run health is health only."""
import datetime as dt
import json
import re
import subprocess

from snapshot import site


def _has_full_history() -> bool:
    """True only in a full clone: the page's date comes from the README's git history, which a
    shallow checkout (the Quarterly pull and Rebuild check mount one into the container) or the
    analysis image (no .git at all) cannot give."""
    try:
        r = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=site.ROOT,
                           capture_output=True, text=True, timeout=30)
        return r.returncode == 0 and r.stdout.strip() == "false"
    except (OSError, subprocess.SubprocessError):
        return False


def test_home_page_current_and_carries_mission_and_credits():
    t = site.home_html()
    built = (site.SITE / "index.html").read_text()
    if not _has_full_history():
        # without full history the page's "Updated" date (the README's last change, from git)
        # cannot be worked out; compare everything else (27 Dec 2026: a shallow checkout would
        # have failed the Quarterly pull's unit tests on 1 Jan)
        date = re.compile(r"Updated \d{1,2} [A-Z][a-z]{2} \d{4}")
        built, t = date.sub("Updated DATE", built), date.sub("Updated DATE", t)
    assert built == t
    assert '<h2 id="mission">Mission</h2>' in t and "Data sources and credits" in t and "Ransomware.live" in t
    assert 'href="reviewer/"' in t and 'href="health/"' in t


def test_home_page_mirrors_every_landing_section():
    """The website and the landing page show the same sections, in the same order (author, 24 Dec 2026)."""
    import re
    readme = (site.ROOT / "README.md").read_text()
    want = [site._slug(h) for h in re.findall(r"^## (.+)$", readme, re.M)]
    got = re.findall(r'<h2 id="([^"]+)"', site.home_html())
    assert got[:len(want)] == want
    t = site.home_html()
    assert "**" not in re.sub(r"<[^>]+>", "", t)                     # no Markdown left over
    assert 'href="results.md"' not in t and f'href="{site.REPO}/blob/main/results.md"' in t   # links work off GitHub
    assert "**Website:**" not in t                                   # no link to itself


def test_health_page_from_run_reports(tmp_path):
    r = tmp_path / "reports" / "2026-12-01T1105Z-run123"
    r.mkdir(parents=True)
    (r / "manifest-2026Q4-dry-run.json").write_text(json.dumps({"quarter": "2026Q4", "run": "dry-run", "files": [
        {"source": "nvd", "status": "ok"}, {"source": "sec_edgar", "status": "gap", "note": "x"}],
        "server_pushback": {"nvd": {"api 429": 2}}}))
    (tmp_path / "landing").mkdir()
    (tmp_path / "landing" / "status.json").write_text(json.dumps({"checked": "2026-12-01", "results": {
        "NVD": {"state": "ok"}, "Shadowserver": {"state": "pending"}, "CrowdSec": {"state": "pending"}}}))
    h = site.health_html(tmp_path, dt.date(2026, 12, 2))
    assert "2026Q4 dry-run" in h and "gaps: sec_edgar" in h
    assert "awaiting access" in h        # Shadowserver: permission granted (config/sources.yaml), no route yet
    assert "awaiting permission" in h    # a source without permission
    assert "actions/runs/123" in h
    assert ">done<" in h                        # the 1 Dec practice run is recorded as run
    assert "Draft layout" not in h              # mock-up approved by the author, 30 Nov 2026
    assert "Public evidence" in h and "decision record" in h   # the 22 Dec session is done: a link, not "once held"


def test_pilot_step_states():
    assert site._state(None, "2027-01-01", dt.date(2026, 12, 31)) == "waiting"
    assert site._state(None, "2027-01-01", dt.date(2027, 1, 1)) == "running"
    assert site._state(None, "2027-01-01", dt.date(2027, 1, 2)) == "late"
    assert site._state({"done": "x"}, "2027-01-01", dt.date(2027, 1, 2)) == "done"


def test_witness_guide_shows_its_date():
    """The witness guide carries an Updated date under its heading, kept by docdates (author, 26 Dec 2026)."""
    from snapshot import docdates
    t = (site.SITE / "witness" / "index.html").read_text()
    assert docdates.HTML_DATE.search(t)
