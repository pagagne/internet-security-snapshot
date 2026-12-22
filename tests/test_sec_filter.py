"""T6(b) filter (freeze decision 2, 22 Dec 2026): Items 1.05, 8.01, 7.01; 8-K text and press releases only."""
from snapshot.collect.sec import describes_incident, doc_kept, item_kind


def test_doc_types():
    assert doc_kept("8-K") and doc_kept("EX-99.1") and doc_kept("ex-99")
    assert not doc_kept("EX-10.1") and not doc_kept("EX-4.2") and not doc_kept("")


def test_incident_text():
    assert describes_incident("On March 3, 2026, the Company detected a cybersecurity incident affecting its systems.")
    assert not describes_incident("A cybersecurity incident could adversely affect our business, as described in risk factors.")
    assert not describes_incident("The Company entered into a credit agreement with the lenders.")


def test_item_kind():
    assert item_kind("1.05,9.01") == "1.05" and item_kind("8.01") == "8.01" and item_kind("7.01,9.01") == "7.01"
    assert item_kind("2.02") == "other"
