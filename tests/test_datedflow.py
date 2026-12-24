"""Dated data-flow diagram (snapshot.datedflow, 29 Nov 2026)."""
from snapshot import datedflow


def test_every_mark_comes_from_the_schedule():
    svg = datedflow.build()
    for label in ("1 Dec dry run", "29 Dec core freeze", "17 Feb document lock", "1 Apr Q1",
                  "24 Dec page goes live", "15 Mar plan review"):
        assert label in svg
    assert "<svg" in svg and svg.rstrip().endswith("</svg>")


def test_committed_copy_is_current():
    assert datedflow.OUT.read_text() == datedflow.build()
