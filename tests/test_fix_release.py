"""Freeze item N4 (22 Dec 2026): fix dates from the first release containing the fix."""
from snapshot import fixdates


def _fake(responses):
    def get(path):
        return responses.get(path)
    return get


def test_commit_uses_first_release(monkeypatch):
    r = {"/repos/o/p/commits/abc1234": {"commit": {"committer": {"date": "2026-05-01T10:00:00Z"}}},
         "/repos/o/p/releases?per_page=100": [
             {"tag_name": "v1.0", "published_at": "2026-04-01T00:00:00Z"},
             {"tag_name": "v1.1", "published_at": "2026-05-10T00:00:00Z"},
             {"tag_name": "v1.2", "published_at": "2026-05-29T00:00:00Z"}],
         "/repos/o/p/compare/abc1234...v1.1": {"status": "behind"},
         "/repos/o/p/compare/abc1234...v1.2": {"status": "ahead"}}
    monkeypatch.setattr(fixdates, "_get", _fake(r))
    d, note = fixdates.prefill(["https://github.com/o/p/commit/abc1234"], "2026-05-02")
    assert d == "2026-05-29" and "v1.2" in note and "2026-05-01" in note


def test_commit_without_release_keeps_commit(monkeypatch):
    r = {"/repos/o/p/commits/abc1234": {"commit": {"committer": {"date": "2026-05-01T10:00:00Z"}}},
         "/repos/o/p/releases?per_page=100": []}
    monkeypatch.setattr(fixdates, "_get", _fake(r))
    d, note = fixdates.prefill(["https://github.com/o/p/commit/abc1234"], "2026-05-02")
    assert d == "2026-05-01" and note.startswith("fix commit")


def test_advisory_uses_patched_release(monkeypatch):
    r = {"/repos/o/p/security-advisories/GHSA-aaaa-bbbb-cccc": {"published_at": "2026-03-01T00:00:00Z",
             "vulnerabilities": [{"patched_versions": "1.9.3"}]},
         "/repos/o/p/releases?per_page=100": [{"tag_name": "1.9.3", "published_at": "2026-03-22T00:00:00Z"}]}
    monkeypatch.setattr(fixdates, "_get", _fake(r))
    d, note = fixdates.prefill(["https://github.com/o/p/security/advisories/GHSA-aaaa-bbbb-cccc"], "2026-03-01")
    assert d == "2026-03-22" and "1.9.3" in note


def test_release_list_must_reach_back(monkeypatch):
    """The newest-100 list starting after the commit proves nothing: keep the commit date."""
    r = {"/repos/o/p/commits/abc1234": {"commit": {"committer": {"date": "2023-03-15T10:00:00Z"}}},
         "/repos/o/p/releases?per_page=100": [{"tag_name": "v5.12.7", "published_at": "2025-04-30T00:00:00Z"}],
         "/repos/o/p/compare/abc1234...v5.12.7": {"status": "ahead"}}
    monkeypatch.setattr(fixdates, "_get", _fake(r))
    d, note = fixdates.prefill(["https://github.com/o/p/commit/abc1234"], "2023-03-20")
    assert d == "2023-03-15" and note.startswith("fix commit")
