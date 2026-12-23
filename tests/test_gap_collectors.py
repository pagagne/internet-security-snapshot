"""Gap collectors X7, X15, X19 (author, 23 Dec 2026): small offline checks."""
import json

import pandas as pd

from snapshot.research import kevlite, x7_exploit_code


def test_quarter():
    assert kevlite.quarter("2026-11-30") == "2026Q4"
    assert kevlite.quarter(pd.NaT) == ""


def test_first_poc_ignores_forks_and_takes_earliest(tmp_path):
    (tmp_path / "2026").mkdir()
    (tmp_path / "2026" / "CVE-2026-0001.json").write_text(json.dumps([
        {"full_name": "a/b", "created_at": "2026-03-01T00:00:00Z", "fork": False},
        {"full_name": "c/d", "created_at": "2026-01-01T00:00:00Z", "fork": True},
        {"full_name": "e/f", "created_at": "2026-02-01T00:00:00Z", "fork": False}]))
    t = x7_exploit_code.first_poc(tmp_path, ["CVE-2026-0001", "CVE-2026-0002"])
    assert len(t) == 1 and t.iloc[0]["first_poc"] == "2026-02-01T00:00:00Z" and t.iloc[0]["poc_repos"] == 3
