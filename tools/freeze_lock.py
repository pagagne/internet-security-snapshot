"""Record the core-v1.2 freeze in prereg/LOCKED.yaml (run on 29 Dec 2026, at the author's freeze).

The list is the lock list adopted on 22 Dec 2026 (docs/WORKFLOWS.md, "Lock list"; decision item 22),
with the files the 22 Dec decisions made scored. Files already locked keep their entry and get the
current checksum; new files are added with deviation null. Run with --check to list what would
change without writing.

    python tools/freeze_lock.py [--check]
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "core-v1.2"

LOCK = {
    # data workflows (decision item 22)
    ".github/workflows/quarterly-pull.yml": "data workflow",
    ".github/workflows/rebuild-check.yml": "data workflow",
    ".github/workflows/honeypot.yml": "data workflow (feeds a measure)",
    ".github/workflows/greynoise.yml": "data workflow (feeds a measure)",
    # the container
    "Dockerfile": "container",
    "requirements.lock": "container's pinned packages",
    # collectors
    **{f"src/snapshot/collect/{n}.py": "collector" for n in
       ("kev", "cve", "nvd", "epss", "sec", "radar", "ransomware", "vulncheck", "apnic", "shadowserver",
        "isc_honeypot", "greynoise", "http")},
    "src/snapshot/pull.py": "quarterly pull",
    # scoring code
    **{f"src/snapshot/{n}.py": "scoring" for n in
       ("race", "events", "evaluate", "labels", "t7", "autoaccept", "agreement", "series", "classify",
        "cohort", "fixdates")},
    "src/snapshot/research/practice_eval.py": "scoring (the evaluation that evaluate.py runs)",
    # configuration (22 Dec decisions: cohort rules v1.2, term list v1.3, cause map v1.1)
    "config/cohort_rules.yaml": "configuration",
    "config/ai_credit_terms.yaml": "configuration",
    "config/root_cause_map.yaml": "configuration",
    "config/ai_credit_auto_accept.yaml": "configuration",
    "config/sweep_queries.yaml": "X3 sweep lists (exploratory, locked)",
    "src/snapshot/x3questions.py": "X3 quarterly questions (exploratory, locked)",
}


def sha(p: str) -> str:
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    path = ROOT / "prereg/LOCKED.yaml"
    text = path.read_text()
    data = yaml.safe_load(text)
    files = data["files"]
    missing = [p for p in LOCK if not (ROOT / p).exists()]
    if missing:
        raise SystemExit(f"missing files: {missing}")
    changes = []
    for p, why in LOCK.items():
        h = sha(p)
        if p not in files:
            changes.append(f"add {p} ({why})")
            files[p] = {"sha256": h, "deviation": None, "note": f"{why}; locked at {BASELINE}"}
        elif files[p]["sha256"] != h:
            changes.append(f"CHANGED since its lock: {p} (needs a deviation entry first)")
    print("\n".join(changes) or "nothing to change")
    if a.check or any(c.startswith("CHANGED") for c in changes):
        return 1 if any(c.startswith("CHANGED") for c in changes) else 0
    data["baseline"] = BASELINE
    head = text.split("baseline:")[0].replace("baseline core-v1.1", f"baseline {BASELINE}")
    body = yaml.safe_dump({k: v for k, v in data.items()}, sort_keys=False, width=110, allow_unicode=True)
    path.write_text(head + body)
    print(f"prereg/LOCKED.yaml: baseline {BASELINE}, {len(files)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
