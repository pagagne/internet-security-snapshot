"""Wide-net T1(a) first wave (22 Dec 2026, BUILD_OUT 64): the earliest dated signal wins."""
from snapshot.research.widenet import combine


def test_earliest_signal_wins():
    kev = [{"cve": "CVE-1", "kev_date": "2026-10-20", "vendor": "Microsoft"},
           {"cve": "CVE-2", "kev_date": "2026-11-05", "vendor": "Acme"},
           {"cve": "CVE-3", "kev_date": "2026-11-10", "vendor": "Acme"}]
    ms = {"CVE-1": {"release_date": "2026-10-14", "exploited": True}}
    itw = {"CVE-2": "2026-10-30", "CVE-3": "2026-11-12"}
    r = {x["cve"]: x for x in combine(kev, ms, itw)}
    assert r["CVE-1"]["wide_attack_date"] == "2026-10-14" and r["CVE-1"]["days_earlier"] == 6
    assert r["CVE-2"]["wide_basis"] == "inthewild.io report" and r["CVE-2"]["days_earlier"] == 6
    assert r["CVE-3"]["wide_basis"] == "CISA listing" and r["CVE-3"]["days_earlier"] == 0
