"""The plain feed list matches config/feeds.yaml (author, 25 Dec 2026)."""
import yaml

from snapshot import feedlist


def test_feed_list_current_and_complete():
    t = feedlist.text()
    assert feedlist.DOC.read_text() == t
    cfg = yaml.safe_load(feedlist.CONFIG.read_text())
    for f in cfg["feeds"] + cfg.get("hand_pages", []):
        assert feedlist._name(f)[0] in t            # every source, read or held, is listed
    assert "| Source | Reason |" in t                # held sources show their reason
