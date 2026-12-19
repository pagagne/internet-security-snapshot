import pandas as pd

from snapshot.research.x12_evidence import group_releases, release_key


def test_release_key_drops_sizes_and_variants():
    assert release_key("Qwen/Qwen3-7B-Instruct") == release_key("Qwen/Qwen3-72B") == "qwen/qwen3"
    assert release_key("google/gemma-2-9b-it") == "google/gemma-2"
    assert release_key("google/gemma-1.1-2b-it-keras") == release_key("google/gemma-1.1-7b-it") == "google/gemma-1.1"
    assert release_key("Qwen/Qwen2.5-Coder-32B-Instruct") != release_key("Qwen/Qwen2.5-72B")


def test_group_window_splits_far_apart_versions():
    llm = pd.DataFrame({"lab": ["Qwen"] * 3, "id": ["Qwen/Qwen3-7B", "Qwen/Qwen3-72B-Instruct", "Qwen/Qwen3-8B"],
                        "created": pd.to_datetime(["2026-01-05", "2026-01-20", "2026-06-01"])})
    rel = group_releases(llm)
    assert len(rel) == 2 and rel["repos"].tolist() == [2, 1]
