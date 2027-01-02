"""The go-live draft of the landing page (author's request, 31 Oct 2026).

"A behind-the-scenes go-live page: a duplicate of what the README shows now, plus the draft of
everything that goes live with the report, worked on in the background between the author and
Claude." Kept in the private repository only (go-live/README.md), rebuilt by the Manual publish
workflow after the private data, never published before the author says so.

Since 1 Nov 2026 (author) it is a mirror built from one layout (config/landing_layout.yaml):
the public README's sections in page order, with the draft sections placed where they will go:
the results (simulated on the latest private practice evaluation until the pilot), the AI tool
sweeps (X25), the attack log and the news feed screens (X3; host names only, no titles or links).
FLIP_PREVIEW.md beside it is the dry run of the flip: the page as it would go public, after the
privacy scan, and the reasons it may not yet. The flip itself is the author's, on 1 Jan 2027.

  python -m snapshot.golive build --out DIR     (run inside a checkout where exploratory/ is linked)
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from .util import _repo_root

PUBLIC_BLOB = "https://github.com/pagagne/internet-security-snapshot/blob/main/"
PUBLIC_RAW = "https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/"
SWEEPS = "exploratory/ai_tool_sweeps"
FIGS = "exploratory/ai_tool_landscape"
FEED_CHARTS = "exploratory/feed_charts"
DECISIONS = ["logged", "second source", "already logged", "your judgement", "excluded"]
DEC_NAMES = {"logged": "new case", "second source": "second source", "already logged": "already logged",
             "your judgement": "author's judgement", "excluded": "excluded"}
DEC_COLOURS = {"logged": "#1D9E75", "second source": "#5DCAA5", "already logged": "#9FE1CB",
               "your judgement": "#EF9F27", "excluded": "#C8C8C8"}


def public_readme(text: str) -> str:
    """Point the README's relative pictures and links at the public repository."""
    text = re.sub(r'(src|srcset)="(?!https?:)([^"]+)"', lambda m: f'{m[1]}="{PUBLIC_RAW}{m[2]}"', text)
    text = re.sub(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", lambda m: f"]({PUBLIC_BLOB}{m[1]})", text)
    return text


def months(root: Path) -> list[str]:
    """Sorted months with a sorted feed screen (candidates and decisions present)."""
    out = []
    for f in sorted((root / "exploratory").glob("feed-screen-????-??-decisions.csv")):
        m = f.name[len("feed-screen-"):len("feed-screen-") + 7]
        if (root / f"exploratory/feed-screen-{m}-candidates.csv").exists():
            out.append(m)
    return out


def _norm_decision(d: str) -> str:
    """Accept underscore spellings (new_case, second_source, ...) found in the Nov 2026 file."""
    d = (d or "").strip().replace("_", " ")
    return "logged" if d == "new case" else d


def feed_counts(root: Path, month: str) -> tuple[collections.Counter, collections.Counter, int]:
    cands = list(csv.DictReader((root / f"exploratory/feed-screen-{month}-candidates.csv").open(encoding="utf-8")))
    dec = {int(r["n"]): _norm_decision(r["decision"]) for r in csv.DictReader((root / f"exploratory/feed-screen-{month}-decisions.csv").open(encoding="utf-8"))}
    hosts = collections.Counter((urlparse(c["link"]).hostname or "?").removeprefix("www.") for c in cands)
    return hosts, collections.Counter(dec.get(i, "") for i in range(len(cands))), len(cands)


def feed_charts(root: Path, month: str) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = root / FEED_CHARTS
    out.mkdir(parents=True, exist_ok=True)
    hosts, decs, n = feed_counts(root, month)
    top = hosts.most_common(10)[::-1]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), dpi=130, gridspec_kw={"width_ratios": [1.4, 1]})
    a1.barh([h for h, _ in top], [c for _, c in top], color="#7F77DD")
    for i, (_, c) in enumerate(top):
        a1.text(c, i, f" {c}", va="center", fontsize=8)
    a1.set_xlabel("Items found"); a1.set_title("Which sites the items came from (top 10, host names only)")
    vals = [decs.get(d, 0) for d in DECISIONS]
    a2.bar([DEC_NAMES[d].replace(" ", "\n", 1) for d in DECISIONS], vals, color=[DEC_COLOURS[d] for d in DECISIONS])
    for i, v in enumerate(vals):
        a2.text(i, v, f"{v}", ha="center", va="bottom", fontsize=9)
    a2.set_title("What happened to them"); a2.tick_params(axis="x", labelsize=8)
    for ax in (a1, a2):
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.suptitle(f"News feed screen, {month}: {n} items mentioning both AI and an attack")
    fig.tight_layout()
    name = f"feed-screen-{month}.png"
    fig.savefig(out / name); plt.close(fig)
    return [name]


ROLE_NAMES = {"agents_operated_intrusion": "AI agents ran the intrusion", "ai_assisted_operator": "AI helped a human attacker",
              "ai_generated_malware": "AI-written malware", "ai_enabled_fraud": "AI-enabled fraud or theft of AI use",
              "evaluation_escape": "AI under test reached real systems",
              "ai_system_attacked": "AI system attacked or misled (marked apart)"}
ROLE_COLOURS = {"agents_operated_intrusion": "#b85c1e", "ai_assisted_operator": "#e0a526", "ai_generated_malware": "#6a51a3",
                "ai_enabled_fraud": "#2a9d8f", "evaluation_escape": "#888780", "ai_system_attacked": "#B4B2A9"}


def attack_log_chart(root: Path) -> tuple[str, int, collections.Counter]:
    """X3 log: cases by the month reported and how AI was used (no victim names exist in the log)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .x3catalogue import counted
    rows = counted(list(csv.DictReader((root / "exploratory/ai_attack_campaigns.csv").open(encoding="utf-8"))))
    seen = sorted({r["date_reported"][:7] for r in rows if r["date_reported"]})
    ms, (y, m) = [], map(int, seen[0].split("-"))
    while f"{y}-{m:02d}" <= seen[-1]:                       # every month, so quiet months show as gaps
        ms.append(f"{y}-{m:02d}"); y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    roles = [k for k in ROLE_NAMES if any(r["ai_role"] == k for r in rows)]
    ev = collections.Counter(r["ai_evidence"] for r in rows)
    # Redraw only when the plotted data changed (26 Dec 2026: the handover test found that running the
    # checks rewrote this private chart, leaving a changed file to commit by accident). The data's
    # fingerprint is kept inside the PNG.
    import hashlib
    key = hashlib.sha256(json.dumps([ms, roles, [(r["ai_role"], r["date_reported"][:7]) for r in rows]],
                                    sort_keys=True).encode()).hexdigest()[:16]
    target = root / FEED_CHARTS / "attack-log.png"
    if target.exists():
        try:
            from PIL import Image
            if Image.open(target).info.get("Description") == f"data {key}":
                return "attack-log.png", len(rows), ev
        except Exception:  # noqa: BLE001
            pass
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=130)
    bottom = [0] * len(ms)
    for k in roles:
        v = [sum(r["ai_role"] == k and r["date_reported"][:7] == m for r in rows) for m in ms]
        ax.bar(ms, v, bottom=bottom, color=ROLE_COLOURS[k], label=ROLE_NAMES[k], width=.6)
        bottom = [b + x for b, x in zip(bottom, v)]
    ax.set_ylabel("Cases logged"); ax.set_xlabel("Month the case was reported")
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.set_title(f"Publicly reported attacks that used AI: {len(rows)} cases in the log, by how AI was used")
    ax.tick_params(axis="x", labelrotation=45, labelsize=8); ax.legend(frameon=False, fontsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    out = root / FEED_CHARTS
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "attack-log.png", metadata={"Description": f"data {key}"}); plt.close(fig)
    return "attack-log.png", len(rows), ev


def x25_figures(root: Path) -> tuple[str, list[str]]:
    files = sorted((root / SWEEPS).glob("*.csv"))
    if not files:
        return "", []
    d = files[-1].stem
    want = [f"{d}-1-ai-use.png", f"{d}-3-new-per-month.png", f"{d}-2-tool-types.png"]
    return d, [w for w in want if (root / FIGS / w).exists()]


LAYOUT = "config/landing_layout.yaml"
PRACTICE = None   # override in tests; default: runs/research beside the linked private exploratory/
SIMULATE = True   # False only when snapshot.publish builds a real report (author, 1 Nov 2026 guarded flip)


def _practice_dir(root: Path) -> Path:
    return Path(PRACTICE) if PRACTICE else (root / "exploratory").resolve().parent / "runs" / "research"


def load_layout(root: Path) -> dict:
    import yaml
    return yaml.safe_load((root / LAYOUT).read_text())


def readme_sections(readme: str) -> dict[str, str]:
    """README split by H2 heading; 'top' is everything before the first H2."""
    parts = re.split(r"^(?=## )", readme, flags=re.M)
    out = {"top": parts[0]}
    for p in parts[1:]:
        out[p.split("\n", 1)[0][3:].strip()] = p
    return out


def latest_practice(root: Path) -> tuple[str, dict] | tuple[None, None]:
    import json
    d = _practice_dir(root)
    runs = sorted(d.glob("*practice_eval/practice_eval.json")) if d.exists() else []
    return (runs[-1].parent.name, json.loads(runs[-1].read_text())) if runs else (None, None)


def _n(v, pct=False):
    if v is None:
        return "-"
    return f"{100 * v:.0f}%" if pct else (f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}")


RUN_REPORTS = "https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/"
# Draft introduction for the landing page (author, 1 Nov 2026: Claude drafts, reviewed on 6 Nov)
INTRO_DRAFT = [
    "## What this project is about",
    "",
    "The Internet Security Snapshot measures, every quarter through 2027, whether defenders are fixing "
    "internet-facing software flaws faster than attackers start exploiting them, and how AI is changing "
    "that race. It uses free public data only, on a plan registered in advance, so the results cannot be "
    "bent to fit a story.",
    "",
    "**How to read it.** The banner at the top shows whether each core data source answered today. The "
    "timeline under it shows where the study stands, and the line under that what happened last and what "
    "comes next. After this introduction, a dated timeline lays out each step from the first test runs to the "
    "first scored quarter. The mission follows, then the data and method the study uses, how its four tracks and "
    "the exploratory measures work, and the rings, which show how much of the data the study needs is "
    "already collected. The latest results have their own page, linked here, with every question explained "
    "and a scorecard; each quarter's provisional and final report is kept as its own page and PDF. "
    "A result is labelled Improving, Worsening, Rising or Falling only when the registered rule says so; a "
    "label is never proof of a cause, including AI.",
    "",
]
REPORTS: dict = {}    # filled by main() from snapshot.reportpage.build (report pages and charts)


def _latest(root: Path, simulate: bool = True):
    key, R = REPORTS.get("latest"), REPORTS.get("latest_R")
    if not key:
        run, R0 = latest_practice(root) if simulate else (None, None)
        if not R0:
            return None, None
        key, R = f"{R0['quarter']}-{R0.get('run', 'final')}", R0 | {"_source": run}
    return key, R


MARK = "PRACTICE RUN"   # label of practice pages (author, 23 Dec 2026: public if labelled correctly)
SIM_NOTE = ("> **PRACTICE RUN, not a result.** Built end to end from the study's full practice run of {q} ({src}), "
            "a quarter outside the registered study, collected before the quarter ended and with fix dates "
            "before the author's hand check. The real results start with the pilot report (Q4 2026, from "
            "1 Jan 2027) and the first scored quarter (Q1 2027, reported 1 Apr 2027).")


def RP_is_pilot(R: dict) -> bool:
    from .reportpage import is_pilot
    return is_pilot(R)


def results_section(root: Path, simulate: bool = True) -> list[str]:
    """Latest results on the landing page: one line and the scorecard, linking to the results page
    (author, 5 Nov 2026: the results get their own page; the landing page only points to it)."""
    L = ["## Latest results", ""]
    key, R = _latest(root, simulate)
    if not key:
        return L + ["The first results appear with the Q4 2026 pilot report on 1 January 2027.", ""]
    run = R.get("run", "final").replace("-", " ")
    L += [f"**Latest results: {R['quarter'][:4]} {R['quarter'][4:]} {run}**"
          + (" (PRACTICE RUN until the pilot report, 1 Jan 2027). " if simulate else
             " (pilot quarter: published to test the process, not scored; first scored quarter Q1 2027). "
             if RP_is_pilot(R) else ". ") +
          "Every question, explained, with the scorecard and charts, on the [results page](results.md).", ""]
    L += handcheck_progress(root, key)
    return L                      # the scorecard stays on the results page only (author, 6 Nov 2026)


PROGRESS = Path("exploratory/handcheck/progress.yaml")


def handcheck_progress(root: Path, key: str) -> list[str]:
    """'Hand check in progress: X of Y items done' under a provisional report (author, 23 Dec 2026:
    counts only, never the answers; updated daily from 4 Jan by the morning report)."""
    import yaml
    f = root / PROGRESS
    if not key.endswith("-provisional") or not f.exists():
        return []
    p = yaml.safe_load(f.read_text()) or {}
    if str(p.get("report")) != key or not p.get("total"):
        return []
    final = p.get("final_due", "the final report")
    return [f"**Hand check in progress:** {int(p.get('done', 0))} of {int(p['total'])} items done "
            f"(updated {p.get('updated', '')}). The results above are provisional; they are updated with "
            f"{final}, which opens with what changed.", ""]


PRINCIPLES_DRAFT = [
    "## How the study keeps itself honest: its working rules", "",
    "Six rules decide how every number on these pages is collected and reported. They were fixed "
    "before the first data came in, so that the results cannot be bent to fit a story.", "",
    "- **Free, open data only, and no guessing.** Every source is free to use and every tool runs on "
    "free services, so anyone can repeat the work without a budget. When a source is missing or late, "
    "the gap is shown as \"not available\"; nothing is estimated or filled in to make a chart look complete.",
    "- **Rates, not raw counts.** A count on its own can rise just because more is being watched. Each "
    "measure is therefore a share of something stated (for example, flaws exploited out of all flaws "
    "published that quarter), so quarters can be compared fairly.",
    "- **Frozen data, numbers anyone can rebuild.** On collection day an exact copy of each source is "
    "saved with a checksum, a digital fingerprint that shows if a file was later changed. One command "
    "rebuilds every published number from those copies, so any reader can check the arithmetic.",
    "- **Every question, every quarter.** The seven tracking questions were registered in advance. All "
    "seven are reported each quarter whether the answer is interesting, dull or unwelcome, so good news "
    "is not shown while bad news is quietly dropped.",
    "- **Watch, never touch.** The study does not scan anyone's computers, test or exploit any flaw, "
    "collect data about individual machines, or name the victims of attacks. It only reads what others "
    "have already published.",
    "- **Private by design.** Data a provider has not yet allowed us to publish, and personal details, "
    "never appear in the public repository or its run outputs. They are kept in a private backup, and an "
    "automatic scan on every change and every day checks that nothing slips through "
    "([`docs/OPERATIONS.md`](docs/OPERATIONS.md), \"Private by design\").", "",
    # a direct way to the deviations log from the landing page (author, 24 Dec 2026)
    "Every change to the registered plan since 20 October 2026 is dated and explained in the "
    "[deviations log](prereg/DEVIATIONS.md).", ""]

APPENDIX_LINE = ("**Appendix:** the key documents, every data source and the workflow schedule are on the "
                 "[appendix page](appendix.md).")


def results_page(root: Path, simulate: bool = True) -> str:
    """The results page (author, 5 Nov 2026): how to read it, what each question asks, the table
    the author approved, the scorecard and the questions grouped by theme, then the full report."""
    from . import reportpage as RP
    key, R = _latest(root, simulate)
    L = ["# Latest results", ""]
    if not key:
        return "\n".join(L + ["The first results appear with the Q4 2026 pilot report on 1 January 2027.", ""])
    # The full report and the index first, highlighted (author, 26 Dec 2026: it was buried at the bottom)
    L += ["> [!TIP]",
          f"> **Full report, with every chart and the method:** [{key}](reports/{key}.md) (PDF beside it).  ",
          "> **Earlier reports, the pilot run and the practice runs:** [report index](reports/README.md).", ""]
    pilot = RP.is_pilot(R) and not simulate
    L += ([SIM_NOTE.format(q=R["quarter"], src=R.get("_source", key)), ""] if simulate else
          [RP.PILOT_NOTE, ""] if pilot else []) + [
          "## How to read this page", "",
          "Each quarter the study answers seven questions, numbered T1 to T7, that were registered in "
          "advance. Each question is measured by one or two numbers; the table has one row per number.", ""]
    L += [f"- **{q} {name}.** {ask} {how}" for q, name, ask, how in RP.QUESTIONS] + [""]
    L += ["**The columns.**", "",
          "- **Question:** the question's number and what is measured.",
          "- **This quarter:** the measured value for the quarter. \"Not available\" means the data source has "
          "not given permission yet (Shadowserver, for T2 and T4).",
          "- **90% interval or range:** how uncertain the value is. A 90% interval means the true value is "
          "likely to lie between the two numbers; for the AI share it is the floor (an AI tool named) beside "
          "the headline (any AI tool or AI company named). A dash means none applies.",
          "- **Label:** the direction, given only when the registered rule calls it: Improving or Worsening "
          "for questions where better and worse are clear, Rising or Falling for the rest, otherwise No clear "
          "direction. A label needs two quarters moving the same way against the previous four, so the first "
          "labels can appear with the Q1 2027 report. A practice quarter and the Q4 2026 pilot get no label.", "",
          f"**Quarter:** {R['quarter']} ({R.get('run', 'final').replace('-', ' ')}) &nbsp;·&nbsp; **Full report:** "
          f"[{key}](reports/{key}.md) &nbsp;·&nbsp; **Label:** "
          + ("none in a practice quarter." if simulate else "none in the pilot quarter." if pilot else
             "as the registered rule gives it, per row below."), "",
          "| Question | This quarter | 90% interval or range | Label |", "|---|---|---|---|"]
    labels = R.get("labels") or {}
    L += [f"| {a} | {b} | {c} | {'simulation' if simulate else 'pilot: none' if pilot else labels.get(a.split()[0], 'No clear direction')} |"
          for a, b, c in RP.summary_rows(R)]
    # The two charts that tell the story at a glance, under the table (author, 17 Dec 2026)
    for f, title, text in ((f"{key}-T1-race-over-time.png", "The race over time",
                            "By each week before or after the fix: the share of flaws whose CVE was published (the "
                            "warning) and the share already attacked. The gap is the defenders' head start."),
                           (f"{key}-T3-speed-curve.png", "Speed of attack",
                            "The share of flaws already attacked by each day before or after the CVE was published; "
                            "earlier quarters in grey.")):
        if (root / "reports" / "charts" / f).exists():
            L += ["", f"## {title}", "", text, "", f"![{title}](reports/charts/{f})"]
    # one dark chart, a band per question with a bar for each quarter (author, 30 Dec 2026: the cards
    # were tried and dropped as redundant, "I like only this one")
    L += ["", "## Every question, quarter by quarter", "",
          "Each question in plain words, what its number measures and which way is good news, with a bar "
          "for each quarter and its value written on it; the bars take their label's colour once labels begin.",
          "", f"![Every question, quarter by quarter](reports/charts/{key}-scorecard.png)", "",
          "## The questions by theme", ""]
    for n, (title, qids, why) in enumerate(RP.GROUPS, 1):
        L += [f"### {title} ({', '.join(qids)})", "", why, "",
              f"![{title}](reports/charts/{key}-theme-{n}.png)", ""]
    return "\n".join(L)


def draft_section(root: Path, name: str) -> list[str]:
    L: list[str] = []
    if name == "results":
        return results_section(root, SIMULATE)
    if name == "results_page":                 # the results content on page 2 (author, 6 Nov 2026)
        return results_page(root, SIMULATE).split("\n")[2:]
    if name == "principles":
        return list(PRINCIPLES_DRAFT)
    if name == "timeline":
        return ["## Where the study stands", "",
                f'<picture><source media="(prefers-color-scheme: dark)" srcset="{RUN_REPORTS}landing/timeline-dark.png">'
                f'<img alt="Study timeline" src="{RUN_REPORTS}landing/timeline.png"></picture>', "",   # dark theme, 24 Dec 2026
                "*Drawn daily from the study calendar (docs/schedule/schedule.yaml): ticks are done, the dashed "
                "line is today.*", ""]
    if name == "news":
        return ["<picture>", f'  <source media="(prefers-color-scheme: dark)" srcset="{RUN_REPORTS}landing/news-dark.svg">',
                f'  <img alt="Latest and next milestone of the study, from its calendar" src="{RUN_REPORTS}landing/news-light.svg">',
                "</picture>", ""]
    if name == "intro":
        return list(INTRO_DRAFT)
    if name == "x25":
        date, figs = x25_figures(root)
        if figs:
            L += [f"## AI security tools on GitHub (X25), sweep of {date}", "",
                  "How many advertised security tools on GitHub use AI, on which kind of model, how fast they are "
                  "appearing, and what they say they do. Labels describe what a tool says it does, not who uses it or why. "
                  "Counts are of advertised projects, judged by what each says about itself; some may be renamed copies or malware lures posing as tools (checks for both are being added before the 2027 sweeps).", ""]
            L += [x for f in figs for x in (f"![{f}](../{FIGS}/{f})", "")]
    elif name == "attack_log" and (root / "exploratory/ai_attack_campaigns.csv").exists():
        fig, n, ev = attack_log_chart(root)
        L += ["## Attacks that used AI (X3 log)", "",
              "Publicly reported cases where a real attacker used AI against real systems, or an AI under "
              "test reached real systems, from organisations' own reports. No victim names are recorded. "
              "Evidence of AI use: " + ", ".join(f"{k} {v}" for k, v in sorted(ev.items())) + ".", "",
              f"![Attack log](../{FEED_CHARTS}/{fig})", "",
              # the author's own wording (6 Nov 2026), below the chart
              "**Where the cases come from.** Every case comes from a public report — from AI companies, "
              "security firms, or government agencies.", "",
              "The author finds cases four ways:", "",
              "- An automated sweep of about sixty news feeds (shown below), with each match reviewed by hand",
              "- Web searches in nine languages",
              "- Research done by Claude, then checked against the original report",
              "- Reports the author finds himself", "",
              "Each case is entered by hand with the same details: who reported it, a link to the report, what "
              "the AI did, how the attackers got in, and how strong the evidence of AI use is. Evidence ratings are:", "",
              "- Confirmed — backed by technical evidence",
              "- Assessed — the reporter's judgement (for example, based on the style of the code)",
              "- Not yet rated — waiting for a check against the original report", "",
              "The author checks a sample of the ratings each month.", "",
              "Cases confirmed by a second source are marked, and no case is counted twice. The log only shows "
              "attacks that have been made public, not every attack.", ""]
    elif name == "hf":
        figs = root / FIGS
        hf = sorted(figs.glob("hf-*-1-new-per-month.png")) if figs.exists() else []
        if hf:
            d = hf[-1].name[3:13]
            L += [f"## AI models on Hugging Face (X25), sweep of {d}", "",
                  "Security-related AI models and apps published on Hugging Face, and, apart from them, models "
                  "advertised as safety-removed (a floor, from their own names and tags), originals only, by month and "
                  "by the lab of the model modified. Nothing is downloaded or run; individuals' items are never named "
                  "by username. Counts are of advertised items, judged by their own names, tags and cards; some may "
                  "be copies or lures.", ""]
            L += [x for s in ("1-new-per-month", "3-safety-removed-per-month", "2-safety-removed-by-lab")
                  if (figs / f"hf-{d}-{s}.png").exists() for x in (f"![{s}](../{FIGS}/hf-{d}-{s}.png)", "")]
    elif name == "feed_screen":
        ms = months(root)
        if ms:
            L += ["## Monthly news feed screen (X3)", "",
                  "Each month about sixty security research, government and news feeds are read for items that "
                  "mention both AI and an attack; each is then sorted by hand. Shown by site host name only. "
                  "Items already screened, AI brands used as bait, and political content are set aside "
                  "automatically before sorting.", ""]
            for m in reversed(ms):
                hosts, decs, n = feed_counts(root, m)
                L += [f"![Feed screen {m}](../{FEED_CHARTS}/feed-screen-{m}.png)", "",
                      f"*{m}: {n} items from {len(hosts)} sites; " + ", ".join(
                          f"{DEC_NAMES[d]} {decs.get(d, 0)}" for d in DECISIONS) + ".*", ""]
            L += [feed_list_note(), ""]
    return L


def feed_list_note() -> str:
    """The 'About the feed list' note under the feed-screen charts (author, 23 Dec 2026).

    Counts come from config/feeds.yaml itself (feeds without a skip reason, plus the AI-lab pages
    checked by hand), so the note stays right when a feed is added or retired."""
    import yaml
    cfg = yaml.safe_load((Path(__file__).resolve().parents[2] / "config" / "feeds.yaml").read_text())
    feeds = [f for f in cfg.get("feeds", []) if not f.get("skip")]
    pages = cfg.get("hand_pages", []) or []
    n = lambda t: sum(1 for f in feeds if f.get("trust") == t)
    labs = n("ai_lab") + len(pages)
    words = lambda k, one, many: f"{k} {one if k == 1 else many}"
    return ("**About the feed list.** The screen reads " + str(len(feeds) + len(pages)) + " sources: "
            + words(n("primary_research"), "security-company research blog", "security-company research blogs") + ", "
            + words(n("government"), "government agency or national response team", "government agencies and national response teams") + ", "
            + words(labs, "frontier AI lab", "frontier AI labs")
            + (f" ({len(pages)} of them through threat-report pages checked by hand, as they publish no feed)" if pages else "") + ", "
            + words(n("database_leads_only"), "AI-incident database", "AI-incident databases") + ", and "
            + words(n("news_leads_only"), "news site", "news sites") + " used only as leads to the original report. "
            "Some are in other languages, including Russian and Japanese. The full list, with how each source was checked, "
            "is in [the feed list](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/FEEDS.md). "
            "The feeds are one of several routes into the attack log, alongside a fixed web search in nine languages, "
            "outside trackers and newsletters. Suggestions for new sources are welcome, through a GitHub issue or the "
            "project email; they are judged once a year, at the March review. Any source added is dated, and each "
            "route's start date is shown with the counts, so that growth from looking wider is not mistaken for more attacks."
            # source counts, not results: cleared with the feed-screen section (author, 23 Dec 2026;
            # flip approved with this note, 24 Dec 2026)
            " <!-- public-figure -->")


PAGES = {"landing": "README.md", "results": "results.md", "appendix": "appendix.md"}
PAGE_HEADS = {
    "results": ["# Latest results", "", "[Back to the landing page](README.md)", ""],
    "appendix": ["# Appendix: documents, data sources and workflows", "",
                 "[Back to the landing page](README.md) · [Results page](results.md)", ""]}


def compose(root: Path, readme: str, layout: dict, mirror: bool = True,
            page: str = "landing") -> tuple[str, list[str]]:
    """One page in layout order (pages: landing, results, appendix; author, 6 Nov 2026).
    mirror=True: every section, drafts badged (the private mirror). mirror=False: what the page
    would be after the flip. Returns (text, problems)."""
    secs, problems, L = readme_sections(readme), [], []
    if page in PAGE_HEADS:
        head = list(PAGE_HEADS[page])
        if page in ("results", "appendix"):     # the date under the title (author, 24 Dec 2026; snapshot.docdates)
            import datetime as _dt
            from .docdates import NY, fmt
            head[1:1] = ["", f"*Updated {fmt(_dt.datetime.now(NY).date())}*"]
        L.append("\n".join(head))
    for s in layout["sections"]:
        if s.get("page", "landing") != page:
            continue
        if "readme" in s:
            body = secs.get(s["readme"])
            if body is None:
                problems.append(f"README section missing: {s['readme']}")
                continue
            L.append(public_readme(body).rstrip() + "\n")
        else:
            part = draft_section(root, s["draft"])
            if not part:
                continue
            if s.get("bare"):                    # a section without a heading (the news line)
                if not mirror and not s.get("cleared"):
                    problems.append(f"draft section not cleared by the author: {s['draft']}")
                badge = ([f"<sub>🟧 DRAFT (`{s['draft']}`): goes live at the flip</sub>", ""]
                         if mirror and s.get("status") == "draft" else [])
                L.append("\n".join(part + badge).rstrip() + "\n")
                continue
            if mirror and s.get("status") == "draft":
                ok = s.get("wording_approved")
                part.insert(2, f"> 🟧 **DRAFT section** (`{s['draft']}`): private, goes live at the flip"
                               + (f"; wording and layout approved by the author {ok}" if ok else "")
                               + ("" if s.get("cleared") else "; figures not yet cleared by the author") + ".")
                part.insert(3, "")
            if not mirror and not s.get("cleared"):
                problems.append(f"draft section not cleared by the author: {s['draft']}")
            L.append("\n".join(part).rstrip() + "\n")
    if page in ("landing", "results"):
        L.append(APPENDIX_LINE + "\n")
    listed = {s["readme"] for s in layout["sections"] if "readme" in s}
    problems += [f"README section not in the layout (it would be missing from this page): {k}"
                 for k in secs if k not in listed]          # guard added 5 Nov 2026 (author's sync question)
    return "\n".join(L), problems


def flip_check(root: Path, readme: str, layout: dict, page: str = "landing") -> tuple[str, list[str]]:
    """Dry run of the flip: the page as it would go public, and every reason it may not yet
    (problems checked across all three pages)."""
    from . import privacy
    text, problems = "", []
    for pg, fname in PAGES.items():
        t, pr = compose(root, readme, layout, mirror=False, page=pg)
        problems += [p for p in pr if p not in problems]
        problems += [f"{fname} line {line}: {kind}" for _, line, kind in privacy.scan_text(fname, t)]
        if MARK in t and not layout.get("practice_results_at_switch") and not any("practice run" in p for p in problems):
            problems.append("results still show the practice run (needs the pilot report, or the author's "
                            "practice_results_at_switch in config/landing_layout.yaml)")
        if pg == page:
            text = t
    return text, problems


def build_text(root: Path, readme: str, which: str = "landing") -> str:
    layout = load_layout(root)
    page, problems = compose(root, readme, layout, mirror=True, page=which)
    _, flip = flip_check(root, readme, layout)
    flipped = layout.get("flipped")
    if flipped:
        intro = ("> **Private mirror** (author's decisions, 31 Oct and 1 Nov 2026). The landing page went live "
                 f"on {flipped} (early flip). This mirror shows the {which} page as built from the current "
                 "settings: the public sections as they are today, with any draft sections in place and badged. "
                 "Tweak it here; changes reach the real page through the guarded Publish results workflow. "
                 "Order and status: `config/landing_layout.yaml`. Rebuilt by the Manual publish workflow; do "
                 "not edit here.")
        status = "Publishing check today"
    else:
        intro = ("> **Private mirror** (author's decisions, 31 Oct and 1 Nov 2026). This is the landing page as it "
                 f"will look after the flip on {layout.get('flip_date')}: the public sections exactly as they are "
                 "today, with the draft sections in place and badged. Tweak it here; the flip makes it the real "
                 "page through a guarded workflow. Order and status: `config/landing_layout.yaml`. Rebuilt by the "
                 "Manual publish workflow; do not edit here.")
        status = "Practice flip today"
    head = [f"# Go-live mirror of the {which} page (private)", "", intro, "",
            f"**{status}:** {'ready' if not flip else 'not ready, ' + str(len(flip)) + ' reason(s):'}", ""]
    head += [f"- {p}" for p in flip + problems] + ["", "---", ""]
    return "\n".join(head) + "\n" + page


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build"])
    ap.add_argument("--out", required=True, type=Path, help="folder for README.md (go-live/ in the private repository)")
    a = ap.parse_args(argv)
    root = _repo_root()
    if not (root / "exploratory").exists():
        print("exploratory/ not linked: the go-live draft needs the private data"); return 1
    for m in months(root):
        feed_charts(root, m)
    a.out.mkdir(parents=True, exist_ok=True)
    from .pages import source_path
    readme = source_path(root).read_text()        # the landing source after the flip (24 Dec 2026)
    from . import reportpage
    REPORTS.clear()
    if (root / "exploratory/ai_attack_campaigns.csv").exists():
        attack_log_chart(root)                   # the report's Part 2 uses it
    REPORTS.update(reportpage.build(_practice_dir(root), a.out, simulation=True,
                                    explo=(root / "exploratory").resolve()))   # every run, end to end
    for pg, fname in PAGES.items():           # three pages (author, 6 Nov 2026)
        (a.out / fname).write_text(build_text(root, readme, pg))
    preview, _ = flip_check(root, readme, load_layout(root))
    (a.out / "FLIP_PREVIEW.md").write_text("<!-- What the public README would be after the flip (dry run). -->\n" + preview)
    print(f"go-live draft written to {a.out}/README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
