"""Every document in the manual carries a last-changed stamp (author, 29 Nov 2026)."""
from pathlib import Path

from snapshot import manual


def test_no_git_means_no_stamp(tmp_path: Path):
    (tmp_path / "a.md").write_text("# A\n")
    assert manual._doc_changed(str(tmp_path), "a.md") is None
    assert manual._stamp(tmp_path, "a.md") == ""
    assert manual._last_changed(tmp_path, ["a.md"]) == ""


def test_stamp_format(monkeypatch):
    import datetime as dt
    when = dt.datetime(2026, 11, 29, 17, 22, tzinfo=dt.timezone.utc)
    monkeypatch.setattr(manual, "_doc_changed", lambda root, d: when)
    assert manual._stamp(Path("."), "README.md") == " Last changed: 29 Nov 2026, 17:22 UTC."
    assert manual._last_changed(Path("."), ["README.md"]) == "29 Nov 2026, 17:22 UTC (`README.md`)"
