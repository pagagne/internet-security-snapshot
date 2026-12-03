"""APNIC Labs world-map tables (X20): parsed as published. Synthetic figures only."""
import pytest

from snapshot.collect import apnic

DNSSEC = """<p>30 day average (01/10/2026 - 30/10/2026)</p>
      var table = new google.visualization.arrayToDataTable([
        ['CC', 'Country', 'DNSSEC Validates','Partial Validates','Total Validates','Samples','Weight','Weighted Samples']        ,
["<a href=\\"/dnssec/ZZ\\">ZZ</a>","<a href=\\"/dnssec/ZZ\\">Testland</a>, <a href=\\"/dnssec/XL\\">Some Region</a>, <a href=\\"/dnssec/XB\\">Somewhere</a>",{v: 12.50, f:'12.50%'}, {v: 1.25, f: '1.25%'}, {v: 13.75, f: '13.75%'},1000,0.50,500],
["<a href=\\"/dnssec/YY\\">YY</a>","<a href=\\"/dnssec/YY\\">Otherland</a>, <a href=\\"/dnssec/XL\\">Some Region</a>, <a href=\\"/dnssec/XB\\">Somewhere</a>",{v: 2.00, f:'2.00%'}, {v: 0.00, f: '0.00%'}, {v: 2.00, f: '2.00%'},20,1.00,20]
      ]);
"""
RPKI = """<p>7 day span (24/10/2026 - 30/10/2026)</p>
      var table = new google.visualization.arrayToDataTable([
        ['CC', 'Country', 'I-RoV Filtering','Samples','Weight','Weighted Samples']        ,
["<a href=\\"/rpki/ZZ\\">ZZ</a>","<a href=\\"/rpki/ZZ\\">Testland</a>, <a href=\\"/rpki/XL\\">Some Region</a>, <a href=\\"/rpki/XB\\">Somewhere</a>",{v: 40.00, f:'40.00%'},300,1.20,360],
      ]);
"""


def test_dnssec_table_as_published():
    df = apnic.parse("dnssec", DNSSEC)
    assert list(df.cc) == ["ZZ", "YY"]
    r = df.iloc[0]
    assert (r.dnssec_validating_pct, r.dnssec_partial_pct, r.dnssec_total_pct) == (12.5, 1.25, 13.75)
    assert (r.samples, r.weight, r.weighted_samples) == (1000, 0.5, 500)
    assert (r.country, r.region, r.continent) == ("Testland", "Some Region", "Somewhere")
    assert (r.window_days, r.window_kind, r.window_start, r.window_end) == (30, "average", "2026-10-01", "2026-10-30")


def test_rpki_table_as_published():
    r = apnic.parse("rpki", RPKI).iloc[0]
    assert (r.cc, r.rpki_irov_filtering_pct, r.samples, r.window_days, r.window_end) == ("ZZ", 40.0, 300, 7, "2026-10-30")


def test_block_or_challenge_is_a_gap_not_worked_around():
    with pytest.raises(RuntimeError, match="not worked around"):
        apnic.parse("dnssec", "<html>Please complete the captcha</html>")


def test_missing_table_or_window_fails_loudly():
    with pytest.raises(ValueError):
        apnic.parse("dnssec", "<p>nothing here</p>")
    with pytest.raises(ValueError, match="country table"):
        apnic.parse("rpki", "<p>7 day span (24/10/2026 - 30/10/2026)</p>")


def test_credit_line_names_apnic_labs():
    assert "APNIC Labs" in apnic.CREDIT


class _R:
    def __init__(self, text="", data=None):
        self.text, self._data, self.encoding = text, data, "utf-8"

    def json(self):
        return self._data


def _dnssec_page(end):
    return DNSSEC.replace("(01/10/2026 - 30/10/2026)", f"(03/07/2026 - {end})").replace("30 day", "90 day")


def test_dnssec_quarter_window_handles_the_month_quirk(monkeypatch):
    seen = []

    def fake(url, params=None, **kw):
        seen.append(params["d"])
        return _R(_dnssec_page("30/09/2026" if params["d"] == "30/08/2026" else "30/10/2026"))
    monkeypatch.setattr(apnic, "get", fake)
    import datetime as dt
    df = apnic.dnssec(dt.date(2026, 9, 30))
    assert seen == ["30/08/2026"] and df.iloc[0].window_end == "2026-09-30" and df.iloc[0].window_days == 90


def test_dnssec_quirk_fixed_upstream_and_wrong_window_is_a_gap(monkeypatch):
    import datetime as dt
    monkeypatch.setattr(apnic, "get", lambda url, params=None, **kw: _R(_dnssec_page(
        "30/09/2026" if params["d"] == "30/09/2026" else "30/10/2026")))
    assert apnic.dnssec(dt.date(2026, 9, 30)).iloc[0].window_end == "2026-09-30"
    monkeypatch.setattr(apnic, "get", lambda url, params=None, **kw: _R(_dnssec_page("17/11/2026")))
    with pytest.raises(ValueError, match="no table for the 90 days ending 2026-09-30"):
        apnic.dnssec(dt.date(2026, 9, 30))


def test_rpki_takes_the_112_day_value_on_the_quarter_end(monkeypatch):
    import datetime as dt
    series = {"data": [
        {"112": {"seen": 10, "filter_rate": 11.0}, "date": "2026-09-29"},
        {"112": {"seen": 20, "filter_rate": 22.0}, "date": "2026-09-30"},
        {"112": {"seen": 30, "filter_rate": 33.0}, "date": "2026-10-01"}]}
    monkeypatch.setattr(apnic, "get", lambda url, params=None, **kw: _R(data=series))
    df = apnic.rpki(dt.date(2026, 9, 30), ["ZZ"])
    r = df.iloc[0]
    assert (r.rpki_irov_filtering_pct, r.window_end, r.window_days, r.window_start) == (22.0, "2026-09-30", 112, "2026-06-11")
    assert apnic.rpki(None, ["ZZ"]).iloc[0].window_end == "2026-10-01"


def test_empty_shell_is_read_again(monkeypatch):
    """1 Dec 2026: an empty page shell is retried; the full page is then parsed."""
    from snapshot.collect import apnic

    class R:
        def __init__(self, text):
            self.text, self.encoding = text, "utf-8"

    full = 'x 90 day average (02/09/2026 - 30/11/2026) y'
    answers = iter([R("<title>DNSSEC World Map</title>"), R(full)])
    monkeypatch.setattr(apnic, "get", lambda *a, **k: next(answers))
    monkeypatch.setattr(apnic.time, "sleep", lambda s: None)
    assert apnic._page("/dnssec", {"w": 90}) == full


def test_six_reads_with_longer_last_waits(monkeypatch):
    """Author, 1 Dec 2026: six reads in all; the waits before the 5th and 6th are the longest."""
    from snapshot.collect import apnic

    class R:
        text, encoding = "<title>DNSSEC World Map</title>", "utf-8"

    calls, waits = [], []
    monkeypatch.setattr(apnic, "get", lambda *a, **k: calls.append(1) or R())
    monkeypatch.setattr(apnic.time, "sleep", waits.append)
    apnic._page("/dnssec")
    assert len(calls) == 6 and len(waits) == 5
    assert waits[3] > waits[2] and waits[4] > waits[3]


def test_rpki_country_list_falls_back_to_dnssec(monkeypatch):
    """3 Dec 2026: an empty RPKI world page no longer stops the read."""
    import pandas as pd
    from snapshot.collect import apnic
    d = pd.DataFrame({"cc": ["NA", "FR"], "country": ["Namibia", "France"], "region": ["", ""], "continent": ["", ""]})
    monkeypatch.setattr(apnic, "dnssec", lambda end: d.copy())
    monkeypatch.setattr(apnic, "_page", lambda *a, **k: "<title>RPKI World Map</title>")
    seen = {}
    def rpki(end, codes):
        seen["codes"] = codes
        return pd.DataFrame({"cc": ["FR", "XA"], "rpki_irov_filtering_pct": [50.0, 40.0]})
    monkeypatch.setattr(apnic, "rpki", rpki)
    out = apnic.fetch()
    assert seen["codes"] == ["NA", "FR", "XA"]
    assert list(out["rpki"]["country"]) == ["France", "World"]
