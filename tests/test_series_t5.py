import numpy as np
import pandas as pd

from snapshot import series


def _published(levels):
    """One timestamp per record: `levels` maps 'YYYY-MM' to a count."""
    out = []
    for k, v in levels.items():
        out += [pd.Timestamp(k + "-15")] * int(v)
    return pd.Series(out)


def test_flat_series_has_no_label_and_a_step_is_flagged():
    rng = np.random.default_rng(1)
    months = pd.period_range("2017-01", "2026-09", freq="M")
    flat = {str(m): 1000 + rng.integers(-40, 40) for m in months}
    r = series.t5(_published(flat), pd.Timestamp("2026-09-30"))
    assert r["label"] == "No clear direction" or abs(r["ratio_to_baseline"] - 1) < 0.1
    step = {str(m): (3000 if str(m) >= "2026-03" else 1000) + rng.integers(-40, 40) for m in months}
    r = series.t5(_published(step), pd.Timestamp("2026-09-30"))
    assert "2026-03" in r["changepoints"]
    assert r["label"] == "Rising"


def test_current_year_cannot_shape_its_own_seasonal_factors():
    months = pd.period_range("2017-01", "2026-09", freq="M")
    base = {str(m): 1000 for m in months}
    surge = dict(base, **{str(m): 5000 for m in months if str(m) >= "2026-07"})
    a = series.seasonally_adjusted(series.monthly_counts(_published(base), pd.Timestamp("2026-09-30")))
    b = series.seasonally_adjusted(series.monthly_counts(_published(surge), pd.Timestamp("2026-09-30")))
    assert np.allclose(a["seasonal"].iloc[-9:].values, b["seasonal"].iloc[-9:].values)


def test_report_lines_show_the_scored_form():
    from snapshot.reportpage import _t5_lines
    months = pd.period_range("2017-01", "2026-09", freq="M")
    step = {str(m): (3000 if str(m) >= "2026-03" else 1000) for m in months}
    t = series.t5(_published(step), pd.Timestamp("2026-09-30"), 150.0)
    t["sentence"] = series.label_sentence(t)
    text = " ".join(_t5_lines({"I5": {"t5": t}}))
    assert "Seasonally adjusted level" in text and "2026-03" in text and "March 2026" in text
    assert "not computed" in " ".join(_t5_lines({"I5": {"t5": {"error": "x"}}}))
