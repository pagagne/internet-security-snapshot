from snapshot.research import depsdev_adoption as D


def test_stages_are_counted_and_shares_computed(monkeypatch):
    kev = {"vulnerabilities": [{"cveID": "CVE-1", "dateAdded": "2026-08-01"}, {"cveID": "CVE-2", "dateAdded": "2026-08-02"}]}
    def js(url):
        if url == D.KEV_URL: return kev
        if "osv.dev" in url: return {"affected": [{"package": {"ecosystem": "npm", "name": "p"}, "versions": ["1.0"]}]}
        if ":dependents" in url: return {"dependentCount": 10 if "1.0" in url else 30}
        return {"versions": [{"versionKey": {"version": "1.0"}}, {"versionKey": {"version": "2.0"}}]}
    monkeypatch.setattr(D, "_json", js)
    monkeypatch.setattr(D, "ghsa_ids", lambda c: ["GHSA-x"] if c == "CVE-1" else [])
    st = {}
    d = D.probe("2026-07-01", "2026-09-30", stages=st)
    assert st["kev_flaws"] == 2 and st["with_ghsa"] == 1 and st["package_entries"] == 1
    assert d.iloc[0]["share_on_affected"] == 0.25
