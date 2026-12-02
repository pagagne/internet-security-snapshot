

def test_watchlist_scan_ignores_name_numbers():
    """2 Dec 2026: names with numbers and 'Ai' as a first name are not AI signals; real tools are."""
    from snapshot.classify import unmatched_ai_signals as u
    assert not u(["Ikram-4"]) and not u(["Edward-x (@YLChen-007)"]) and not u(["Ai Ho (@j3ssiejjj)"])
    assert u(["ZAST.AI"]) and u(["aisafe-bot"]) and u(["kolega-ai-dev"]) and u(["Foo-3.5"])
