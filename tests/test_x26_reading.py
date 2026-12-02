from snapshot.research import x26_reading as X


def test_months_split_the_quarter():
    assert X.months("2027-01-01", "2027-03-31") == [("2027-01-01", "2027-01-31"), ("2027-02-01", "2027-02-28"),
                                                    ("2027-03-01", "2027-03-31")]


def test_github_counts_and_sample_keep_no_names():
    calls = []
    def get(url, h, params=None, pause=0):
        calls.append(url)
        if url.endswith("/commits"):
            return [{"author": {"login": "copilot-swe-agent"}, "committer": {"login": "web-flow"}}], "ok"
        if params.get("per_page") == X.SAMPLE:
            return {"items": [{"pull_request": {"url": "https://api.github.com/repos/o/r/pulls/1"}}]}, "ok"
        return {"total_count": 7}, "ok"
    R = X.github("2027-01-01", "2027-01-31", get=get, pause=0)
    assert R["months"]["2027-01"]["all_prs"] == 7
    s = R["sample"]["GitHub Copilot coding agent"]
    assert s["checked"] == 1 and s["with_human_commit"] == 0
    assert "o/r" not in str(R)


def test_patient_retries_after_a_403(monkeypatch):
    answers = iter([(None, 403), ({"total_count": 3}, "ok")])
    monkeypatch.setattr(X.P, "_get", lambda *a, **k: next(answers))
    monkeypatch.setattr("time.sleep", lambda s: None)
    assert X._patient("u", {}) == ({"total_count": 3}, "ok")
