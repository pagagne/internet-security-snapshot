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
