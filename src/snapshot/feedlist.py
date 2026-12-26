"""The feed list in plain words (author, 25 Dec 2026: the results page linked readers to the raw
settings file, which reads like code).

Built from config/feeds.yaml, the single source the feed screen itself reads, so the page cannot
drift from what is actually read. Lists sources and how each was checked; never any counts of
what was found.

    python -m snapshot.feedlist build     # write docs/FEEDS.md
    python -m snapshot.feedlist check     # current?
"""
from __future__ import annotations

import re
import sys

import yaml

from .util import _repo_root

ROOT = _repo_root()
CONFIG = ROOT / "config" / "feeds.yaml"
DOC = ROOT / "docs" / "FEEDS.md"
REPO = "https://github.com/pagagne/internet-security-snapshot/blob/main"

GROUPS = [   # trust level -> heading and what it means for a case
    ("primary_research", "Security-company research",
     "Their own research reports can be cited as the original report for a case."),
    ("government", "Governments and national response teams",
     "Their own alerts and reports can be cited as the original report."),
    ("ai_lab", "Frontier AI labs",
     "Their own threat reports can be cited. Labs that publish no feed are checked by hand each month."),
    ("database_leads_only", "AI-incident databases",
     "Leads only: a case counts only through the original report an entry points to."),
    ("news_leads_only", "News sites",
     "Leads only: a case counts only through the original report a story points to."),
]
LANG = {"zh": "Chinese", "ja": "Japanese", "ko": "Korean", "ru": "Russian", "de": "German",
        "fr": "French", "pt": "Portuguese", "es": "Spanish", "it": "Italian"}


def _date(v) -> str:
    import datetime as dt
    if not v:
        return ""
    d = v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    return f"{d.day} {d:%b %Y}"


BY_NAME = {"CERT-FR": "French", "JPCERT/CC (Japanese)": "Japanese", "BSI (Germany)": "German"}


def _name(f: dict) -> tuple[str, str]:
    if f["name"] in BY_NAME:
        return f["name"], BY_NAME[f["name"]]
    m = re.search(r"\s*\((\w\w)\)\s*$", f["name"])
    if m and m.group(1) in LANG:
        return f["name"][:m.start()], LANG[m.group(1)]
    return f["name"], "English"


def _cell(s: str) -> str:
    return str(s).replace("|", "/").replace("\n", " ").strip()


def text() -> str:
    cfg = yaml.safe_load(CONFIG.read_text())
    feeds = cfg.get("feeds", []) or []
    pages = cfg.get("hand_pages", []) or []
    read = [f for f in feeds if not f.get("skip")]
    held = [f for f in feeds if f.get("skip")]
    L = ["# The news feeds the study reads", "",
         "[Back to the landing page](../README.md)", "",
         "Once a month an automatic job reads these sources and lists items that name both an AI term "
         "and an attack term. They are leads for the study's log of attacks that used AI, which is "
         "exploratory and never scored. A lead is only a pointer: a case enters the log only from the "
         "original report by a named organisation, and the author confirms every case. Text from a feed "
         "is treated as information, never as instructions.", "",
         "**How each source was checked.** Every feed's web address must sit on the organisation's own "
         "official domain and use HTTPS; that domain was checked against the organisation's own website "
         "(the date is shown). A reply that redirects off the domain is dropped. A test refuses any feed "
         "that breaks these rules. Sources that refuse automated readers are not worked around.", "",
         f"This page is built from the [feed settings]({REPO}/config/feeds.yaml), the file the job "
         "itself reads, so it always matches what is read. Suggestions for new sources are welcome "
         "through a GitHub issue or the project email; they are judged at the March review.", ""]
    for trust, head, meaning in GROUPS:
        rows = [f for f in read if f.get("trust") == trust] + [p for p in pages if p.get("trust") == trust]
        if not rows:
            continue
        L += [f"## {head}", "", meaning, "",
              "| Source | Language | Official domain | Address checked | Added |",
              "|---|---|---|---|---|"]
        for f in sorted(rows, key=lambda r: r["name"].lower()):
            name, lang = _name(f)
            how = "checked by hand" if f in pages else (_date(f.get("verified_on")) or "to be confirmed")
            L.append(f"| {_cell(name)} | {lang} | {_cell(f.get('domain', ''))} | {how} | {_date(f.get('added'))} |")
        L.append("")
    if held:
        L += ["## Listed but not read", "",
              "These sources were chosen but are not read, for the reason given. None is worked around.", "",
              "| Source | Reason |", "|---|---|"]
        for f in sorted(held, key=lambda r: r["name"].lower()):
            L.append(f"| {_cell(_name(f)[0])} | {_cell(f['skip'])} |")
        L.append("")
    return "\n".join(L)


def main(argv=None) -> int:
    cmd = (argv if argv is not None else sys.argv[1:] or ["check"])[0]
    want = text()
    if cmd == "build":
        DOC.write_text(want)
        print(f"wrote {DOC.relative_to(ROOT)}")
        return 0
    ok = DOC.exists() and DOC.read_text() == want
    print("feed list current" if ok else "docs/FEEDS.md is stale: run python -m snapshot.feedlist build")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
