"""Publish results: one guarded step for every results update (author's decisions 1 Nov 2026,
guarded flip, and 5 Nov 2026, one process for every update; schedule item publish-results-workflow).

Used the same way for the 2 Jan 2027 switch, each provisional and final quarterly report, the
annual report and the 2028 closing re-run. It builds the public pages (README.md, results.md,
appendix.md and reports/) from config/landing_layout.yaml and the evaluations in the private
repository, then refuses unless:

  1. the author's approval for that report is recorded in review/approvals.yaml (Claude asks him
     with an option card once the private draft has rebuilt, and records the dated answer);
  2. no release-hold issue is open (R9, W1; author, 19 Nov 2026);
  3. no page still says PRACTICE RUN, except at the switch when the author chose to show the
     labelled practice run (practice_results_at_switch in config/landing_layout.yaml; 23 Dec 2026);
  4. every draft section on the pages is cleared by the author (config/landing_layout.yaml);
  5. the privacy scan finds nothing in any page.

A rehearsal (--rehearsal) builds the same pages from the simulated practice results, lists every
reason it would refuse, and publishes nothing; its pages go to the private repository only.

    python -m snapshot.publish run --report KEY --stage DIR [--rehearsal] [--open-holds N]
    python -m snapshot.publish apply --stage DIR --to PUBLIC_CHECKOUT
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import sys
from pathlib import Path

import yaml

from .util import _repo_root

APPROVALS = Path("review/approvals.yaml")
PUBLISHED = ("README.md", "results.md", "appendix.md", "reports", "figures", "LANDING_SOURCE.md")
PRIVATE_LINK = re.compile(r"\(\.\./exploratory/([^)\s]+)\)")


def approval(root: Path, report: str) -> dict | None:
    """The author's recorded approval for this report, or None."""
    f = root / APPROVALS
    if not f.exists():
        return None
    for a in (yaml.safe_load(f.read_text()) or {}).get("approvals", []) or []:
        if str(a.get("report")) == report and a.get("by") == "author" and a.get("approved"):
            return a
    return None


def reasons(root: Path, report: str, pages: dict[str, str], problems: list[str], open_holds: int,
            rehearsal: bool) -> list[str]:
    """Every reason the publish must not go ahead (empty list: it may)."""
    from . import privacy
    out: list[str] = []
    if not approval(root, report):
        out.append(f"no approval by the author recorded for '{report}' in {APPROVALS}")
    if open_holds:
        out.append(f"{open_holds} release-hold issue(s) open (publishing waits, R9 and W1)")
    latest = __import__("snapshot.golive", fromlist=["REPORTS"]).REPORTS.get("latest")
    if not rehearsal and report != "switch" and latest != report:
        out.append(f"the latest scored evaluation is '{latest}', not '{report}'")
    from .golive import LAYOUT, MARK, load_layout
    allowed = (report == "switch" and (root / LAYOUT).exists()
               and bool((load_layout(root) or {}).get("practice_results_at_switch")))
    if any(MARK in t for t in pages.values()) and not allowed:
        out.append("a page still shows the PRACTICE RUN")
    out += [p for p in problems if "practice run" not in p]
    for name, text in pages.items():
        out += [f"{name} line {line}: {kind}" for _, line, kind in privacy.scan_text(name, text)]
        # the same exploratory-figure check the Publish step's full scan makes, so a rehearsal
        # catches it too (the 24 Dec 2026 switch run stopped at the Publish step on a line the
        # build-time guard did not check)
        base = privacy._baseline()
        out += [f"{name} line {i}: exploratory figure (private until the report)"
                for i, line in privacy.exploratory_lines(name, text) if privacy._line_key(name, line) not in base]
    if rehearsal:
        out = [f"(rehearsal) {r}" for r in out]
    return out


def build(root: Path, stage: Path, simulate: bool) -> tuple[dict[str, str], list[str]]:
    """Build the pages into stage/; returns ({file name: text}, layout problems)."""
    from . import golive, reportpage
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    golive.SIMULATE = simulate
    golive.REPORTS.clear()
    explo = root / "exploratory"
    if (explo / "ai_attack_campaigns.csv").exists():
        golive.attack_log_chart(root)
    golive.REPORTS.update(reportpage.build(golive._practice_dir(root), stage, simulation=simulate,
                                           explo=explo.resolve() if explo.exists() else None))
    from .pages import SOURCE, source_path
    layout, readme = golive.load_layout(root), source_path(root).read_text()
    # keep the full landing text as the source for every later publish (created at the switch;
    # README.md becomes the shorter landing page; snapshot.pages, 24 Dec 2026)
    (stage / SOURCE).parent.mkdir(parents=True, exist_ok=True)
    (stage / SOURCE).write_text(readme)
    pages, problems = {}, []
    for pg, fname in golive.PAGES.items():
        text, pr = golive.compose(root, readme, layout, mirror=False, page=pg)
        text = _bring_figures(root, text, stage)
        pages[fname] = text
        problems += [p for p in pr if p not in problems]
        (stage / fname).write_text(text)
    for f in sorted((stage / "reports").glob("*.md")) if (stage / "reports").exists() else []:
        pages[f"reports/{f.name}"] = f.read_text()
    return pages, problems


def _bring_figures(root: Path, text: str, stage: Path) -> str:
    """A cleared section's pictures live in the private repository (../exploratory/...): copy each
    into stage/figures/ and point the page there, so the public page never links to private files."""
    def one(m):
        src = root / "exploratory" / m.group(1)
        dst = stage / "figures" / m.group(1).replace("/", "-")
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return f"(figures/{dst.name})"
    return PRIVATE_LINK.sub(one, text)


def reports_index(reports: Path) -> str:
    """An index of every published report page, grouped (author, 26 Dec 2026: "I don't want to lose
    them but I don't want them to be prominent on the landing page; perhaps an index of pilot run and
    quarterly runs"). Built from the files present, so a publish never drops an older report."""
    import re
    mains, news = {}, {}
    for f in sorted(reports.glob("*.md")):
        if f.name == "README.md":
            continue
        m = re.match(r"^(\d{4}Q\d)-(.+?)-news-(\d{4}-\d{2})\.md$", f.name)
        if m:
            news.setdefault(f"{m.group(1)}-{m.group(2)}", []).append(m.group(3))
            continue
        m = re.match(r"^(\d{4}Q\d)-(.+)\.md$", f.name)
        if m:
            first = f.read_text().split("\n", 1)[0]
            mains[f.stem] = (m.group(1), m.group(2), "PRACTICE RUN" in first or "dry-run" in m.group(2))
    groups = {"quarterly": [], "pilot": [], "practice": []}
    for key, (q, kind, practice) in mains.items():
        g = "practice" if practice else ("pilot" if q == "2026Q4" else "quarterly")
        groups[g].append(key)
    label = lambda k: k.replace("-", " ").replace("dry run", "dry run").replace("provisional", "provisional").strip()
    L = ["# Report index", "", "[Back to the latest results](../results.md) · [Back to the landing page](../README.md)", "",
         "Every report the study has published, newest first. Each report page has a PDF archive copy "
         "beside it, and its monthly news-feed pages (exploratory, never scored) are listed under it. "
         "Nothing is removed when a newer report is published.", ""]
    heads = [("quarterly", "Quarterly reports",
              "The scored reports, from the first confirmatory quarter (Q1 2027)."),
             ("pilot", "Pilot run (Q4 2026)",
              "The pilot quarter: a full rehearsal of the scored method on real data, published but not part of the confirmatory results."),
             ("practice", "Practice runs",
              "Built end to end from test collections before the study's first real report, to prove the process. Each page is labelled PRACTICE RUN; none is a result.")]
    for g, head, what in heads:
        L += [f"## {head}", "", what, ""]
        keys = sorted(groups[g], reverse=True)
        if not keys:
            L += ["None yet.", ""]
            continue
        for k in keys:
            pdf = f" ([PDF]({k}.pdf))" if (reports / f"{k}.pdf").exists() else ""
            months = sorted(news.get(k, []))
            feeds = ("; news-feed pages: " + ", ".join(f"[{mth}]({k}-news-{mth}.md)" for mth in months)) if months else ""
            L.append(f"- [{label(k)}]({k}.md){pdf}{feeds}")
        L.append("")
    return "\n".join(L)


def write_index(to: Path) -> bool:
    """Write reports/README.md in a checkout; True if it changed."""
    reports = to / "reports"
    if not reports.exists():
        return False
    want = reports_index(reports)
    path = reports / "README.md"
    if path.exists() and path.read_text() == want:
        return False
    path.write_text(want)
    return True


def apply(stage: Path, to: Path) -> list[str]:
    """Copy the staged pages into the public checkout; returns the paths written."""
    written = []
    for name in PUBLISHED:
        src = stage / name
        if not src.exists():
            continue
        dst = to / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
        written.append(name)
    write_index(to)                    # the report index covers old and new pages alike (26 Dec 2026)
    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="build the pages and check every guard")
    r.add_argument("--report", required=True, help="e.g. switch, 2026Q4-provisional, 2027Q1-provisional")
    r.add_argument("--stage", required=True, type=Path)
    r.add_argument("--rehearsal", action="store_true", help="simulated results; never publishes")
    r.add_argument("--open-holds", type=int, default=0, help="open release-hold issues (the workflow counts them)")
    ix = sub.add_parser("index", help="write or check reports/README.md, the report index")
    ix.add_argument("--check", action="store_true")
    p = sub.add_parser("apply", help="copy staged pages into the public checkout")
    p.add_argument("--stage", required=True, type=Path)
    p.add_argument("--to", required=True, type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "index":
        root = Path(__file__).resolve().parents[2]
        if a.check:
            ok = (root / "reports" / "README.md").exists() and (root / "reports" / "README.md").read_text() == reports_index(root / "reports")
            print("report index current" if ok else "reports/README.md is stale: run python -m snapshot.publish index")
            return 0 if ok else 1
        print("written" if write_index(root) else "unchanged")
        return 0
    if a.cmd == "apply":
        print("written: " + ", ".join(apply(a.stage, a.to)))
        return 0
    root = _repo_root()
    if not (root / "exploratory").exists():
        print("exploratory/ not linked: publishing needs the private evaluations"); return 1
    # the switch shows the labelled practice run when the author chose so (practice_results_at_switch,
    # 23 Dec 2026); the 24 Dec switch run built the pages without it, so the real build follows it too
    from .golive import load_layout
    practice = a.report == "switch" and bool((load_layout(root) or {}).get("practice_results_at_switch"))
    pages, problems = build(root, a.stage, simulate=a.rehearsal or practice)
    why = reasons(root, a.report, pages, problems, a.open_holds, a.rehearsal)
    ok = approval(root, a.report)
    lines = [f"# Publish results: {a.report} ({'rehearsal' if a.rehearsal else 'publish'}), "
             f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC", "",
             f"Approval: {('by the author ' + str(ok.get('approved'))) if ok else 'none recorded'}", "",
             f"Pages built: {len(pages)} ({', '.join(sorted(pages)[:6])}{' ...' if len(pages) > 6 else ''})", "",
             ("Would refuse:" if a.rehearsal else "Refused:") if why else "All guards pass.", ""]
    lines += [f"- {w}" for w in why]
    (a.stage / "PUBLISH_CHECK.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if a.rehearsal:
        return 0
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())
