from snapshot.research.core_refine import classify_with


def test_first_mapped_cwe_wins():
    idx = {79: "injection_code_exec", 787: "memory_safety"}
    assert classify_with(idx, ["CWE-20", "CWE-787", "CWE-79"]) == "memory_safety"
    assert classify_with(idx, ["NVD-CWE-noinfo"]) == "other_unknown"
