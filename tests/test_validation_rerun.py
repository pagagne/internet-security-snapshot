import pandas as pd

from snapshot.research.validation_rerun import _day, events


def test_earliest_listing_is_the_exploitation_date(tmp_path):
    dec = tmp_path / "d.csv"
    dec.write_text("item,cve_id,decided_by,fix_date,fix_status,answered_at,note\n"
                   "v01,CVE-1,author,2024-04-14,corrected,x,\nv02,CVE-2,author,,no_fix_yet,x,\n")
    cisa = pd.DataFrame({"cve_id": ["CVE-1", "CVE-2"], "date": _day(pd.Series(["2024-04-12", "2025-05-05"]))})
    vc = pd.DataFrame({"cve_id": ["CVE-1"], "date": _day(pd.Series(["2024-04-11T10:00:00Z"]))})
    ev = events(["CVE-1", "CVE-2"], cisa, vc, dec).set_index("cve_id")
    assert ev.loc["CVE-1", "t_exploit"] == pd.Timestamp("2024-04-11")
    assert ev.loc["CVE-1", "t_exploit_source"] == "vulncheck_kev"
    assert ev.loc["CVE-2", "t_exploit_source"] == "cisa_kev" and pd.isna(ev.loc["CVE-2", "t_patch"])
