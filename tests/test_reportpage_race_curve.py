"""The race-over-time chart is standard in every report (author, 15 Dec 2026)."""
import pandas as pd

from snapshot import reportpage as r


def _events():
    rows = []
    for i in range(10):
        rows.append({"cve_id": f"CVE-2026-{i}", "t0": "2026-11-01", "t_patch": "2026-11-01",
                     "t_exploit": f"2026-11-{1 + i:02d}", "t_patch_source": "prefill (not hand-checked)",
                     "prefill_source": "assumed" if i < 4 else "GitHub"})
    rows.append({"cve_id": "CVE-2015-1", "t0": "2015-01-01", "t_patch": "2015-01-01", "t_exploit": "2026-11-01",
                 "t_patch_source": "", "prefill_source": "GitHub"})          # old flaw: left out
    return pd.DataFrame(rows)


def test_race_curve_counts_recent_flaws_and_unverified_dates():
    D = r.race_curve_data(_events(), "2026-12-31")
    assert D["n"] == 10 and D["n_unverified"] == 4
    i0 = D["weeks"].index(0)
    assert D["published"][i0] == 100.0
    assert D["attacked"][i0] == 10.0                     # only the same-day attack
    assert D["attacked_if_10_days_earlier"][i0] <= D["attacked"][i0]
    assert D["attacked"][-1] == 100.0


def test_race_curve_hand_checked_dates_are_not_shifted():
    e = _events()
    e.loc[e["prefill_source"] == "assumed", "t_patch_source"] = "author:hand check"
    assert r.race_curve_data(e, "2026-12-31")["n_unverified"] == 0


def test_race_curve_text_marks_the_illustration():
    D = r.race_curve_data(_events(), "2026-12-31")
    md = "\n".join(r.race_curve_md("2026Q4-dry-run", D))
    assert "illustration, not a result" in md and "T1-race-over-time.png" in md


def test_race_curve_needs_five_flaws():
    assert r.race_curve_data(_events().head(3), "2026-12-31") is None


def test_warning_groups_split_before_same_after():
    e = _events()
    e.loc[0, "t_exploit"] = "2026-10-25"      # before publication
    W = r.warning_groups(e, "2026-12-31")
    assert W["n"] == 10 and W["before"] == 1 and W["same_day"] == 0 and W["after"] == 9


def test_ransomware_history_joins_runs():
    h = r.ransomware_history([("a", {"I7a_ransomware_postings": {"2026-07": 1, "2026-08": 2}}),
                              ("b", {"I7a_ransomware_postings": {"2026-08": 3, "2026-10": 4}})], history_csv=None)
    assert h == {"2026-07": 1, "2026-08": 3, "2026-10": 4}


def test_speed_curve_shares_by_day():
    D = r.speed_curve_data(_events(), "2026-12-31")
    i0 = D["days"].index(0)
    assert D["n"] == 10 and D["attacked"][i0] == 10.0 and D["attacked"][D["days"].index(7)] == 80.0


def test_backfill_months_span_years():
    import datetime as dt
    from snapshot.research.ransomware_backfill import months
    assert months(dt.date(2023, 11, 1), dt.date(2024, 2, 1)) == [(2023, 11), (2023, 12), (2024, 1), (2024, 2)]


def test_sec_cyber_classify_items():
    from snapshot.research.sec_cyber_count import classify
    assert classify("1.05,9.01") == "1.05" and classify("8.01") == "8.01" and classify("7.01,9.01") == "7.01"
    assert classify("2.02") == "other"


def test_sec_strict_incident_sentences():
    from snapshot.research.sec_cyber_count import describes_incident
    assert describes_incident("On November 3, 2026, the Company detected a cybersecurity incident affecting certain systems.")
    assert not describes_incident("Forward-looking statements include risks such as a cybersecurity incident that could adversely affect us.")
    assert not describes_incident("We have not experienced material losses.")


def test_ransomware_history_reads_backfill(tmp_path):
    f = tmp_path / "h.csv"
    f.write_text("month,dimension,value,count\n2023-01,all,all,5\n2026-08,all,all,9\n2023-01,group,x,5\n")
    h = r.ransomware_history([("b", {"I7a_ransomware_postings": {"2026-08": 3}})], history_csv=f)
    assert h == {"2023-01": 5, "2026-08": 3}
