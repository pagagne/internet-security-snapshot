"""Quarter edges and time zones (27 Dec 2026 review before the freeze, author: "Yes, today").

The rule the code follows, checked here: every collected timestamp is turned into UTC when it is
read (util.parse_ts), date-only values count as that UTC day, and a quarter holds the UTC days
from its first to its last day inclusive. So a CVE published at 23:30 US Eastern on 31 December is
a 1 January (next-quarter) record, and a KEV entry dated 31 December stays in the old quarter.
"""
import datetime as dt

import pandas as pd

from snapshot.events import _date
from snapshot.util import Quarter, parse_ts


def test_quarter_edges_inclusive():
    q = Quarter.parse("2026Q4")
    assert q.start == dt.date(2026, 10, 1) and q.end == dt.date(2026, 12, 31)
    assert q.contains(dt.date(2026, 10, 1)) and q.contains(dt.date(2026, 12, 31))
    assert not q.contains(dt.date(2026, 9, 30)) and not q.contains(dt.date(2027, 1, 1))
    for text, end in [("2027Q1", dt.date(2027, 3, 31)), ("2027Q2", dt.date(2027, 6, 30)),
                      ("2027Q3", dt.date(2027, 9, 30)), ("2028Q1", dt.date(2028, 3, 31))]:
        assert Quarter.parse(text).end == end


def test_collected_timestamps_become_utc_days():
    assert parse_ts("2026-12-31T23:30:00-05:00").date() == dt.date(2027, 1, 1)   # evening ET = next UTC day
    assert parse_ts("2027-01-01T01:00:00+02:00").date() == dt.date(2026, 12, 31)  # early in Europe = previous UTC day
    assert parse_ts("2026-12-31T23:59:59Z").date() == dt.date(2026, 12, 31)
    assert parse_ts("2026-12-31").date() == dt.date(2026, 12, 31)                 # date only (KEV dateAdded)


def test_scoring_days_keep_the_utc_day():
    for text, day in [("2026-12-31T23:30:00-05:00", dt.date(2027, 1, 1)), ("2026-12-31", dt.date(2026, 12, 31))]:
        ts = pd.Timestamp(parse_ts(text))
        assert _date(ts).date() == day
    assert _date("2026-12-31").date() == dt.date(2026, 12, 31)                    # hand-check dates are plain days
    assert _date("") is None and _date(None) is None
