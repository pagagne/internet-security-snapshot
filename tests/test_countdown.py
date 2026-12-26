"""Countdown to the next study run on the landing page (author, 17 Nov 2026)."""
import datetime as dt

from snapshot import reportpage as R


def test_labels_and_days():
    assert R.next_run(dt.date(2026, 11, 17)) == (dt.date(2026, 12, 1), "Dry run 1 of the quarterly pull")
    assert R.next_run(dt.date(2026, 12, 2))[1] == "Dry run 2, with all available sources"
    assert R.next_run(dt.date(2026, 12, 16)) == (dt.date(2027, 1, 1), "Pilot run: Q4 2026 quarterly pull")
    assert R.next_run(dt.date(2027, 1, 2))[1] == "Pilot run: Q4 2026 final pull"
    assert R.next_run(dt.date(2027, 2, 2)) == (dt.date(2027, 4, 1), "Q1 2027 quarterly pull")


def test_svg_gives_the_span():
    """Before a run: days to go, start time, collection length and the run's end (author, 26 Dec 2026)."""
    s = R.countdown_svg(dt.date(2026, 11, 17), "dark")
    assert "in 14 days" in s and "Tue 1 Dec 2026" in s and "06:00 UTC" in s
    s = R.countdown_svg(dt.date(2026, 12, 26), "light")
    assert "in 6 days" in s and "about an hour and a half" in s and "final report on Tue 2 Feb 2027" in s
    assert "today" in R.countdown_svg(dt.date(2026, 12, 1), "light")
    assert "tomorrow" in R.countdown_svg(dt.date(2026, 11, 30), "light")


def test_run_in_progress():
    """From the provisional pull to the final report the line becomes a progress picture."""
    c = R.run_cycle(dt.date(2027, 1, 12))
    assert c["label"] == "Pilot run: Q4 2026" and c["steps"][2][0] == "Hand check" and c["current"] == 2
    assert 0 < c["pct"] < 100
    s = R.countdown_svg(dt.date(2027, 1, 1), "light")
    assert "collecting today" in s and "day 1 of" in s
    assert R.run_cycle(dt.date(2027, 2, 3)) is None and "Next study run" in R.countdown_svg(dt.date(2027, 2, 3), "light")
