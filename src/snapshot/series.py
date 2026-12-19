"""Monthly-series analysis of the pre-registration, Section 9, for T5 (discovery pressure).

Section 9: "monthly series, log-transformed, decomposed with STL; the quarter's seasonally
adjusted value is compared with its baseline. PELT changepoints flagged." Decision item 25
(author, 19 Dec 2026, option 1, a clarification): T5 is scored on the seasonally adjusted level
against the registered baseline (median of the four preceding quarters, Section 4), with the
changepoints flagged and the year-over-year growth rate printed beside the label.

Settings adopted by the author on 19 Dec 2026 ("Standard rules", by card; Claude's proposal; the
registration names STL and PELT but no settings, so this is a clarification):
- months from January 2017 to the end of the quarter being evaluated; rejected records excluded;
- STL on the natural log of monthly counts, period 12, robust, with a stable seasonal smoother
  (seasonal=35), fitted only on complete calendar years before the evaluated quarter's year;
  months of the current year are adjusted with each calendar month's average factor over the
  last three fitted years, so a surge inside the current year cannot leak into its own
  seasonal factors;
- the quarter's adjusted value is the sum of its three seasonally adjusted months, so it reads
  as a count;
- PELT on the log series, l2 cost, minimum segment six months, penalty set by the standard
  rule 2 x sigma^2 x log(n) (sigma estimated from the median absolute month-to-month change),
  so the penalty is not chosen by looking at which breaks it finds. A break is reported as the
  first month of the new segment.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from . import labels

STL_PERIOD, STL_SEASONAL, FACTOR_YEARS = 12, 35, 3
PELT_MODEL, PELT_MIN_SIZE = "l2", 6
START = "2017-01"


def monthly_counts(published: pd.Series, end: pd.Timestamp) -> pd.Series:
    """Counts per calendar month from START to the month of `end` (inclusive), zeros kept."""
    months = pd.period_range(START, pd.Timestamp(end).to_period("M"), freq="M")
    p = pd.to_datetime(published).dt.to_period("M")
    return p.value_counts().reindex(months, fill_value=0).sort_index()


def seasonally_adjusted(monthly: pd.Series) -> pd.DataFrame:
    """STL on log counts fitted on complete years before the last month's year; the current
    year's months use the average factor of the last FACTOR_YEARS fitted years."""
    from statsmodels.tsa.seasonal import STL
    y = np.log(monthly.clip(lower=1).astype(float))
    cur = monthly.index[-1].year
    fit = y[y.index.year < cur]
    res = STL(fit.values, period=STL_PERIOD, seasonal=STL_SEASONAL, robust=True).fit()
    seas_fit = pd.Series(res.seasonal, index=fit.index)
    recent = seas_fit[seas_fit.index.year >= cur - FACTOR_YEARS]
    avg = recent.groupby(recent.index.month).mean()
    seas = pd.concat([seas_fit, pd.Series([avg[m.month] for m in y.index[y.index.year == cur]],
                                          index=y.index[y.index.year == cur])])
    return pd.DataFrame({"count": monthly, "log": y, "seasonal": seas,
                         "adjusted": np.exp(y - seas)})


def pelt_penalty(monthly: pd.Series) -> float:
    """2 x sigma^2 x log(n), sigma from the median absolute month-to-month change of the log."""
    y = np.log(monthly.clip(lower=1).astype(float)).values
    sigma = np.median(np.abs(np.diff(y))) / 0.6745 / math.sqrt(2)
    return float(2 * sigma ** 2 * math.log(len(y)))


def changepoints(monthly: pd.Series) -> list[str]:
    """PELT breaks on the log series, as the first month of each new segment (YYYY-MM)."""
    import ruptures as rpt
    sig = np.log(monthly.clip(lower=1).astype(float)).values.reshape(-1, 1)
    bk = rpt.Pelt(model=PELT_MODEL, min_size=PELT_MIN_SIZE).fit(sig).predict(pen=pelt_penalty(monthly))
    return [str(monthly.index[b]) for b in bk[:-1]]


def quarterly_adjusted(adj: pd.DataFrame) -> pd.Series:
    """Sum of the three adjusted months per quarter (complete quarters only)."""
    q = adj["adjusted"].groupby(adj.index.asfreq("Q")).agg(["sum", "count"])
    return q.loc[q["count"] == 3, "sum"]


def _scored(m: pd.Series, adj: pd.DataFrame, qa: pd.Series, form: str) -> dict:
    """Baseline, direction, label and breaks for a quarterly adjusted series."""
    vals = [float(v) for v in qa.values]
    t = len(vals) - 1
    return {"form": form,
            "quarters": {str(k): round(float(v), 4) for k, v in qa.tail(8).items()},
            "baseline_median": round(float(np.median(vals[t - 4:t])), 4) if t >= 4 else None,
            "ratio_to_baseline": round(vals[t] / float(np.median(vals[t - 4:t])), 3) if t >= 4 and np.median(vals[t - 4:t]) else None,
            "direction": labels.direction(vals, t) if t >= 4 else None,
            "label": labels.registered_label(vals) if t >= 5 else "No clear direction",
            "changepoints": changepoints(m),
            "seasonal_factor_range_this_year": [round(math.exp(adj["seasonal"].iloc[-12:].min()), 3),
                                               round(math.exp(adj["seasonal"].iloc[-12:].max()), 3)]}


def t6_ransomware(monthly: pd.Series, quarter_end: pd.Timestamp) -> dict:
    """T6 (a): ransomware leak-site posts per month, as for T5 (counts; quarter = sum of the
    three adjusted months). `monthly`: counts indexed by 'YYYY-MM' (background series extended
    each quarter with the study's own collection; author, 19 Dec 2026)."""
    m = pd.Series(monthly, dtype=float)
    m.index = pd.PeriodIndex(m.index, freq="M")
    m = m.sort_index()[: pd.Timestamp(quarter_end).to_period("M")]
    adj = seasonally_adjusted(m)
    return _scored(m, adj, quarterly_adjusted(adj), "seasonally adjusted level of monthly posts")


def t7_adjusted_share(ai_monthly: pd.Series, total_monthly: pd.Series, quarter_end: pd.Timestamp,
                      name: str) -> dict:
    """T7: the AI-credited share, seasonally adjusted (author, 19 Dec 2026, "Adjust now", against
    Claude's recommendation; recorded as his decision). Months with no AI credits are set to half
    the smallest positive share so the log exists; the quarter's value is the mean of its three
    adjusted monthly shares, in percent."""
    tot = total_monthly.astype(float)
    share = 100 * ai_monthly.reindex(tot.index, fill_value=0).astype(float) / tot.clip(lower=1)
    pos = share[share > 0]
    floor = float(pos.min()) / 2 if len(pos) else 1e-4
    sh = share.clip(lower=floor)
    from statsmodels.tsa.seasonal import STL
    y = np.log(sh)
    cur = sh.index[-1].year
    fit = y[y.index.year < cur]
    res = STL(fit.values, period=STL_PERIOD, seasonal=STL_SEASONAL, robust=True).fit()
    seas_fit = pd.Series(res.seasonal, index=fit.index)
    recent = seas_fit[seas_fit.index.year >= cur - FACTOR_YEARS]
    avg = recent.groupby(recent.index.month).mean()
    seas = pd.concat([seas_fit, pd.Series([avg[mm.month] for mm in y.index[y.index.year == cur]],
                                          index=y.index[y.index.year == cur])])
    adj = pd.DataFrame({"share": share, "seasonal": seas, "adjusted": np.exp(y - seas)})
    q = adj["adjusted"].groupby(adj.index.asfreq("Q")).agg(["mean", "count"])
    qa = q.loc[q["count"] == 3, "mean"]
    out = _scored(sh, adj, qa, f"seasonally adjusted share ({name}), percent")
    out["zero_months_floored_at_pct"] = round(floor, 5)
    return out


def t5(published: pd.Series, quarter_end: pd.Timestamp, yoy_growth_pct: float | None = None) -> dict:
    """The T5 result for the quarter ending at `quarter_end`."""
    m = monthly_counts(published, quarter_end)
    adj = seasonally_adjusted(m)
    qa = quarterly_adjusted(adj)
    vals = [float(v) for v in qa.values]
    t = len(vals) - 1
    out = {"form": "seasonally adjusted level (decision item 25, option 1)",
           "quarters": {str(k): round(float(v), 1) for k, v in qa.tail(8).items()},
           "baseline_median": round(float(np.median(vals[t - 4:t])), 1) if t >= 4 else None,
           "ratio_to_baseline": round(vals[t] / float(np.median(vals[t - 4:t])), 3) if t >= 4 else None,
           "direction": labels.direction(vals, t) if t >= 4 else None,
           "label": labels.registered_label(vals) if t >= 5 else "No clear direction",
           "changepoints": changepoints(m),
           "growth_on_same_quarter_last_year_pct": yoy_growth_pct,
           "seasonal_factor_range_this_year": [round(math.exp(adj["seasonal"].iloc[-12:].min()), 3),
                                               round(math.exp(adj["seasonal"].iloc[-12:].max()), 3)]}
    return out


def label_sentence(r: dict) -> str:
    """The sentence printed with the label while the baseline still holds pre-break quarters
    (decision item 25, 19 Dec 2026)."""
    breaks = r.get("changepoints") or []
    if not breaks:
        return ""
    last = breaks[-1]
    return (f"The series has a flagged break in {pd.Period(last, 'M').strftime('%B %Y')}. While the "
            "four quarters it is compared with include quarters from before that break, a "
            "\"Rising\" label can reflect one step up rather than a continuing climb; part of the "
            "2026 rise also comes from a few issuers assigning many more identifiers. The growth "
            "rate beside the label shows how fast the count is still changing.")
