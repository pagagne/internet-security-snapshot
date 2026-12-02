from snapshot.research import mcp_registry as M


def _e(name, published, status="active", latest=True):
    return {"server": {"name": name, "version": "1"},
            "_meta": {M.OFFICIAL: {"publishedAt": published, "status": status, "isLatest": latest}}}


def test_listing_month_is_the_earliest_version_and_names_are_never_kept():
    S = M.summarise([_e("io.github.alice/a", "2026-10-03T10:00:00Z", latest=False),
                     _e("io.github.alice/a", "2026-11-20T10:00:00Z", "deprecated"),
                     _e("com.example/b", "2026-11-02T00:00:00Z")])
    assert S["servers"] == 2 and S["by_month"] == {"2026-10": 1, "2026-11": 1}
    assert S["deprecated_by_month"] == {"2026-10": 1} and S["deprecated_share"] == 0.5
    assert S["namespace_kinds"] == {"github_account": 1, "own_domain": 1}
    assert "alice" not in str(S)


def test_paging_follows_the_cursor():
    class R:
        def __init__(self, body): self.body, self.status_code, self.headers = body, 200, {}
        def json(self): return self.body
        def raise_for_status(self): pass
    pages = iter([R({"servers": [_e("x/a", "2026-01-01T00:00:00Z")], "metadata": {"nextCursor": "c1"}}),
                  R({"servers": [_e("x/b", "2026-02-01T00:00:00Z")], "metadata": {}})])
    class S:
        headers = {}
        def get(self, *a, **k): return next(pages)
    M.PAUSE = 0
    entries, complete = M.fetch(5, S())
    assert len(entries) == 2 and complete


def test_previous_names_file_is_the_newest(tmp_path):
    (tmp_path / "2026-12-02-names.sha256.txt").write_text("a\n")
    (tmp_path / "2027-01-06-names.sha256.txt").write_text("a\nb\n")
    assert M._latest_previous(tmp_path).name == "2027-01-06-names.sha256.txt"
