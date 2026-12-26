"""Landing-page pictures (author's decisions, 31 Oct 2026)."""
from snapshot import landing as L


def test_ring_is_current():
    assert L.main(["check"]) == 0, "run: python -m snapshot.landing build"


def test_two_rings_kept_apart():
    p = {"measures": ["I2", "I3", "X1"]}
    assert L.weight(p, "core") == 2 and L.weight(p, "exploratory") == 1 and L.weight(p) == 7
    pieces = L.load()["pieces"]
    assert all(p["tier"] in {"core", "companion"} and (isinstance(p["collected"], bool) or p["collected"] == "partial") for p in pieces)
    assert all(0 < L.collected_share(pieces, r) < 100 for r in L.RINGS)
    assert not any(L.weight(p, "core") == 0 for p in L.ring_pieces(pieces, "core"))   # rings kept apart


def test_pending_sources_are_never_contacted(tmp_path, monkeypatch):
    called = []
    monkeypatch.setattr(L, "ping", lambda s: called.append(s["name"]) or {"state": "error" if s["name"] == "NVD" else "ok"})
    res = L.status(tmp_path, pause=0)
    pending = {s["name"] for s in L.load()["sources"] if s.get("pending")}
    assert pending and not pending & set(called)
    assert "ransomware.live" not in called                      # never contacted daily
    assert res["ransomware.live"]["state"] in {"ok", "error", "unchecked"}   # its last-pull result, if readable
    svg = (tmp_path / "banner-light.svg").read_text()
    assert 'fill="none"' in svg and L.THEMES["light"]["error"] in svg and "checked " in svg
    assert res["NVD"]["state"] == "error" and (tmp_path / "status.json").exists()


def test_snapshots_roll_up_changes(tmp_path):
    import json
    store = tmp_path / "landing"
    banner = tmp_path / "b"; banner.mkdir()
    for f in ("banner-light.svg", "banner-dark.svg"):
        (banner / f).write_text("<svg/>")
    (banner / "status.json").write_text(json.dumps({"checked": "x", "results": {"NVD": {"state": "ok"}}}))
    d0 = L.capture("baseline", banner, "2026-10-31", store)
    L.capture("pilot", None, "2027-01-01", store)
    # deps.dev is collected now (26 Dec 2026), so the baseline copy is set back to "not collected"
    cfg = (d0 / "coverage.yaml").read_text().replace(
        '"Patch adoption (deps.dev)",        tier: companion, collected: true', '"Patch adoption (deps.dev)",        tier: companion, collected: false')
    (d0 / "coverage.yaml").write_text(cfg)
    text = L.rollup_text(store)
    assert "Now collected: Patch adoption (deps.dev)" in text and "## Whole study so far" in text
    assert (store / "snapshots" / "2026-10-31-baseline" / "summary.md").exists()


def test_go_live_copy_points_at_the_public_repository():
    from snapshot import golive
    t = golive.public_readme('<img src="docs/landing/coverage-light.svg"> [SOP](docs/SOP_MANUAL_RUNS.md) [x](https://a.org)')
    assert 'src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/docs/landing/coverage-light.svg"' in t
    assert "(https://github.com/pagagne/internet-security-snapshot/blob/main/docs/SOP_MANUAL_RUNS.md)" in t
    assert "(https://a.org)" in t


def test_rollup_shows_when_each_snapshot_was_taken(tmp_path):
    """Author, 19 Nov 2026: CHANGES.md shows each snapshot's timestamp."""
    import json
    from snapshot import landing
    s = tmp_path / "snapshots" / "2026-11-23-cutover"
    s.mkdir(parents=True)
    (s / "captured.txt").write_text("2026-11-23 12:41 UTC\n")
    assert landing.captured_at(s) == "2026-11-23 12:41 UTC"
    old = tmp_path / "snapshots" / "2026-10-31-baseline"
    old.mkdir()
    (old / "status.json").write_text(json.dumps({"checked": "2026-10-31 19:35 UTC", "results": {}}))
    assert landing.captured_at(old) == "2026-10-31 19:35 UTC (banner check)"


def test_datasets_list_follows_coverage():
    """Author, 24 Dec 2026: the Mission's dataset list "must be dynamic if the study changes"."""
    pieces = [{"name": "A", "tier": "core", "collected": True, "blurb": "Alpha: first."},
              {"name": "B", "tier": "core", "collected": False, "blurb": "Beta: second."},
              {"name": "C", "tier": "companion", "collected": True}]
    t = L.datasets_text(pieces)
    assert t.startswith("The study tracks two core datasets. One is collected now:")
    assert "1. **Alpha:** first." in t and "2. **Beta:** second." in t and "not collected automatically" in t
    pieces[1]["collected"] = True
    assert "All two are collected now" in L.datasets_text(pieces)


def test_changes_has_a_daily_today_section(tmp_path):
    """Author, 24 Dec 2026: CHANGES.md must not go stale between snapshots."""
    import datetime as dt, json
    store = tmp_path / "landing"
    banner = tmp_path / "b"; banner.mkdir()
    for f in ("banner-light.svg", "banner-dark.svg"):
        (banner / f).write_text("<svg/>")
    (banner / "status.json").write_text(json.dumps({"checked": "x", "results": {"NVD": {"state": "ok"}}}))
    L.capture("cutover", banner, "2026-11-23", store)
    cfg = L.load()
    text = L.rollup_text(store, (cfg, {"results": {}}, dt.date(2026, 12, 24)))
    assert "## Today (24 Dec 2026) compared with the last snapshot" in text and "Next scheduled snapshot" in text
    late = L.rollup_text(store, (cfg, {"results": {}}, dt.date(2027, 1, 3)))
    assert "**Overdue snapshot:** pilot" in late


def test_banner_marks_last_pull_results():
    """Sources not contacted daily show their result at the last pull, marked with a dot (author, 26 Dec 2026)."""
    from snapshot import landing
    srcs = [{"name": "NVD", "url": "x"}, {"name": "VulnCheck", "url": "x", "ping": False, "pull_key": "vulncheck_kev"},
            {"name": "Shadowserver", "pending": True}]
    res = {"NVD": {"state": "ok"}, "VulnCheck": {"state": "ok", "at_pull": "2026-12-15"}}
    s = landing.banner_svg(srcs, res, "now", "light")
    assert "result at the last pull, 15 Dec" in s and "<circle" in s and "awaiting access" in s
    assert "checked at each pull" not in s


def test_outside_link_check_flags_only_gone_pages(tmp_path):
    """Monthly check of the landing page's outside links (author, 26 Dec 2026)."""
    from snapshot import links
    (tmp_path / "README.md").write_text("[a](https://gone.example/x) [b](https://shy.example/y) [c](https://ok.example/z) "
                                        "[d](https://github.com/pagagne/x)")
    class R:
        def __init__(self, c): self.status_code = c
        def __enter__(self): return self
        def __exit__(self, *a): return False
    codes = {"https://gone.example/x": 404, "https://shy.example/y": 403, "https://ok.example/z": 200}
    broken, refused = links.external(tmp_path, get=lambda u: R(codes[u]))
    assert len(broken) == 1 and "gone.example" in broken[0] and len(refused) == 1
    assert len(links.outside_links(tmp_path)) == 3          # GitHub's own links are not outside links


def test_partly_collected_slice_counts_half():
    """A slice with one of its two halves collected counts half and is drawn half-strength (26 Dec 2026)."""
    pieces = [{"name": "a", "tier": "companion", "collected": True, "measures": ["X1"]},
              {"name": "b", "tier": "companion", "collected": "partial", "measures": ["X2"], "why": "half"},
              {"name": "c", "tier": "companion", "collected": False, "measures": ["X3"], "why": "none"}]
    assert L.collected_share(pieces, "exploratory") == 50
    svg = L.ring_svg(pieces, "light", "exploratory")
    assert "partly collected" in svg and 'fill-opacity="0.45"' in svg
    assert "**b**" in L.gaps_text(pieces, "exploratory")
