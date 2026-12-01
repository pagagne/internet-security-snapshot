

def test_review_list_masks_emails():
    """1 Dec 2026 (privacy issue #109): no email address in a review list."""
    from snapshot.review import mask_emails
    assert mask_emails("Found by Ann (ann.lee@foo" + ".net) with Claude") == "Found by Ann ([name removed]@foo.net) with Claude"
    assert mask_emails("41898282+github-actions[bot]@users.noreply.github.com") .endswith("noreply.github.com")

    from snapshot.privacy import scan_text
    assert scan_text("x", mask_emails("by bob@lab" + ".ai")) == []   # the watchdog does not flag a masked address
