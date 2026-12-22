

def test_watchlist_scan_ignores_name_numbers():
    """2 Dec 2026: names with numbers and 'Ai' as a first name are not AI signals; real tools are."""
    from snapshot.classify import unmatched_ai_signals as u
    assert not u(["Ikram-4"]) and not u(["Edward-x (@YLChen-007)"]) and not u(["Ai Ho (@j3ssiejjj)"])
    assert u(["Submersion.ai"]) and u(["kolega-ai-dev"]) and u(["Foo-3.5"])
    # 22 Dec 2026 (term list v1.3): promoted tools are now matched, so no longer "unmatched"
    from snapshot.classify import ai_credit_matches as m
    assert m(["ZAST.AI"]) and m(["aisafe-bot"]) and not u(["ZAST.AI"])


def test_gateway_needs_security_qualifier():
    """22 Dec 2026 (freeze item 10): 'gateway' alone no longer puts a product in the edge slot."""
    from snapshot.classify import product_category as pc
    assert pc(["SEPPmail AG|Secure Email Gateway"]) == "a_edge"
    assert pc(["Acme|SSL VPN Gateway"]) == "a_edge"
    for a in (["envoyproxy|gateway"], ["jupyter-server|enterprise_gateway"], ["Intrado|911 Emergency Gateway"]):
        assert pc(a) != "a_edge"
