"""Report pages, question charts and the study timeline (author's decisions, 1 Nov 2026).

The landing page carries status and charts; the findings live in separate report pages, one per
run: a provisional and a final page each quarter (the provisional page stays, frozen, with a
link to the final), the pilot, and the annual report. Each report is a page in the repository;
a PDF archive copy with a citation link follows before the pilot. Every chart on the landing
page links to its section of the latest report, one chart per registered question (T1-T7), and
a timeline strip shows where the study stands.

Every test run goes through the whole chain (author, 1 Nov 2026): evaluation result -> charts
and tables -> report page -> landing mirror. Until the pilot the input is the private practice
evaluation and every page is marked PRACTICE RUN (SIMULATION until 23 Dec 2026). Drafts are built in the private repository
(go-live/) and never published before the flip.

    python -m snapshot.reportpage build --results DIR --out DIR
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

QUESTIONS = [
    ("T1", "The race", "Are defenders closing exposed flaws faster than attackers exploit them?",
     "Median days from the fix to the first attack, for every flaw first added to CISA's exploited list in the quarter. Larger is better for defenders."),
    ("T2", "Exposure half-life", "How fast do vulnerable systems disappear after a patch?",
     "Median days until half the exposed systems are gone. Needs Shadowserver's exposure data (from Shadowserver's own internet scans; the study does not scan)."),
    ("T3", "Speed of attack", "How fast are newly disclosed flaws exploited?",
     "Median days from publication to the first attack, and the share attacked on or before publication."),
    ("T4", "Old flaws", "Do attackers keep using flaws over a year old?",
     "Share of attacks seen by honeypots that target flaws over 12 months old. Needs Shadowserver's honeypot data."),
    ("T5", "Discovery pressure", "Is the number of published flaws rising?",
     "Published CVE records in the quarter against the same quarter in earlier years (rejected records excluded)."),
    ("T6", "Breaches", "Are breaches and ransomware rising?",
     "Ransomware leak-site postings (totals only) and SEC cyber-incident filings per 1,000 companies."),
    ("T7", "AI's share", "How often are AI tools credited with finding flaws?",
     "Share of the quarter's CVE records whose credits mention an AI tool or AI lab, with a floor and ceiling."),
]
GROUPS = [   # "At a glance" themes (author, 1 Nov 2026): plain heading, why it matters, its questions
    ("The race and the speed of attack", ["T1", "T3"],
     "Whether defenders get fixes out before attackers strike, and how quickly newly published flaws are "
     "attacked. A longer gap from fix to attack is good news for defenders; a shorter gap from publication "
     "to attack means less time to patch."),
    ("How long flaws stay exposed", ["T2", "T4"],
     "How fast vulnerable systems disappear from the internet after a fix, and how much attack traffic still "
     "targets flaws over a year old. Both need Shadowserver's data (permission granted; read by hand until its access key arrives)."),
    ("How many flaws and breaches", ["T5", "T6"],
     "The pressure on defenders: how many new flaws are published compared with the same quarter in earlier "
     "years, and how many ransomware postings and company breach filings appear."),
    ("AI's role", ["T7"],
     "How often the people credited with finding a flaw mention an AI tool or AI lab: a floor (the tool is "
     "named in a clear role), a headline and a ceiling, since credits rarely say how a flaw was found."),
]
ACCENT, GRAY, LIGHT = "#1D9E75", "#B4B2A9", "#D3D1C7"


def _series_lines(t: dict | None, what: str) -> list[str]:
    """Seasonally adjusted series line for T6 (a) and T7 (Section 9; author, 19 Dec 2026)."""
    t = t or {}
    if not t or t.get("error"):
        return [f"Seasonally adjusted {what}: not computed ({t.get('error', 'no result')}).", ""]
    q = list((t.get("quarters") or {}).items())
    last = f"{q[-1][0]} {q[-1][1]:,.4g}" if q else "-"
    return [f"Seasonally adjusted {what}: {last}; baseline {t.get('baseline_median')}; ratio "
            f"{t.get('ratio_to_baseline')}; breaks flagged: {', '.join(t.get('changepoints') or []) or 'none'}.", ""]


def _t5_lines(R: dict) -> list[str]:
    """T5 as scored (decision item 25, option 1): adjusted level, baseline, breaks, sentence."""
    t = (R.get("I5") or {}).get("t5") or {}
    if not t or t.get("error"):
        return [f"Seasonally adjusted level: not computed ({t.get('error', 'no result')}).", ""]
    q = list((t.get("quarters") or {}).items())
    last = f"{q[-1][0]} {q[-1][1]:,.0f}" if q else "-"
    L = [f"Seasonally adjusted level (the scored form): {last}; baseline (median of the four quarters "
         f"before) {t.get('baseline_median') or 0:,.0f}; ratio {t.get('ratio_to_baseline')}. "
         f"Breaks flagged (first month of each new level): {', '.join(t.get('changepoints') or []) or 'none'}.", ""]
    if t.get("sentence"):
        L += [t["sentence"], ""]
    return L


def load_results(d: Path) -> list[tuple[str, dict]]:
    """Every evaluation result under d, newest per quarter and run kept: [(key, R)] sorted."""
    best: dict[str, tuple[str, dict]] = {}
    found = sorted(d.glob("*practice_eval/practice_eval.json")) if d.exists() else []
    ev = d.parent / "evaluations"                 # evaluations made by the Quarterly pull (1 Nov 2026)
    found += sorted(ev.glob("*/evaluation.json")) if ev.exists() else []
    for f in sorted(found, key=lambda p: p.parent.name):
        R = json.loads(f.read_text())
        key = f"{R['quarter']}-{R.get('run', 'final')}"
        best[key] = (f.parent.name, R | {"_dir": str(f.parent)})   # later folders (newer runs) win
    order = lambda k: (k.rsplit("-", 1)[0], 0 if k.endswith("-provisional") else 1)   # provisional, then final
    return [(k, best[k][1] | {"_source": best[k][0]}) for k in sorted(best, key=order)]


def _ax(figsize=(6.4, 3.2)):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=figsize, dpi=130)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    return plt, fig, ax


def _point_range(plt, ax, labels, vals, los, his, unit):
    xs = range(len(labels))
    for x, v, lo, hi in zip(xs, vals, los, his):
        if lo is not None and hi is not None:
            ax.plot([x, x], [lo, hi], color=LIGHT, lw=8, solid_capstyle="round", zorder=1)
        ax.plot([x], [v], "o", color=ACCENT, ms=9, zorder=2)
        ax.annotate(f"{v:g}{unit}", (x, v), xytext=(10, -4), textcoords="offset points", fontsize=9)
    ax.set_xticks(list(xs), labels)
    ax.set_xlim(-0.6, max(len(labels) - 0.4, 1.4))
    ax.set_ylim(bottom=0)


def _draw(qid: str, series: list[tuple[str, dict]], plt, ax) -> bool:
    """Draw one question across every available quarter on ax. Returns False if not available."""
    labels = [k.split("-")[0] for k, _ in series]
    R = series[-1][1]
    ok = True
    if qid == "T1":
        vals = [r["I3"]["median_days_fix_to_exploit"] for _, r in series]
        ci = [r["I3"].get("ci90") or [None, None] for _, r in series]
        _point_range(plt, ax, labels, vals, [c[0] for c in ci], [c[1] for c in ci], " d")
        ax.set_ylabel("Days, fix to first attack")
        ax.set_title("T1 The race: median days from fix to first attack", loc="left", fontsize=10)
    elif qid == "T3":
        vals = [r["I2"]["median_days_t0_to_exploit"] for _, r in series]
        ci = [r["I2"].get("ci90") or [None, None] for _, r in series]
        _point_range(plt, ax, labels, vals, [c[0] for c in ci], [c[1] for c in ci], " d")
        ax.set_ylabel("Days, publication to first attack")
        share = R["I2"].get("share_exploited_on_or_before_t0")
        ax.set_title(f"T3 Speed of attack: median days (attacked on or before publication: {share:.0%})", loc="left", fontsize=10)
    elif qid == "T5":
        yrs = R["I5"]["published_by_year"]
        ys, vs = [str(y) for y in yrs], list(yrs.values())
        ax.bar(ys, vs, color=[LIGHT] * (len(vs) - 1) + [ACCENT], width=.6)
        for x, v in enumerate(vs):
            ax.text(x, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
        q = R["quarter"][-2:]
        ax.set_ylabel(f"Published CVE records in {q}")
        ax.set_title(f"T5 Discovery pressure: {q} of each year ({R['I5'].get('yoy_growth_pct'):+g}% on last year)", loc="left", fontsize=10)
    elif qid == "T6":
        rw = R.get("I7a_ransomware_postings") or {}
        if rw:
            ax.bar(list(rw), list(rw.values()), color=ACCENT, width=.6)
            for x, v in enumerate(rw.values()):
                ax.text(x, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
            ax.set_ylabel("Ransomware postings (totals)")
        sec = (R.get("I7b_sec_8k_item105") or {}).get("per_1000")
        ax.set_title("T6 Breaches: ransomware postings by month"
                     + (f"; SEC filings {sec:.2f} per 1,000 companies" if sec is not None else ""), loc="left", fontsize=10)
        ok = bool(rw)
    elif qid == "T7":
        i8 = R["I8"]
        # Floor and headline only (author, 15 Dec 2026: any mention of an AI company counts in the
        # headline, so the ceiling equals it and is not shown)
        names = ["Floor: AI tool named", "Headline: AI tool or AI company"]
        vals = [i8.get("floor_pct", 0), i8.get("hand_pct", 0)]
        ax.bar(names, vals, color=[LIGHT, ACCENT], width=.5)
        for x, v in enumerate(vals):
            ax.text(x, v, f"{v:.1f}%", ha="center", va="bottom", fontsize=9)
        ax.set_ylabel("% of the quarter's CVE records")
        ax.set_title(f"T7 AI's share: credits mentioning AI ({i8.get('cves', 0):,} records)", loc="left", fontsize=10)
    else:                                   # T2, T4: waiting on a source
        ok = False
        ax.axis("off")
        why = R.get("not_computable", {}).get({"T2": "I1", "T4": "I4"}[qid], "not available")
        name = {q[0]: q[1] for q in QUESTIONS}[qid]
        ax.text(0.5, 0.6, f"{qid} {name}", ha="center", fontsize=12, color="#5F5E5A", transform=ax.transAxes)
        ax.text(0.5, 0.38, "Not available yet: " + why.split("(")[0].strip(), ha="center", fontsize=9,
                color="#888780", transform=ax.transAxes, wrap=True)
    if qid in ("T5", "T6") and ok:
        from matplotlib.ticker import FuncFormatter
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    return ok


def _finish(plt, fig, path: Path, simulation: bool) -> None:
    if simulation:
        fig.text(0.99, 0.02, "PRACTICE RUN", ha="right", fontsize=8, color="#BA7517", weight="bold")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def chart(qid: str, series: list[tuple[str, dict]], path: Path, simulation: bool) -> bool:
    """One chart per question across every available quarter (kept for the full report)."""
    plt, fig, ax = _ax()
    ok = _draw(qid, series, plt, ax)
    _finish(plt, fig, path, simulation)
    return ok


def theme_panels(key: str, series: list[tuple[str, dict]], out: Path, simulation: bool) -> list[str]:
    """The questions grouped by theme, one picture per theme with its questions side by side
    (author, 5 Nov 2026: replaces seven separate charts on the results page). Returns file names."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = []
    for n, (title, qids, _) in enumerate(GROUPS, 1):
        fig, axes = plt.subplots(1, len(qids), figsize=(6.4 * len(qids), 3.4), dpi=110, squeeze=False)
        for ax, q in zip(axes[0], qids):
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            _draw(q, series, plt, ax)
        fig.suptitle(title, x=0.01, ha="left", fontsize=12, color="#2C2C2A")
        name = f"{key}-theme-{n}.png"
        _finish(plt, fig, out / name, simulation)
        names.append(name)
    return names


LABEL_COLOURS = {"Improving": "#C0DD97", "Worsening": "#F5C4B3", "Rising": "#FAC775", "Falling": "#B5D4F4",
                 "No clear direction": "#F1EFE8", "simulation": "#F1EFE8", "": "#FFFFFF"}


# Plain words for the scorecard (author, 24 Dec 2026: the first version was "too abstract").
# Key: the start of a summary_rows label. Value: (plain question, what the number is, which way is
# good news), from the registered plan's "Better means" column (prereg/PREREGISTRATION.md, Section 2):
# T1, T2, T3 and T6 are directional (Improving/Worsening); T4, T5 and T7 descriptive (Rising/Falling).
SCORE_TEXT = {
    "T1 The race": ("Are fixes beating attacks?",
                    "Median days from a flaw's fix to the first attack on it", "Higher is better for defenders"),
    "T2 Exposure": ("How fast do vulnerable systems disappear?",
                    "Days until half the exposed systems are fixed (needs Shadowserver's exposure data)", "Lower is better for defenders"),
    "T3 Median days": ("How fast are new flaws attacked?",
                       "Median days from a flaw's publication to the first attack", "Higher is better for defenders"),
    "T3 Share": ("How many are attacked before anyone can patch?",
                 "Share of attacked flaws hit on or before the day they were published", "Lower is better for defenders"),
    "T4 Share": ("Do attackers keep using old flaws?",
                 "Share of attacks aimed at flaws over a year old (needs Shadowserver honeypots)", "A trend only: Rising or Falling"),
    "T5 Published": ("Are more flaws being found?",
                     "Change in published CVE records against the same quarter a year earlier", "A trend only: Rising or Falling"),
    "T6 Ransomware": ("Is ransomware rising?",
                      "Victim postings on ransomware leak sites in the quarter (totals only)", "Lower is better"),
    "T6 SEC": ("Are companies reporting more cyber incidents?",
               "Cyber-incident filings to the SEC per 1,000 listed companies", "Lower is better"),
    "T7 Share": ("How often is AI credited with finding flaws?",
                 "Share of new CVE records whose credits name an AI tool or AI lab", "A trend only: Rising or Falling"),
}


def score_text(row: str) -> tuple[str, str, str]:
    for k, v in SCORE_TEXT.items():
        if row.startswith(k):
            return v
    return (row[3:], "", "")


def scorecard(series: list[tuple[str, dict]], path: Path, simulation: bool,
              labels: dict | None = None) -> None:
    """Every question at a glance: one row per measure with the question in plain words, what the
    number measures and which way is good news; one column per quarter, each cell the quarter's
    value, coloured by its label (author, 5 Nov 2026; plain words 24 Dec 2026). In a practice
    quarter every cell is gray: no labels are given."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    cols = [k.split("-")[0] for k, _ in series]
    colname = lambda c: f"{c[4:]} {c[:4]}" if len(c) == 6 else c          # 2026Q4 -> Q4 2026
    rows = [r[0] for r in summary_rows(series[-1][1])]
    vals = {k: {a: b for a, b, _ in summary_rows(R)} for k, R in series}
    w_id, w_text, w_dir, w_col, h = 0.55, 6.3, 2.35, 1.35, 0.78
    W = w_id + w_text + w_dir + w_col * len(cols) + 0.3
    H = h * len(rows) + 1.75
    fig = plt.figure(figsize=(W, H), dpi=130)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.set_xlim(0, W); ax.set_ylim(0, H)
    ink, mute, rule = "#2C2C2A", "#5F5E5A", "#D3D1C7"
    y0 = H - 0.75
    ax.text(0.15, H - 0.32, "Every question at a glance", fontsize=12, color=ink, weight="bold")
    ax.text(w_id, y0, "The question, and what the number measures", fontsize=8.5, color=mute, weight="bold")
    ax.text(w_id + w_text, y0, "Which way is good news", fontsize=8.5, color=mute, weight="bold")
    for j, c in enumerate(cols):
        ax.text(w_id + w_text + w_dir + w_col * j + w_col / 2, y0, colname(c), fontsize=8.5, color=mute,
                ha="center", weight="bold")
    prev = None
    for i, r in enumerate(rows):
        y = y0 - 0.12 - h * (i + 1)
        q, what, way = score_text(r)
        qid = r[:2]
        if qid != prev:
            ax.plot([0.1, W - 0.1], [y + h, y + h], color=rule, lw=0.6)
            ax.text(0.15, y + h - 0.2, qid, fontsize=9, color=mute, weight="bold", va="top")
        prev = qid
        ax.text(w_id, y + h - 0.2, q, fontsize=9.5, color=ink, weight="bold", va="top")
        ax.text(w_id, y + h - 0.47, what, fontsize=8, color=mute, va="top")
        good = way.startswith(("Higher", "Lower"))
        ax.text(w_id + w_text, y + h - 0.2, way, fontsize=8, va="top", color="#3B6D11" if good else mute)
        for j, (k, _) in enumerate(series):
            lab = (labels or {}).get((k, r), "simulation" if simulation else "")
            x = w_id + w_text + w_dir + w_col * j
            ax.add_patch(Rectangle((x + 0.06, y + 0.12), w_col - 0.12, h - 0.24,
                                   facecolor=LABEL_COLOURS.get(lab, "#FFFFFF"), edgecolor=rule, lw=0.6))
            v = vals[k].get(r, "-")
            ax.text(x + w_col / 2, y + h / 2, v, fontsize=7.5 if v == "not available" else 9.5,
                    ha="center", va="center", color=mute if v == "not available" else ink)
    ax.plot([0.1, W - 0.1], [y0 - 0.12 - h * len(rows), y0 - 0.12 - h * len(rows)], color=rule, lw=0.6)
    ax.text(0.15, 0.55, "Gray cells: practice quarter, no labels given." if simulation else
            "Cell colour is the quarter's label under the registered rules.", fontsize=7.5, color=mute)
    ax.text(0.15, 0.27, "Labels once scoring starts: green Improving, coral Worsening (T1, T2, T3, T6); "
            "amber Rising, blue Falling (T4, T5, T7); light gray No clear direction.", fontsize=7.5, color=mute)
    if simulation:
        ax.text(W - 0.15, H - 0.32, "PRACTICE RUN", fontsize=9, color="#BA7517", ha="right", weight="bold")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def _num(v: str) -> float | None:
    """'2,941' -> 2941.0, '23%' -> 23.0, 'not available' -> None."""
    try:
        return float(str(v).replace(",", "").replace("%", "").strip())
    except ValueError:
        return None


def _change_words(prev: str | None, now: str) -> str:
    """Neutral words for the change since the previous quarter: never 'better' or 'worse', which
    only the registered label may say (author, 30 Dec 2026)."""
    a, b = (_num(prev) if prev is not None else None), _num(now)
    if b is None:
        return ""
    if a is None:
        return "First quarter with a value"
    if a == b:
        return f"Same as last quarter ({prev})"
    return f"{'Up' if b > a else 'Down'} from {prev} last quarter"


def scorecard_cards(series: list[tuple[str, dict]], path: Path, simulation: bool,
                    labels: dict | None = None, dark: bool = False) -> None:
    """Every question at a glance, as cards (author, 30 Dec 2026: "can we make that more engaging";
    option 1, "yes"): one tile per measure, two across so it reads on a phone, with the question as
    the headline, this quarter's number large, the change since last quarter in neutral words, a
    small trend line, and the label pill once labels begin (gray PRACTICE in a practice quarter).
    The full table (scorecard) stays below it on the page."""
    import textwrap
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    rows = [r[0] for r in summary_rows(series[-1][1])]
    vals = [{a: b for a, b, _ in summary_rows(R)} for _, R in series]
    key_now = series[-1][0]
    bg, card, edge, ink, mute, spark, accent = (
        ("#0D1117", "#161B22", "#30363D", "#FFFFFF", "#C9D1D9", "#8B949E", "#4ADEAA") if dark else
        ("white", "#FAF9F5", "#D3D1C7", "#2C2C2A", "#5F5E5A", "#888780", ACCENT))
    ncol, cw, ch, gap = 2, 3.55, 2.45, 0.18
    nrow = (len(rows) + 1 + ncol - 1) // ncol          # one more tile: how to read the cards
    W = ncol * cw + (ncol + 1) * gap
    H = nrow * ch + (nrow + 1) * gap + 1.05
    fig = plt.figure(figsize=(W, H), dpi=150)
    fig.patch.set_facecolor(bg)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_facecolor(bg)
    ax.set_xlim(0, W); ax.set_ylim(0, H)
    ax.text(gap, H - 0.38, "Every question at a glance", fontsize=13, color=ink, weight="bold", va="center")
    if simulation:
        ax.text(W - gap, H - 0.38, "PRACTICE RUN", fontsize=9, color="#E3A33B" if dark else "#BA7517",
                ha="right", va="center", weight="bold")
    for i, r in enumerate(rows):
        cx = gap + (i % ncol) * (cw + gap)
        cy = H - 0.75 - gap - (i // ncol + 1) * ch - (i // ncol) * gap
        ax.add_patch(FancyBboxPatch((cx, cy), cw, ch, boxstyle="round,pad=0,rounding_size=0.12",
                                    facecolor=card, edgecolor=edge, lw=0.8))
        q, what, way = score_text(r)
        ax.text(cx + 0.18, cy + ch - 0.2, r[:2], fontsize=8, color=mute, weight="bold", va="top")
        lab = (labels or {}).get((key_now, r), "simulation" if simulation else "")
        if lab and lab != "simulation":
            ax.text(cx + cw - 0.18, cy + ch - 0.2, lab, fontsize=7.5, ha="right", va="top", color="#2C2C2A",
                    bbox=dict(boxstyle="round,pad=0.25", fc=LABEL_COLOURS.get(lab, "#F1EFE8"), ec="none"))
        ax.text(cx + 0.18, cy + ch - 0.45, "\n".join(textwrap.wrap(q, 34)), fontsize=10.5, color=ink,
                weight="bold", va="top", linespacing=1.15)
        now = vals[-1].get(r, "-")
        prev = vals[-2].get(r) if len(vals) > 1 else None
        unit = "days" if what.lower().startswith(("median days", "days")) else ""
        if _num(now) is None:
            ax.text(cx + 0.18, cy + 1.12, "Not available yet", fontsize=13, color=mute, weight="bold", va="center")
        else:
            t = ax.text(cx + 0.18, cy + 1.12, now, fontsize=24, color=accent, weight="bold", va="center")
            if unit:
                fig.canvas.draw()
                bb = t.get_window_extent().transformed(ax.transData.inverted())
                ax.text(bb.x1 + 0.08, cy + 1.02, unit, fontsize=10, color=mute, va="center")
        ax.text(cx + 0.18, cy + 0.72, "\n".join(textwrap.wrap(what, 56)[:2]), fontsize=7, color=mute,
                va="top", linespacing=1.25)
        ax.text(cx + 0.18, cy + 0.14, _change_words(prev, now) or way, fontsize=8, color=ink, va="bottom",
                weight="bold")
        pts = [_num(v.get(r, "")) for v in vals]
        xs = [j for j, p in enumerate(pts) if p is not None]
        if len(xs) >= 2:
            ys = [pts[j] for j in xs]
            lo, hi = min(ys), max(ys)
            sx0, sx1, sy0, sy1 = cx + cw - 1.2, cx + cw - 0.25, cy + 0.9, cy + 1.35
            px = [sx0 + (sx1 - sx0) * j / (len(pts) - 1) for j in xs]
            py = [(sy0 + sy1) / 2 if hi == lo else sy0 + (sy1 - sy0) * (y - lo) / (hi - lo) for y in ys]
            ax.plot(px, py, color=spark, lw=1.6, solid_capstyle="round")
            ax.plot(px[-1:], py[-1:], "o", ms=4.5, color=accent)
    i = len(rows)                                   # the last tile explains how to read the others
    cx = gap + (i % ncol) * (cw + gap)
    cy = H - 0.75 - gap - (i // ncol + 1) * ch - (i // ncol) * gap
    ax.add_patch(FancyBboxPatch((cx, cy), cw, ch, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor=bg, edgecolor=edge, lw=0.8, ls="--"))
    ax.text(cx + 0.18, cy + ch - 0.2, "How to read the cards", fontsize=10.5, color=ink, weight="bold", va="top")
    for k, line in enumerate(["Big number: this quarter's value.",
                              "Small line: every quarter so far; the dot is this one.",
                              "Bottom line: the change since last quarter,",
                              "described in plain words, never judged.",
                              "A label (Improving, Worsening, Rising, Falling)",
                              "appears only when the registered rule gives one:",
                              "two quarters moving the same way."]):
        ax.text(cx + 0.18, cy + ch - 0.62 - 0.24 * k, line, fontsize=7.8, color=mute, va="top")
    ax.text(gap, 0.3, ("Practice quarter: no labels, and the change since last quarter is described, never judged."
                       if simulation else "Labels follow the registered rule (two quarters in the same direction)."),
            fontsize=7.5, color=mute)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=bg)
    plt.close(fig)


def timeline(milestones: list[tuple[dt.date, str]], today: dt.date, path: Path, dark: bool = False) -> None:
    """The study's running timeline with a 'you are here' marker (from docs/schedule/schedule.yaml).
    Drawn narrow with large type so it reads on a phone (author, 24 Dec 2026: "more mobile
    friendly. it's hard to see"): 6.4 by 3.4 inches, labels on two rows, alternating above and
    below the line."""
    import matplotlib.dates as md
    plt, fig, ax = _ax((6.4, 3.4))
    # dark theme (author, 24 Dec 2026): bold near-white text, bright mint and coral, hollow rings
    bg, ink, ink2, track, acc, today_c, ring = (
        ("#0D1117", "#FFFFFF", "#E6EDF3", "#3D444D", "#4ADEAA", "#FF9A7A", "#E6EDF3") if dark else
        ("white", "#2C2C2A", "#444441", LIGHT, ACCENT, "#D85A30", GRAY))
    if dark:
        fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    weight = "bold" if dark else "normal"
    start, end = dt.date(2026, 11, 15), dt.date(2028, 4, 20)
    ax.plot([start, end], [0, 0], color=track, lw=9, solid_capstyle="round")
    ax.plot([start, min(today, end)], [0, 0], color=acc, lw=9, solid_capstyle="round")
    ax.axvline(today, color=today_c, lw=1.6, ls="--", zorder=2)
    for i, (d, text) in enumerate(m for m in milestones if start <= m[0] <= end):
        past = d <= today
        ax.plot([d], [0], "o", ms=10, color=acc if past else bg, mec=acc if past else ring, mew=2, zorder=3)
        y = 0.55 if i % 2 else -0.55                # two rows, alternating, so neighbours never collide
        ax.annotate(("✓ " if past else "") + text, (d, 0), xytext=(d, y), fontsize=10.5, ha="center",
                    va="bottom" if y > 0 else "top", color=ink if past else ink2, linespacing=1.1, weight=weight,
                    arrowprops=dict(arrowstyle="-", color=track, lw=1), zorder=4,
                    bbox=dict(facecolor=bg, edgecolor="none", pad=1.5))   # labels over the today line
    ax.text(today, 1.55, f"you are here, {today:%d %b %Y}", color=today_c, fontsize=11, ha="left",
            weight="bold")
    ax.set_xlim(start - dt.timedelta(days=12), end + dt.timedelta(days=12))
    ax.set_ylim(-1.75, 1.85); ax.set_yticks([])
    ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
    ax.xaxis.set_major_locator(md.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(md.DateFormatter("%b %Y")); ax.tick_params(axis="x", labelsize=10, length=0, labelcolor=ink2)
    for lab in ax.get_xticklabels():
        lab.set_fontweight(weight)
    ax.set_title("Where the study stands", loc="left", fontsize=13, weight="bold", color=ink)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


TIMELINE_POINTS = [   # short labels for the strip; dates come from the schedule (two lines each, for phones; 24 Dec 2026)
    ("dry-run-full", "Full\ndry run"), ("pull-provisional@2027-01-01", "Pilot\nreport"),
    ("pull-provisional@2027-04-01", "Q1 2027\nfirst scored"), ("pull-provisional@2027-07-01", "Q2\n2027"),
    ("pull-provisional@2027-10-01", "Q3\n2027"), ("pull-provisional@2028-01-01", "Q4\n2027"),
    ("annual-review@2028-03-15", "Annual\nreport"), ("closing-rerun", "Closing\nre-run"),
]   # the core freeze (29 Dec) sits too close to the pilot to label; the news line names it


def schedule_points() -> list[tuple[dt.date, str]]:
    from . import schedule as S
    occ = S.expand(S.load())
    by_uid = {o["uid"]: o["date"] for o in occ}
    by_id: dict[str, list] = {}
    for o in occ:
        by_id.setdefault(o["id"], []).append(o["date"])
    out = []
    for ref, label in TIMELINE_POINTS:
        d = by_uid.get(ref) or (by_id.get(ref) or [None])[0]
        if d:
            out.append((d, label))
    return sorted(out)


NEWS_THEMES = {"light": {"text": "#1f2328", "muted": "#59636e", "accent": "#1D9E75"},
               "dark": {"text": "#e6edf3", "muted": "#9198a1", "accent": "#5DCAA5"}}


def news(today: dt.date) -> tuple[str, str]:
    """Latest and next milestone from the study calendar (author, 1 Nov 2026: a one-line status
    under the banner, written automatically; plain headlines from 6 Nov 2026)."""
    from . import schedule as S
    rows = S.news_events(S.expand(S.load()), S.load_milestones())
    last = [r for r in rows if r[0] <= today][-1:] or [(None, "")]
    nxt = [r for r in rows if r[0] > today][:1] or [(None, "")]
    f = lambda r: f"{r[0].day} {r[0]:%b %Y} · {r[1]}" if r[0] else "-"   # date first (6 Nov 2026)
    return f(last[0]), f(nxt[0])


def news_svg(today: dt.date, theme: str) -> str:
    from xml.sax.saxutils import escape
    c = NEWS_THEMES[theme]
    last, nxt = news(today)
    cut = lambda s: s if len(s) <= 110 else s[:107] + "..."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="780" height="46" viewBox="0 0 780 46" '
            f'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" '
            f'aria-label="Latest: {escape(last)}. Next: {escape(nxt)}">'
            f'<text x="0" y="17" font-size="12" fill="{c["text"]}"><tspan font-weight="600" fill="{c["accent"]}">Latest </tspan>'
            f'{escape(cut(last))}</text>'
            f'<text x="0" y="38" font-size="12" fill="{c["muted"]}"><tspan font-weight="600">Next </tspan>{escape(cut(nxt))}</text>'
            "</svg>\n")


# Countdown to the next study run (author's request, 17 Nov 2026): the dry runs, the pilot run
# and the quarterly pulls, in days only. Drawn daily with the banner, so the count moves once a day.
COUNTDOWN_IDS = ("dry-run", "dry-run-full", "pull-provisional", "pull-final")


def _run_label(rid: str, d: dt.date) -> str:
    if rid == "dry-run":
        return "Dry run 1 of the quarterly pull"
    if rid == "dry-run-full":
        return "Dry run 2, with all available sources"
    q_end = d.replace(day=1) - dt.timedelta(days=1) if rid == "pull-provisional" else \
        (d.replace(day=1) - dt.timedelta(days=1)).replace(day=1) - dt.timedelta(days=1)
    q = f"Q{(q_end.month - 1) // 3 + 1} {q_end.year}"
    pilot = q == "Q4 2026"
    if rid == "pull-provisional":
        return f"Pilot run: {q} quarterly pull" if pilot else f"{q} quarterly pull"
    return f"Pilot run: {q} final pull" if pilot else f"{q} final pull"


def next_run(today: dt.date) -> tuple[dt.date, str] | None:
    from . import schedule as S
    runs = sorted((o["date"], o["id"]) for o in S.expand(S.load())
                  if o["id"] in COUNTDOWN_IDS and o["date"] >= today)
    return (runs[0][0], _run_label(runs[0][1], runs[0][0])) if runs else None


COLLECTION_TIME = "about an hour and a half"   # the full dry run of 15 Dec 2026 took 12:01-13:32 UTC


def _et(d: dt.date, hhmm: str) -> str:
    """'1:00 am ET' for a UTC time on a date."""
    from zoneinfo import ZoneInfo
    h, m = (int(x) for x in hhmm.split(":"))
    t = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=dt.timezone.utc).astimezone(ZoneInfo("America/New_York"))
    return f"{t:%I:%M}".lstrip("0") + (" am" if t.hour < 12 else " pm") + " ET"


def run_cycle(today: dt.date) -> dict | None:
    """The quarter's run in progress on `today`, from the provisional pull to the final report
    (author, 26 Dec 2026: show the span of a run and its progress). None between runs."""
    from . import schedule as S
    occ = [o for o in S.expand(S.load()) if o.get("date")]
    pulls = sorted(o["date"] for o in occ if o["id"] == "pull-provisional")
    start = max((d for d in pulls if d <= today), default=None)
    if start is None:
        return None
    after = lambda ident: min((o for o in occ if o["id"] == ident and o["date"] > start), key=lambda o: o["date"], default=None)
    prov, hc, fin_pull, fin = after("approve-provisional"), after("hand-check-window"), after("pull-final"), after("approve-final")
    if not (prov and hc and fin_pull and fin) or today > fin["date"]:
        return None
    hc_end = hc["date"] + dt.timedelta(days=int(hc.get("days", 1)) - 1)
    label = _run_label("pull-provisional", start)
    steps = [("Collection", start, start), ("Provisional report", prov["date"], prov["date"]),
             ("Hand check", hc["date"], hc_end), ("Final pull", fin_pull["date"], fin_pull["date"]),
             ("Final report", fin["date"], fin["date"])]
    total = (fin["date"] - start).days
    return {"label": label.replace(" quarterly pull", ""), "start": start, "end": fin["date"], "steps": steps,
            "day": (today - start).days + 1, "days": total + 1,
            "pct": round(100 * (today - start).days / total) if total else 100,
            "current": max(k for k, st in enumerate(steps) if st[1] <= today)}


def progress_svg(today: dt.date, theme: str, cyc: dict) -> str:
    """A run in progress: five steps from collection to the final report, the current one marked,
    and how far through the run today is (drawn once a day)."""
    from xml.sax.saxutils import escape
    c = NEWS_THEMES[theme]
    line = "#d0d7de" if theme == "light" else "#3d444d"
    n, x0, w = len(cyc["steps"]), 8, 744
    gap = w / (n - 1)
    head = f'{cyc["label"]} in progress · day {cyc["day"]} of {cyc["days"]} · {cyc["pct"]}% of the way to the final report'
    cur = cyc["current"]
    if cur == 0:
        head += " · collecting today"
    out = [f'<text x="0" y="16" font-size="14" fill="{c["text"]}"><tspan font-weight="600" fill="{c["accent"]}">{escape(head)}</tspan></text>',
           f'<rect x="{x0}" y="31" width="{w}" height="4" rx="2" fill="{line}"/>',
           f'<rect x="{x0}" y="31" width="{gap * cur + (gap * 0.5 if cur < n - 1 else 0):.1f}" height="4" rx="2" fill="{c["accent"]}"/>']
    for k, (name, a, b) in enumerate(cyc["steps"]):
        x = x0 + gap * k
        done = k < cur or (k == cur and today > b)
        fill = c["accent"] if k <= cur else line
        r = 7 if k == cur else 5
        out.append(f'<circle cx="{x:.1f}" cy="33" r="{r}" fill="{fill}"/>')
        if k == cur and not done:
            out.append(f'<circle cx="{x:.1f}" cy="33" r="10" fill="none" stroke="{c["accent"]}" stroke-width="1.5"/>')
        when = f"{a.day} {a:%b}" if a == b else f"{a.day}-{b.day} {b:%b}" if a.month == b.month else f"{a.day} {a:%b}-{b.day} {b:%b}"
        anchor = "start" if k == 0 else "end" if k == n - 1 else "middle"
        wt = ' font-weight="600"' if k == cur else ""
        ink = c["text"] if k <= cur else c["muted"]
        out.append(f'<text x="{x:.1f}" y="58" font-size="12" text-anchor="{anchor}" fill="{ink}"{wt}>{escape(name)}</text>'
                   f'<text x="{x:.1f}" y="74" font-size="11" text-anchor="{anchor}" fill="{c["muted"]}">{escape(when)}</text>')
    aria = head + ". Steps: " + "; ".join(f"{nm} {a:%d %b}" for nm, a, _ in cyc["steps"])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="780" height="82" viewBox="-10 0 780 82" '
            f'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" aria-label="{escape(aria)}">'
            + "".join(out) + "</svg>\n")


def countdown_svg(today: dt.date, theme: str) -> str:
    """Before a run: how long until it starts, when it starts, how long collection takes and how long
    the whole run lasts. During a run (provisional pull to final report): the progress picture."""
    from xml.sax.saxutils import escape
    cyc = run_cycle(today)
    if cyc:
        return progress_svg(today, theme, cyc)
    c = NEWS_THEMES[theme]
    nr = next_run(today)
    sub = ""
    if not nr:
        head, when = "The study's scheduled runs are complete", ""
    else:
        d, label = nr
        n = (d - today).days
        head = "today" if n == 0 else "tomorrow" if n == 1 else f"in {n} days"
        when = f"{label} · {d:%a} {d.day} {d:%b %Y}, starts 06:00 UTC ({_et(d, '06:00')})"
        nxt = run_cycle(d)
        sub = (f"Collection takes {COLLECTION_TIME}; the run continues through the hand check to the final report on "
               f"{nxt['end']:%a} {nxt['end'].day} {nxt['end']:%b %Y}." if nxt and nxt["start"] == d
               else f"Collection takes {COLLECTION_TIME}.")
    aria = f"Next study run {head}: {when}. {sub}" if when else head
    h = 52 if sub else 34
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="780" height="{h}" viewBox="0 0 780 {h}" '
            f'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" '
            f'aria-label="{escape(aria)}">'
            f'<text x="0" y="22" font-size="14" fill="{c["text"]}">'
            f'<tspan font-weight="600" fill="{c["accent"]}">Next study run {escape(head)}</tspan>'
            f'<tspan fill="{c["muted"]}">{" · " + escape(when) if when else ""}</tspan></text>'
            + (f'<text x="0" y="42" font-size="12" fill="{c["muted"]}">{escape(sub)}</text>' if sub else "")
            + "</svg>\n")


def daily(out: Path, today: dt.date | None = None) -> None:
    """Drawn every day by the Source status run: the timeline strip, the news line and the
    countdown to the next study run."""
    today = today or dt.date.today()
    timeline(schedule_points(), today, out / "timeline.png")
    timeline(schedule_points(), today, out / "timeline-dark.png", dark=True)   # dark theme (24 Dec 2026)
    for theme in NEWS_THEMES:
        (out / f"news-{theme}.svg").write_text(news_svg(today, theme))
        (out / f"countdown-{theme}.svg").write_text(countdown_svg(today, theme))


def _n(v, pct=False):
    if v is None:
        return "-"
    return f"{100 * v:.0f}%" if pct else (f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}")


def summary_rows(R: dict) -> list[tuple[str, str, str]]:
    i3, i2, i8, nc = R["I3"], R["I2"], R["I8"], R.get("not_computable", {})
    ci = lambda c, pct=False: "{} to {}".format(*[_n(x, pct) for x in (c or [None, None])])
    rows = [("T1 The race: median days from fix to first attack", _n(i3.get("median_days_fix_to_exploit")), ci(i3.get("ci90"))),
            ("T2 Exposure half-life", "not available" if "I1" in nc else "-", "-"),
            ("T3 Median days from publication to first attack", _n(i2.get("median_days_t0_to_exploit")), ci(i2.get("ci90"))),
            ("T3 Share attacked on or before publication", _n(i2.get("share_exploited_on_or_before_t0"), True), ci(i2.get("share_ci90"), True)),
            ("T4 Share of attacks on flaws over a year old", "not available" if "I4" in nc else "-", "-"),
            ("T5 Published CVE records, growth on the same quarter last year", f"{_n(R['I5'].get('yoy_growth_pct'))}%", "-")]
    if R.get("I7a_ransomware_postings"):
        rows.append(("T6 Ransomware postings in the quarter", _n(sum(R["I7a_ransomware_postings"].values())), "-"))
    if (R.get("I7b_sec_cyber") or {}).get("per_1000") is not None:      # T6(b) since 22 Dec 2026 (decision 2)
        c = R["I7b_sec_cyber"]
        rows.append(("T6 SEC cyber-incident filings per 1,000 companies (Items 1.05, 8.01, 7.01, filtered)",
                     f"{c['per_1000']:.2f}", f"Item 1.05 alone: {c['by_item']['1.05']} filings"))
    elif (R.get("I7b_sec_8k_item105") or {}).get("per_1000") is not None:
        rows.append(("T6 SEC cyber-incident filings per 1,000 companies", f"{R['I7b_sec_8k_item105']['per_1000']:.2f}", "-"))
    rows.append(("T7 Share of CVE records crediting AI (headline)", f"{i8.get('hand_pct', 0):.1f}%",
                 f"floor {i8.get('floor_pct', 0):.1f}% (AI tool named)"))   # no ceiling (author, 15 Dec 2026)
    return rows


def report_md(key: str, R: dict, series: list[tuple[str, dict]], simulation: bool, final_key: str | None,
              extra: list[str] | None = None) -> str:
    q, run = R["quarter"], R.get("run", "final")
    title = f"# Internet Security Snapshot: {q} report ({run})" + (" — PRACTICE RUN" if simulation else "")
    L = [title, ""]
    if simulation:
        L += ["> **PRACTICE RUN, not a result.** Built end to end from the study's full practice run "
              f"({R.get('_source')}) of a quarter outside the registered study, collected before the quarter "
              "ended and with fix dates before the author's hand check, to test the whole flow and the report's "
              "design. Real reports start with the pilot (1 Jan 2027) and the first scored quarter (1 Apr 2027).", ""]
    if run == "provisional":
        L += ["> **Provisional.** Published within two days of the quarter's end, before the hand check. "
              + (f"The final report: [{final_key}]({final_key}.md)." if final_key else
                 "The final report follows one month later; this page then stays as it is, with a link to it."), ""]
    if R.get("_what_changed"):
        L += R["_what_changed"]
    L += [f"PDF archive copy: [{key}.pdf]({key}.pdf)" + (" (simulation; not for citation)" if simulation else ""), "",
          "## How the three parts fit together", "",
          f"![Three separate streams](charts/{key}-flow.png)", "",
          "The report has three parts that are kept apart and never combined in the scores (author's rule, 31 Oct 2026). "
          "**Part 1, the core data,** is scored: public records of flaws, attacks, fixes and breaches answer the seven "
          "registered questions (T1-T7) and alone decide the labels. **Part 2, the news feeds,** is exploratory: each "
          "month about sixty feeds are read for reports of attacks that used AI, sorted by hand into the AI attack log "
          "(X3). **Part 3, the tool and model sweeps,** is exploratory: each month GitHub is searched for "
          "security tools and Hugging Face for security-related AI models, counted by how they use AI, what they do "
          "and whether safety training was removed (X25). Parts 2 and 3 give context beside the scores and meet "
          "Part 1 only in the discussion, never in a label.", "",
          "## Part 1. Core data: the seven scored questions", "",
          "### At a glance", "",
          "Labels (Improving, Worsening, Rising, Falling or No clear direction) are given from Q1 2027 by the "
          "registered rule, each with its companion check. " + ("None in a practice quarter." if simulation else ""), ""]
    rows = summary_rows(R)
    for head, qids, why in GROUPS:
        L += [f"#### {head}", "", why, ""]
        L += [f"- **{a}:** {b}" + (f" (90% interval or range: {c})" if c != "-" else "")
              for a, b, c in rows if a.split()[0] in qids]
        L.append("")
    L += ["<sub>All figures in one table:</sub>", "", "| <sub>Question</sub> | <sub>This quarter</sub> | "
          "<sub>90% interval or range</sub> | <sub>Label</sub> |", "|---|---|---|---|"]
    L += [f"| <sub>{a}</sub> | <sub>{b}</sub> | <sub>{c}</sub> | <sub>{'simulation' if simulation else 'see section'}</sub> |"
          for a, b, c in rows]
    L.append("")
    for qid, name, ask, how in QUESTIONS:
        main = (R.get("_detail") or {}).get(f"{qid}_main")
        L += [f"### {qid}. {name}", "", f"*{ask}*", "", how, ""] + (main or [f"![{qid}](charts/{key}-{qid}.png)", ""])
        if qid in ("T3", "T6"):
            L += (R.get("_detail") or {}).get(qid, [])
        if qid == "T1":
            if R.get("_race_curve"):
                L += race_curve_md(key, R["_race_curve"])
            b = R["I3"].get("bounds") or {}
            L += [f"- Flaws counted: {R['I3'].get('n')}; with both dates: {R['I3'].get('n_measured')}",
                  f"- Share attacked before any fix existed (exploratory X10): {_n(R['I3'].get('zero_day_share_x10'), True)}",
                  f"- Fix date known only as a range: {b.get('n_fix_date_bounded', '-')} flaws; attack evidence before the "
                  f"KEV listing: {b.get('n_exploit_before_kev', '-')} flaws. Using that earlier evidence, the median is at "
                  f"most {_n(b.get('median_days_high'))} days and the zero-day share runs from "
                  f"{_n(b.get('zero_day_share_low'), True)} to {_n(b.get('zero_day_share_high'), True)}.", ""]
        if qid == "T6":
            L += _series_lines(R.get("T6_ransomware_adjusted"), "ransomware posts per quarter")
        if qid == "T7":
            ta = (R.get("I8") or {}).get("t7_adjusted") or {}
            if ta.get("error"):
                L += _series_lines(ta, "AI-credited share")
            else:
                for nm in ("floor", "headline"):
                    L += _series_lines(ta.get(nm), f"AI-credited share, {nm} (percent)")
            L += R.get("_ai_panel") or []
        if qid == "T5":
            cc = R.get("I5_count_check") or {}
            L += ["Count check against NVD (flagged above 5%): " + "; ".join(
                f"{r['year']} {('%+.1f%%' % (100 * r['diff'])) if r.get('diff') is not None else 'no answer'}" for r in cc.get("rows", []))
                + (". Flagged: " + ", ".join(map(str, cc["flags"])) if cc.get("flags") else ". Nothing flagged."), "",
                  ""] + _t5_lines(R)
    L += ["### Data and checks", "", f"- Flaws first added to CISA KEV in the quarter: {R.get('kev_added_in_quarter')}",
          f"- Fix dates ({R.get('fix_inputs', 'frozen bundle')}): " + ", ".join(
              f"{k} {v}" for k, v in (R.get("prefill_sources") or {}).items()),
          f"- Still an assumed fix date (the hand check replaces these): {R.get('prefill_assumed')}",
          "- Whole calendar years of published records: " + ", ".join(
              f"{y} {v:,}" for y, v in (R.get("I5_calendar_years") or {}).items()), "",
          ""] + (R.get("_detail") or {}).get("data", []) + ["### Not available yet", ""] + [f"- {k}: {v}" for k, v in (R.get("not_computable") or {}).items()]
    from .credits import block_md
    L += [""] + (extra or []) + ["", block_md().rstrip(), "", "## About this report", "",
          f"Run: {q}, {run}. Source: {R.get('_source')}. Method: the pre-registration (OSF DOI 10.17605/OSF.IO/3XT82) "
          "and docs/EVALUATION_FLOW.md. This page is frozen once published; corrections are added as dated notes.", ""]
    return "\n".join(L)


# --- "AI in attacks" panel beside T7 (freeze item 24, author, 22 Dec 2026) -----------------------
def ai_attacks_panel(R: dict, explo: Path | None) -> list[str]:
    """Context beside I8, never labelled: the quarter's X3 cases (all; confirmed only), how many got
    in through a known flaw, corroborated cases listed beside (never counted), links to X25 and X12."""
    import pandas as pd
    L = ["#### AI in attacks this quarter (context, never labelled)", ""]
    log = (explo / "ai_attack_campaigns.csv") if explo else None
    if not log or not log.exists():
        return L + ["The AI attack log (X3) is not available to this build.", ""]
    d = pd.read_csv(log, dtype=str).fillna("")
    months = set(_quarter_months(R["quarter"]))
    d = d[d["date_reported"].str[:7].isin(months)]
    grade = d["source_grade"] if "source_grade" in d else pd.Series("primary", index=d.index)
    victim = (d["ai_victim"].str.lower() == "yes") if "ai_victim" in d else pd.Series(False, index=d.index)
    escape = d["ai_role"] == "evaluation_escape" if "ai_role" in d else pd.Series(False, index=d.index)
    prim = d[(grade != "corroborated") & ~victim & ~escape]
    corr, vict, esc = d[grade == "corroborated"], d[victim & (grade != "corroborated")], d[escape & (grade != "corroborated")]
    conf = int((prim["ai_evidence"].str.lower() == "confirmed").sum())
    known = int((prim["way_in"] == "known_flaw").sum())
    L += [f"- Publicly reported attacks that used AI, reported this quarter (X3): {len(prim)}; confirmed by "
          f"technical evidence: {conf}; got in through a known flaw: {known}.",
          f"- Listed beside, not counted (no primary report, confirmed by two independent outlets): {len(corr)}.",
          f"- AI systems attacked or misled (prompt injection, AI as the victim; freeze item N3), marked apart: {len(vict)}; "
          f"AI under test that reached real systems (evaluation escapes), logged beside: {len(esc)}.",
          "- A lower bound: only attacks someone made public, from organisations' own reports.",
          "- The supply side: the AI attack-tool sweep (X25) and the curve of capable open-weight models (X12) "
          "are in Part 3 and the exploratory measures page.", ""]
    return L


# --- "What changed since the provisional report" (freeze item 26, author, 22 Dec 2026) -----------
CAUSES = ("late data", "a source revised its own data", "the hand check changed a judgment",
          "a correction of our own error", "not yet explained")


def _metrics(R: dict) -> list[tuple[str, float | None, list | None, int | None]]:
    """(measure, value, 90% interval or None, case count or None) for each headline figure."""
    i3, i2, i8 = R.get("I3") or {}, R.get("I2") or {}, R.get("I8") or {}
    rw = R.get("I7a_ransomware_postings") or {}
    sec = R.get("I7b_sec_cyber") or {}
    return [("T1 median days from fix to first attack", i3.get("median_days_fix_to_exploit"), i3.get("ci90"), i3.get("n_measured")),
            ("T3 median days from publication to first attack", i2.get("median_days_t0_to_exploit"), i2.get("ci90"), i2.get("n")),
            ("T3 share attacked on or before publication", i2.get("share_exploited_on_or_before_t0"), i2.get("share_ci90"), i2.get("n")),
            ("T5 growth in published CVE records (%)", (R.get("I5") or {}).get("yoy_growth_pct"), None, None),
            ("T6 ransomware postings", float(sum(rw.values())) if rw else None, None, None),
            ("T6 SEC cyber-incident filings", sec.get("filings"), None, sec.get("filings")),
            ("T7 share crediting AI, headline (%)", i8.get("hand_pct"), None, i8.get("hand")),
            ("T7 share crediting AI, floor (%)", i8.get("floor_pct"), None, i8.get("floor"))]


def what_changed(prov: dict, final: dict, causes: dict | None = None) -> list[dict]:
    """One row per measure. Big when a label changes, the figure moves by more than the larger of 20%
    and half its uncertainty width, or the case count moves by more than 20% or crosses 10."""
    causes, rows = causes or {}, []
    pl, fl = prov.get("labels") or {}, final.get("labels") or {}
    for (name, a, ci, na), (_, b, _ci2, nb) in zip(_metrics(prov), _metrics(final)):
        why = []
        q = name.split()[0]
        if pl.get(q) != fl.get(q) and (pl.get(q) or fl.get(q)):
            why.append("label changed")
        if a is not None and b is not None:
            width = abs(ci[1] - ci[0]) if ci and None not in ci[:2] else 0.0
            if abs(b - a) > max(0.2 * abs(a), 0.5 * width) and not (a == 0 and b == 0):
                why.append("figure moved")
        if na is not None and nb is not None and (abs(nb - na) > 0.2 * max(na, 1) or (na < 10) != (nb < 10)):
            why.append("case count moved")
        big = bool(why)
        rows.append({"measure": name, "provisional": a, "final": b, "big": big, "why": ", ".join(why),
                     "cause": (causes.get(name) or "not yet explained") if big else "-"})
    return rows


def what_changed_md(rows: list[dict]) -> list[str]:
    L = ["## What changed since the provisional report", "",
         "One row per measure, even when nothing changed. A change is big when a label changes, a figure moves by "
         "more than 20% (or half its uncertainty range, whichever is larger), or the number of cases moves by more "
         "than 20% or crosses the minimum of 10. Causes: " + "; ".join(CAUSES) + ". The provisional report stays "
         "published as it was.", "",
         "| Measure | Provisional | Final | Big change? | Cause |", "|---|---|---|---|---|"]
    L += [f"| {r['measure']} | {_n(r['provisional'])} | {_n(r['final'])} | "
          f"{('yes: ' + r['why']) if r['big'] else 'no'} | {r['cause']} |" for r in rows]
    return L + [""]


# --- The race over time (author, 15 Dec 2026: "This is good and becomes standard in all reports") --
RACE_WEEKS = list(range(-4, 14))
UNVERIFIED = ("assumed", "CNA disclosure date")


def race_curve_data(events, quarter_end) -> dict | None:
    """Weekly cumulative shares, relative to each flaw's fix date, for flaws first listed in the
    quarter whose CVE was published in the twelve months before the quarter's end: share published
    and share attacked by each week, plus an illustration with every still-unverified fix date
    (pre-fill 'assumed' or 'CNA disclosure date', not yet hand-checked) moved 10 days earlier.
    The illustration is never a result; it shows how much the picture rests on those dates."""
    import pandas as pd
    e = events.copy()
    for c in ("t0", "t_patch", "t_exploit"):
        e[c] = pd.to_datetime(e[c], errors="coerce")
    qe = pd.Timestamp(quarter_end)
    e = e[e["t0"].notna() & e["t_patch"].notna() & e["t_exploit"].notna()
          & (e["t0"] > qe - pd.Timedelta(days=365)) & (e["t0"] <= qe)]
    if len(e) < 5:
        return None
    src = e.get("t_patch_source", pd.Series("", index=e.index)).fillna("").astype(str)
    unver = e.get("prefill_source", pd.Series("", index=e.index)).isin(UNVERIFIED) & ~src.str.startswith("author")
    pub = (e["t0"] - e["t_patch"]).dt.days
    att = (e["t_exploit"] - e["t_patch"]).dt.days
    att10 = (e["t_exploit"] - e["t_patch"].where(~unver, e["t_patch"] - pd.Timedelta(days=10))).dt.days
    cum = lambda d: [round(100 * float((d <= 7 * w).mean()), 1) for w in RACE_WEEKS]
    return {"n": int(len(e)), "n_unverified": int(unver.sum()), "weeks": RACE_WEEKS,
            "published": cum(pub), "attacked": cum(att), "attacked_if_10_days_earlier": cum(att10)}


def race_curve_chart(D: dict, path: Path, simulation: bool) -> None:
    plt, fig, ax = _ax((6.4, 3.4))
    x = D["weeks"]
    ax.plot(x, D["published"], color="#2F6FD0", lw=2, label="CVE published")
    ax.plot(x, D["attacked"], color="#D2562B", lw=2, label="Attacked")
    if D["n_unverified"]:
        ax.plot(x, D["attacked_if_10_days_earlier"], color="#2E9E6B", lw=2, ls="--",
                label=f"Attacked, if the {D['n_unverified']} unverified fix dates were 10 days earlier (illustration)")
    ax.axvline(0, color="#888", lw=0.8)
    ax.set_ylim(0, 100); ax.set_xlim(x[0], x[-1])
    ax.set_xlabel("Weeks from the fix (0 = fix day)", fontsize=8); ax.set_ylabel("% of flaws", fontsize=8)
    ax.set_title(f"The race over time: share of flaws published and attacked ({D['n']} flaws)", loc="left", fontsize=10)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    ax.tick_params(labelsize=8)
    _finish(plt, fig, path, simulation)


def race_curve_md(key: str, D: dict) -> list[str]:
    L = [f"![The race over time](charts/{key}-T1-race-over-time.png)", "",
         f"*The race over time.* For the {D['n']} newly listed flaws published in the last twelve months: by each "
         "week before or after the fix, the share whose CVE had been published and the share already attacked. "
         "The gap between the two lines is the defenders' head start."]
    if D["n_unverified"]:
        L[-1] += (f" The dashed line is an illustration, not a result: it moves the {D['n_unverified']} fix dates "
                  "not yet verified by hand 10 days earlier, to show how much the picture rests on them.")
    return L + [""]


# --- Detail charts (author, 15 Dec 2026: "The pilot run should include this level of detailed
# reporting and more"): when the first attack came against the public warning, where the fix dates
# came from, ransomware posts by group and month by month across every quarter on record.
def _bar_chart(names, vals, title, ylabel, path: Path, simulation: bool, colors=None, horizontal=False):
    plt, fig, ax = _ax((6.4, 3.4))
    if horizontal:
        ax.barh(names[::-1], vals[::-1], color=(colors or [ACCENT] * len(vals))[::-1])
        for y, v in enumerate(vals[::-1]):
            ax.text(v, y, f" {v:,}", va="center", fontsize=8)
        ax.set_xlabel(ylabel, fontsize=8)
    else:
        ax.bar(names, vals, color=colors or ACCENT, width=.6)
        for x, v in enumerate(vals):
            ax.text(x, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
        ax.set_ylabel(ylabel, fontsize=8)
    ax.set_title(title, loc="left", fontsize=10)
    ax.tick_params(labelsize=8)
    _finish(plt, fig, path, simulation)


def warning_groups(events, quarter_end) -> dict | None:
    """First attack against the CVE's publication (the public warning), for newly listed flaws
    published in the last twelve months: before, same day, after."""
    import pandas as pd
    e = events.copy()
    for c in ("t0", "t_exploit"):
        e[c] = pd.to_datetime(e[c], errors="coerce")
    qe = pd.Timestamp(quarter_end)
    e = e[e["t0"].notna() & e["t_exploit"].notna() & (e["t0"] > qe - pd.Timedelta(days=365)) & (e["t0"] <= qe)]
    if len(e) < 5:
        return None
    d = (e["t_exploit"] - e["t0"]).dt.days
    return {"n": int(len(e)), "before": int((d < 0).sum()), "same_day": int((d == 0).sum()),
            "after": int((d > 0).sum()), "after_within_week": int(((d > 0) & (d <= 7)).sum())}


# Background series published by the author's decision of 17 Dec 2026 (totals only); the private
# full file (with groups) is used when present.
HISTORY_CSV = Path("data/background/ransomware_monthly_2023-01_2026-06.csv")


def ransomware_history(results: list[tuple[str, dict]], history_csv: Path | None = HISTORY_CSV) -> dict[str, int]:
    """Month -> posts: the private backfill first (when present), then every evaluation on record
    (newer runs win for a month they share)."""
    out: dict[str, int] = {}
    if history_csv is not None and Path(history_csv).exists():
        import pandas as pd
        h = pd.read_csv(history_csv)
        if "dimension" in h.columns:
            h = h[h["dimension"] == "all"]
        h = h.groupby("month")["count"].sum()
        out.update({str(m): int(c) for m, c in h.items()})
    for _, R in results:
        out.update(R.get("I7a_ransomware_postings") or {})
    return dict(sorted(out.items()))


SPEED_DAYS = [-28, -21, -14, -7, -3, -1, 0, 1, 3, 7, 14, 21, 30, 45, 60, 90]


def speed_curve_data(events, quarter_end) -> dict | None:
    """T3 as a curve (author, 15 Dec 2026: the median sits near zero, "down in the mud"): for newly
    listed flaws published in the last twelve months, the share already attacked by each day before
    or after the CVE's publication."""
    import pandas as pd
    e = events.copy()
    for c in ("t0", "t_exploit"):
        e[c] = pd.to_datetime(e[c], errors="coerce")
    qe = pd.Timestamp(quarter_end)
    e = e[e["t0"].notna() & e["t_exploit"].notna() & (e["t0"] > qe - pd.Timedelta(days=365)) & (e["t0"] <= qe)]
    if len(e) < 5:
        return None
    d = (e["t_exploit"] - e["t0"]).dt.days
    return {"n": int(len(e)), "days": SPEED_DAYS,
            "attacked": [round(100 * float((d <= x).mean()), 1) for x in SPEED_DAYS]}


def speed_curve_chart(curves: list[tuple[str, dict]], path: Path, simulation: bool) -> None:
    """curves: [(label, data)], newest last; earlier quarters in grey for comparison."""
    plt, fig, ax = _ax((6.4, 3.4))
    xs = list(range(len(SPEED_DAYS)))
    for i, (lab, D) in enumerate(curves):
        last = i == len(curves) - 1
        ax.plot(xs, D["attacked"], color="#D2562B" if last else GRAY, lw=2.2 if last else 1.2,
                marker="o" if last else None, ms=3, label=f"{lab} ({D['n']} flaws)")
    i0 = SPEED_DAYS.index(0)
    ax.axvline(i0, color="#888", lw=0.8)
    ax.text(i0, 98, " CVE published", fontsize=7, color="#555", va="top")
    ax.set_xticks(xs, [("+" if v > 0 else "") + str(v) for v in SPEED_DAYS], fontsize=7)
    ax.set_xlabel("Days from the CVE's publication (spacing widens away from day 0)", fontsize=8)
    ax.set_ylim(0, 100); ax.set_ylabel("% already attacked", fontsize=8)
    D = curves[-1][1]
    at0 = D["attacked"][i0]; at7 = D["attacked"][SPEED_DAYS.index(7)]
    ax.set_title(f"T3 Speed of attack: {at0:.0f}% attacked by publication day, {at7:.0f}% within a week",
                 loc="left", fontsize=10)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    ax.tick_params(labelsize=7)
    _finish(plt, fig, path, simulation)


def detail_parts(key: str, R: dict, all_results: list[tuple[str, dict]], charts: Path, simulation: bool) -> dict[str, list[str]]:
    """Markdown lines per section ('T1', 'T3', 'T6', 'data') for the detail charts drawn here."""
    import pandas as pd
    L: dict[str, list[str]] = {"T3": [], "T6": [], "data": []}
    ev = Path(R.get("_dir", "")) / "events.csv"
    if R.get("_dir") and ev.exists():
        W = warning_groups(pd.read_csv(ev), _quarter_end(R["quarter"]))
        if W:
            f = f"{key}-T3-warning.png"
            _bar_chart(["Attacked before\nthe warning", "Attacked the\nsame day", "Attacked after\nthe warning"],
                       [W["before"], W["same_day"], W["after"]],
                       f"When was each flaw first attacked, against its public warning? ({W['n']} flaws)",
                       "Flaws", charts / f, simulation, colors=[ACCENT, ACCENT, LIGHT])
            L["T3"] += [f"![When attacks came against the warning](charts/{f})", "",
                        f"Of the {W['n']} newly listed flaws published in the last twelve months, {W['before']} were "
                        f"attacked before their CVE was published (no warning at all), {W['same_day']} on the day it "
                        f"was published, and {W['after']} after it ({W['after_within_week']} of them within a week).", ""]
    curves = []
    for k, Rk in all_results:
        evk = Path(Rk.get("_dir", "")) / "events.csv"
        if Rk.get("_dir") and evk.exists() and k.endswith(R.get("run", "final")):
            Dk = speed_curve_data(pd.read_csv(evk), _quarter_end(Rk["quarter"]))
            if Dk:
                curves.append((k.split("-")[0], Dk))
    if curves:
        f = f"{key}-T3-speed-curve.png"
        speed_curve_chart(curves[-4:], charts / f, simulation)
        L["T3_main"] = [f"![T3](charts/{f})", "",
                        "*Speed of attack.* Each point is the share of newly listed flaws already attacked by that "
                        "many days before or after the CVE was published; the median alone sits near zero and hides "
                        "the shape. Earlier quarters in grey.", ""]
    src = R.get("prefill_sources") or {}
    if src:
        items = sorted(src.items(), key=lambda kv: -kv[1])
        f = f"{key}-data-fix-sources.png"
        _bar_chart([k for k, _ in items], [v for _, v in items],
                   f"Where the fix dates came from ({sum(src.values())} flaws)", "Flaws", charts / f, simulation,
                   colors=[LIGHT if k == "assumed" else ACCENT for k, _ in items], horizontal=True)
        L["data"] += [f"![Where the fix dates came from](charts/{f})", "",
                      "\"assumed\" fix dates have no source yet; the author's hand check replaces them before the final report.", ""]
    hist = ransomware_history(all_results)
    if len(hist) >= 2:
        f = f"{key}-T6-ransomware-months.png"
        plt, fig, ax = _ax((6.4, 3.2))
        ax.plot(list(hist), list(hist.values()), color=ACCENT, lw=2, marker="o", ms=3)
        ax.set_ylim(0, max(hist.values()) * 1.15)
        ax.set_ylabel("Posts", fontsize=8)
        ax.set_title(f"Ransomware leak-site posts per month ({list(hist)[0]} to {list(hist)[-1]})", loc="left", fontsize=10)
        ax.tick_params(labelsize=7)
        if len(hist) > 18:                     # long history: label January and July only
            ks = list(hist)
            ax.set_xticks([i for i, k in enumerate(ks) if k[5:] in ("01", "07")],
                          [k for k in ks if k[5:] in ("01", "07")])
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
        _finish(plt, fig, charts / f, simulation)
        L["T6"] += [f"![Ransomware posts per month](charts/{f})", "",
                    "Leak-site posts are organisations that ransomware groups name on their own websites to pressure "
                    "them into paying: claims, not confirmed breaches. Monthly totals from ransomware.live, counted "
                    "once per group and organisation; no names are kept. The latest month may be partial. Months "
                    "before July 2026 are background from the study's backfill of ransomware.live totals "
                    "(data/background), not scored.", ""]
    grp = R.get("I7a_ransomware_by_group") or {}
    if grp:
        f = f"{key}-T6-ransomware-groups.png"
        _bar_chart(list(grp), list(grp.values()),
                   f"The ten most active ransomware groups this quarter (of {R.get('I7a_ransomware_groups_active', '?')} active)",
                   "Posts", charts / f, simulation, horizontal=True)
        L["T6"] += [f"![Most active ransomware groups](charts/{f})", "",
                    "Group names as the groups call themselves; counts only.", ""]
    return L


# --- The three streams and the exploratory parts (author, 1 Nov 2026) ----------------------------
def flow_diagram(path: Path) -> None:
    """Three streams, side by side, never combined in the scores."""
    from matplotlib.patches import FancyBboxPatch
    plt, fig, ax = _ax((11, 4.4))
    ax.axis("off"); ax.set_xlim(0, 12); ax.set_ylim(0, 7.2)
    cols = [("Part 1. Core data (scored)", "#1D9E75", ["CVE records, NVD, CISA KEV,", "EPSS, fix dates, SEC filings,", "ransomware totals"],
             ["Quarterly pull, frozen", "and hand-checked"], ["Seven questions T1-T7", "decide the labels"]),
            ("Part 2. News feeds (exploratory)", "#7F77DD", ["About sixty security, government", "and news feeds"],
             ["Monthly screen, sorted", "by hand"], ["AI attack log (X3)", "context only"]),
            ("Part 3. Tool and model sweeps (exploratory)", "#BA7517", ["GitHub security tools,", "Hugging Face AI models"],
             ["Monthly search, counted by", "AI use, type and safety"], ["AI tool and model supply", "(X25) context only"])]
    for i, (title, colr, a, b, c) in enumerate(cols):
        x = 0.3 + i * 4
        ax.text(x + 1.7, 6.85, title, ha="center", fontsize=10, weight="bold", color=colr)
        for j, lines in enumerate((a, b, c)):
            y = 5.2 - j * 1.85
            ax.add_patch(FancyBboxPatch((x, y), 3.4, 1.2, boxstyle="round,pad=0.05,rounding_size=0.15",
                                        fc=colr if j == 2 else "white", ec=colr, lw=1.4, alpha=1 if j == 2 else 1))
            ax.text(x + 1.7, y + 0.6, "\n".join(lines), ha="center", va="center", fontsize=8.5,
                    color="white" if j == 2 else "#2C2C2A")
            if j < 2:
                ax.annotate("", (x + 1.7, y - 0.62), (x + 1.7, y - 0.02), arrowprops=dict(arrowstyle="-|>", color=colr, lw=1.2))
    ax.plot([0.3, 11.7], [0.55, 0.55], color=LIGHT, lw=1)
    ax.text(6, 0.15, "The three meet only in each report's discussion: side by side, never combined in a score or label.",
            ha="center", fontsize=8.5, color="#5F5E5A")
    fig.tight_layout(); path.parent.mkdir(parents=True, exist_ok=True); fig.savefig(path); plt.close(fig)


DECISION_WORDS = {"logged": "Logged as a new case", "second source": "Second source for a logged case",
                  "already logged": "Already in the log", "your judgement": "Author's judgement pending",
                  "excluded": "Excluded", "": "Not yet sorted"}


def _quarter_end(quarter: str) -> str:
    y, q = int(quarter[:4]), int(quarter[-1])
    return {1: f"{y}-03-31", 2: f"{y}-06-30", 3: f"{y}-09-30", 4: f"{y}-12-31"}[q]


def _quarter_months(quarter: str) -> list[str]:
    y, q = int(quarter[:4]), int(quarter[-1])
    return [f"{y}-{m:02d}" for m in range(3 * q - 2, 3 * q + 1)]


def news_rows(explo: Path, month: str) -> list[dict]:
    """The month's sorted feed items: title, link, site, our decision and our own note. No copied
    article text (author, 1 Nov 2026: titles and links with our notes; abstracts stay private)."""
    import csv
    from urllib.parse import urlparse
    cands = list(csv.DictReader((explo / f"feed-screen-{month}-candidates.csv").open(encoding="utf-8")))
    decs = {int(r["n"]): r for r in csv.DictReader((explo / f"feed-screen-{month}-decisions.csv").open(encoding="utf-8"))}
    out = []
    for i, c in enumerate(cands):
        d = decs.get(i, {})
        out.append({"date": c.get("date", ""), "title": c.get("title", ""), "link": c.get("link", ""),
                    "site": (urlparse(c.get("link", "")).hostname or "").removeprefix("www."), "feed": c.get("feed", ""),
                    "decision": DECISION_WORDS.get(d.get("decision", ""), d.get("decision", "")),
                    "note": (d.get("key_findings") or d.get("reason") or "").strip()})
    return sorted(out, key=lambda r: r["date"], reverse=True)


def _cell(s: str) -> str:
    return " ".join(str(s).split()).replace("|", "/")


def exploratory_parts(key: str, R: dict, explo: Path, rdir: Path, simulation: bool = False) -> list[str]:
    """Part 2 (news feeds, X3) and Part 3 (GitHub sweep, X25) of a report, from the private data."""
    import shutil
    charts = rdir / "charts"
    charts.mkdir(parents=True, exist_ok=True)
    L = ["## Part 2. News feeds: attacks that used AI (exploratory)", "",
         "*Context only: never part of a score or label.* Each month about sixty security research, government and "
         "news feeds are read for items that mention both AI and an attack. Each item is then sorted by hand: logged "
         "as a new case in the AI attack log (X3), a second source for a case already logged, or excluded (for "
         "example, AI only as the bait or the target). Only reports where a real attacker used AI against real "
         "systems are logged.", ""]
    have = sorted(p.name[len("feed-screen-"):len("feed-screen-") + 7] for p in explo.glob("feed-screen-????-??-decisions.csv"))
    months = [m for m in _quarter_months(R["quarter"]) if m in have]
    note = ""
    if not months and have:
        months, note = [have[-1]], f" (no screen in {R['quarter']}; the latest month is shown)"
    feed_png = explo / "feed_charts"
    if (feed_png / "attack-log.png").exists():
        shutil.copy(feed_png / "attack-log.png", charts / f"{key}-x3-attack-log.png")
        L += [f"![AI attack log by month](charts/{key}-x3-attack-log.png)", ""]
    L += _x3_questions(R, explo)
    for m in months:
        rows = news_rows(explo, m)
        if (feed_png / f"feed-screen-{m}.png").exists():
            shutil.copy(feed_png / f"feed-screen-{m}.png", charts / f"{key}-x3-feeds-{m}.png")
            L += [f"![Feed screen {m}](charts/{key}-x3-feeds-{m}.png)", ""]
        page = f"{key}-news-{m}.md"
        (rdir / page).write_text("\n".join(
            [f"# News feed screen, {m}{note} (exploratory, never scored)" + (" — PRACTICE RUN" if simulation else ""), "",
             f"Back to the report: [{key}]({key}.md#part-2-news-feeds-attacks-that-used-ai-exploratory)", ""]
            + (["> **PRACTICE RUN, not a result.** Part of a practice report built before the study's first "
                "real report; exploratory, never scored (author, 24 Dec 2026).", ""] if simulation else [])
            + [
             "Every item the screen found, newest first: the article's title and link, the site, what we did with it "
             "and our own one-line note. The articles belong to their publishers; follow the link to read them.", "",
             "| Date | Article | Site | What we did | Our note |", "|---|---|---|---|---|"]
            + [f"| {r['date']} | [{_cell(r['title'])}]({r['link']}) | {_cell(r['site'])} | {r['decision']} | <sub>{_cell(r['note'])}</sub> |"
               for r in rows]) + "\n")
        logged = sum(r["decision"].startswith("Logged") for r in rows)
        L += [f"**{m}{note}:** {len(rows)} items screened, {logged} logged as new cases. "
              f"[Open the clickable list of articles]({page}).", ""]
    if not months:
        L += ["No feed screen yet.", ""]
    trends = explo / "trends" / f"{R['quarter']}.md"     # optional, our own words (author, 1 Nov 2026)
    if trends.exists():
        L += ["### Trends we noticed this quarter", "", trends.read_text().strip(), ""]
    L += ["## Part 3. Tool and model sweeps: GitHub and Hugging Face (exploratory)", "",
          "*Context only: never part of a score or label.* Each month GitHub is searched for public security tools "
          "in several languages. Each advertised tool is counted once by how it uses AI (a hosted closed model, an open-weight or "
          "local model, both, or none named) and by what it does. Labels describe what a tool does, not who uses it or "
          "why: much attack tooling serves defenders' red teams and the reverse. Tools are counted, never named by "
          "their owners' usernames. Counts are of advertised projects, judged by what each says about itself; some may be renamed copies or malware lures posing as tools (checks for both are being added before the 2027 sweeps).", "", "### GitHub: AI security tools", ""]
    sweeps = sorted((explo / "ai_tool_sweeps").glob("*.csv"))
    figs = explo / "ai_tool_landscape"
    if sweeps:
        d = sweeps[-1].stem
        for suffix, cap in (("1-ai-use", "How the tools use AI"), ("3-new-per-month", "New tools per month"),
                            ("2-tool-types", "What the tools do"), ("7-targets-by-group", "What they target, by group"),
                            ("8-open-weight", "Which open-weight models they use")):
            f = figs / f"{d}-{suffix}.png"
            if f.exists():
                shutil.copy(f, charts / f"{key}-x25-{suffix}.png")
                L += [f"**{cap}** (sweep of {d})", "", f"![{cap}](charts/{key}-x25-{suffix}.png)", ""]
    else:
        L += ["No GitHub sweep yet.", ""]
    L += ["### Hugging Face: AI models and apps", "",
          "Hugging Face is where AI models themselves are published, including open-weight models whose safety "
          "training has been removed (\"uncensored\" or \"abliterated\" variants). The sweep counts originals only "
          "(compressed copies of another model are counted once, through the original). Security-related models and "
          "apps are shown apart from models advertised as safety-removed, which are mostly general chat models; that "
          "label comes from the model's own name and tags, so it is a floor, and a hand-checked sample gives its "
          "accuracy. Nothing is downloaded or run; individuals' items are never named by username.", ""]
    hf = sorted(figs.glob("hf-*-1-new-per-month.png")) if figs.exists() else []
    if hf:
        d = hf[-1].name[3:13]
        for suffix, cap in (("1-new-per-month", "New security-related models and apps per month (originals)"),
                            ("3-safety-removed-per-month", "New models advertised as safety-removed per month (originals; a floor)"),
                            ("2-safety-removed-by-lab", "Advertised as safety-removed, by the lab of the model modified")):
            f = figs / f"hf-{d}-{suffix}.png"
            if f.exists():
                shutil.copy(f, charts / f"{key}-hf-{suffix}.png")
                L += [f"**{cap}** (sweep of {d})", "", f"![{cap}](charts/{key}-hf-{suffix}.png)", ""]
    else:
        L += ["No Hugging Face sweep yet.", ""]
    L += crypto_section(explo)
    return L


def _x3_questions(R: dict, explo: Path) -> list[str]:
    """The attack log's six quarterly questions (BUILD_OUT item 62), from the private log."""
    import csv
    from . import x3questions
    log = explo / "ai_attack_campaigns.csv"
    if not log.exists():
        return []
    rows = list(csv.DictReader(log.open(encoding="utf-8")))
    published = fixed = None
    ev = Path(R.get("_dir", "")) / "events.csv"
    if R.get("_dir") and ev.exists():
        import pandas as pd
        e = pd.read_csv(ev)
        published = {c: str(t)[:10] for c, t in zip(e["cve_id"], e["t0"]) if str(t) != "nan"}
        fixed = {c: str(t)[:10] for c, t in zip(e["cve_id"], e["fix_lo"]) if str(t) != "nan"}
    credited = (R.get("I8") or {}).get("credited_ids")
    return x3questions.answer_md(x3questions.answer(rows, R["quarter"], published, fixed,
                                                    set(credited) if credited is not None else None))


def crypto_section(explo: Path) -> list[str]:
    """AI and cryptocurrency, from the crypto tag on the existing logs (author, 1 Nov 2026)."""
    import csv
    from .research.crypto_tag import is_crypto
    L = ["## AI and cryptocurrency (exploratory, tagged)", "",
         "*Context only.* Cases and tools that touch cryptocurrency, picked out by a tag on the logs above rather "
         "than a separate measure (author's decision, 1 Nov 2026): AI-run crypto scams and thefts, AI-found "
         "smart-contract flaws, and AI tools and models for smart-contract and wallet security on both sides. It may "
         "become a measure of its own at the March 2027 review.", ""]
    log = explo / "ai_attack_campaigns.csv"
    if log.exists():
        from .x3catalogue import counted
        rows = counted(list(csv.DictReader(log.open(encoding="utf-8"))))
        n = sum(is_crypto(r.get("campaign", ""), r.get("attack_method", ""), r.get("target_sectors", ""), r.get("notes", ""))
                for r in rows)
        L.append(f"- AI attack log: {n} of {len(rows)} cases touch cryptocurrency.")
    for label, folder in (("GitHub tools", "ai_tool_sweeps"), ("Hugging Face models and apps", "hf_sweeps")):
        files = sorted((explo / folder).glob("*.csv")) if (explo / folder).exists() else []
        if files:
            rows = list(csv.DictReader(files[-1].open(encoding="utf-8")))
            if rows and "crypto" in rows[0]:
                L.append(f"- {label} (sweep of {files[-1].stem}): {sum(r['crypto'] == 'yes' for r in rows)} tagged crypto.")
            else:
                L.append(f"- {label}: the crypto tag starts with the next sweep.")
    return L + [""]


def build(results_dir: Path, out: Path, simulation: bool = True, today: dt.date | None = None,
          pdf: bool = True, explo: Path | None = None) -> dict:
    """Write reports/<key>.md, reports/charts/<key>-T*.png and timeline.png under out.
    Returns {'latest': key or None, 'keys': [...], 'available': {qid: bool}}."""
    res = load_results(results_dir)
    if not simulation:      # real reports: the Quarterly pull's scored evaluations only (snapshot.publish)
        res = [(k, R) for k, R in res
               if "practice_eval" not in str(R.get("_source", "")) and "dry" not in str(R.get("run", ""))]
    info: dict = {"latest": None, "keys": [k for k, _ in res], "available": {}}
    timeline(schedule_points(), today or dt.date.today(), out / "timeline.png")
    if not res:
        return info
    finals = {k.rsplit("-", 1)[0]: k for k, _ in res if k.endswith("-final")}
    provs = {k.rsplit("-", 1)[0]: r for k, r in res if k.endswith("-provisional")}
    for i, (key, R) in enumerate(res):
        series = [(k, r) for k, r in res[: i + 1] if k.endswith(R.get("run", "final"))]
        for qid, *_ in QUESTIONS:
            ok = chart(qid, series, out / "reports" / "charts" / f"{key}-{qid}.png", simulation)
            if i == len(res) - 1:
                info["available"][qid] = ok
        ev = Path(R.get("_dir", "")) / "events.csv"
        if R.get("_dir") and ev.exists():
            import pandas as pd
            D = race_curve_data(pd.read_csv(ev), _quarter_end(R["quarter"]))
            if D:
                race_curve_chart(D, out / "reports" / "charts" / f"{key}-T1-race-over-time.png", simulation)
                R = R | {"_race_curve": D}
        R = R | {"_detail": detail_parts(key, R, res[: i + 1], out / "reports" / "charts", simulation)}
        final_key = finals.get(R["quarter"]) if R.get("run") == "provisional" else None
        if R.get("run") == "final" and R["quarter"] in provs:
            import yaml
            cf = (explo / "what_changed" / f"{R['quarter']}.yaml") if explo else None
            causes = (yaml.safe_load(cf.read_text()) or {}) if cf and cf.exists() else {}
            R = R | {"_what_changed": what_changed_md(what_changed(provs[R["quarter"]], R, causes))}
        md = out / "reports" / f"{key}.md"
        flow_diagram(out / "reports" / "charts" / f"{key}-flow.png")
        R = R | {"_ai_panel": ai_attacks_panel(R, explo)}
        extra = exploratory_parts(key, R, explo, out / "reports", simulation) if explo else []
        md.write_text(report_md(key, R, series, simulation, final_key, extra))
        if pdf:                                  # archive copy beside the page (author, 1 Nov 2026)
            from . import reportpdf
            try:
                reportpdf.make(md)
            except Exception as e:  # noqa: BLE001  (a PDF problem never blocks the page)
                print(f"::warning::PDF of {key} failed: {e}")
    key, R = res[-1]
    series = [(k, r) for k, r in res if k.endswith(R.get("run", "final"))]
    scorecard(series, out / "reports" / "charts" / f"{key}-scorecard.png", simulation)
    scorecard_cards(series, out / "reports" / "charts" / f"{key}-cards.png", simulation,   # dark cards (author, 30 Dec 2026)
                    dark=True)
    info["themes"] = theme_panels(key, series, out / "reports" / "charts", simulation)
    info["latest"] = key
    info["latest_R"] = R
    return info


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "daily"])
    ap.add_argument("--results", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "daily":
        a.out.mkdir(parents=True, exist_ok=True)
        daily(a.out)
        print("timeline and news line drawn")
        return 0
    info = build(a.results, a.out)
    print(f"reports: {len(info['keys'])}; latest {info['latest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
