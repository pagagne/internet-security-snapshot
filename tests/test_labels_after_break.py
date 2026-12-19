from snapshot.labels import direction_after_break, label_after_break, registered_label

# Quarters 2025Q1..2027Q1 (thousands, illustrative); break in Feb 2026, so the first full
# post-break quarter is 2026Q2 (index 5).
V = [10, 11, 12, 12.8, 15.2, 20.7, 36.9, 55, 45]
START = 5


def test_first_comparisons_use_only_post_break_quarters():
    # 2026Q4 (index 7) against median(2026Q2, Q3) = 28.8: up
    assert direction_after_break(V, 7, START) == 1
    # 2027Q1 (index 8) against median(2026Q2..Q4) = 36.9: up, mildly
    assert direction_after_break(V, 8, START) == 1


def test_needs_two_post_break_quarters():
    import pytest
    with pytest.raises(ValueError):
        direction_after_break(V, 6, START)


def test_falls_back_to_four_quarter_median():
    v = V + [50, 52, 51, 53]
    t = len(v) - 1
    assert direction_after_break(v, t, START) == direction_after_break(v, t, 0)


def test_label_and_registered_side_by_side():
    assert label_after_break(V, START) == "Rising"
    assert registered_label(V) == "Rising"
