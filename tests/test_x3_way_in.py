"""X3 attack log: the "way in" column (author's decision 30 Nov 2026, BUILD_OUT item 59a)."""
import csv
from pathlib import Path

import pytest

LOG = Path(__file__).resolve().parents[1] / "exploratory/ai_attack_campaigns.csv"
ALLOWED = {"known_flaw", "misconfiguration", "credentials", "new_flaw", "not_stated", "other"}


@pytest.mark.skipif(not LOG.exists(), reason="private exploratory data not linked")
def test_every_case_has_an_allowed_way_in():
    rows = list(csv.DictReader(LOG.open(encoding="utf-8")))
    assert rows and all(r.get("way_in") in ALLOWED for r in rows)
    for r in rows:      # a named CVE that is how the attacker got in is a known or new flaw
        if r["way_in"] == "known_flaw" and r["cve_ids"]:
            assert r["cve_ids"].startswith("CVE-")
