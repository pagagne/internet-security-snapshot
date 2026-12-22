

def test_watchlist_scan_ignores_name_numbers():
    """2 Dec 2026: names with numbers and 'Ai' as a first name are not AI signals; real tools are."""
    from snapshot.classify import unmatched_ai_signals as u
    assert not u(["Ikram-4"]) and not u(["Edward-x (@YLChen-007)"]) and not u(["Ai Ho (@j3ssiejjj)"])
    assert u(["Submersion.ai"]) and u(["kolega-ai-dev"]) and u(["Foo-3.5"])
    # 22 Dec 2026 (term list v1.3): promoted tools are now matched, so no longer "unmatched"
    from snapshot.classify import ai_credit_matches as m
    assert m(["ZAST.AI"]) and m(["aisafe-bot"]) and not u(["ZAST.AI"])
