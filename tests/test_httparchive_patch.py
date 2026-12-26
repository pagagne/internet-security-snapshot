from snapshot.research.httparchive_patch import classify, summarise

R = {"8.5": 12, "8.4": 27, "8.3": 36, "8.2": 35}


def test_classify():
    assert classify("8.3.36", R) == "fixed"
    assert classify("8.3.35", R) == "not fixed"
    assert classify("8.4.30", R) == "fixed"
    assert classify("7.4.33", R) == "other branch"
    assert classify("", R) == "no version"


def test_summarise_share_and_days():
    rows = [{"crawl": "2026-11-01", "version": "8.3.36", "pages": "30"},
            {"crawl": "2026-11-01", "version": "8.3.35", "pages": "70"},
            {"crawl": "2026-11-01", "version": "7.4.33", "pages": "5"},
            {"crawl": "2026-10-01", "version": "8.2.34", "pages": "10"}]
    res = summarise(rows)
    assert [r["crawl"] for r in res] == ["2026-10-01", "2026-11-01"]
    assert res[0]["share_fixed"] == 0.0 and res[0]["days_after_fix"] == -20
    assert res[1]["share_fixed"] == 0.3 and res[1]["other_branch"] == 5
