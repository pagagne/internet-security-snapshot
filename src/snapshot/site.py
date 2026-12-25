"""The project website (schedule item pages-build; live from 4 Dec 2026 when the author switches on
GitHub Pages).

Three parts, published from the site/ folder by .github/workflows/pages.yml:

  site/index.html          home page: the whole landing page (README.md), section for section,
                           with links to run health, the Reviewer's Desk, the witness guide and the
                           plan, and the credits block (config/credits.yaml). The two front doors
                           show the same text (author, 24 Dec 2026). Built here, committed, checked;
                           Publish results rebuilds it whenever it rewrites the README.
  site/reviewer/           the Reviewer's Desk (already in the repository).
  site/witness/            the pilot witness guide (BUILD_OUT item 56; static, notes kept in the witness's browser).
  site/health/index.html   run health, built at publish time from the public run-reports branch:
                           the pilot, start to finish; last and next run; source health with
                           pushback and permission state; rebuild and privacy checks; recent runs.
                           Health only: no findings or counts before the author's review.

    python -m snapshot.site home                      # write site/index.html
    python -m snapshot.site check                     # site/index.html current?
    python -m snapshot.site health --reports DIR      # DIR: a checkout of the run-reports branch
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

import yaml

from .util import _repo_root

ROOT = _repo_root()
SITE = ROOT / "site"
REPO = "https://github.com/pagagne/internet-security-snapshot"
RAW = "https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/"

STYLE = """
blockquote.mission{margin:1em 0;padding:.9em 1.1em;border-left:4px solid var(--accent);background:var(--card);font-size:1.15em;line-height:1.45}
:root{--paper:#f4f6f7;--card:#fff;--ink:#172028;--muted:#59646e;--line:#d6dce1;--accent:#0e5a61;
--ok:#2c6a37;--ok-soft:#e3f1e5;--due:#9a520a;--due-soft:#f8ecdc;--bad:#a12b2b;--bad-soft:#f8e4e4;
--f-body:"Public Sans","Segoe UI",Roboto,Helvetica,Arial,sans-serif;--f-mono:"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--paper:#0f151a;--card:#161e25;--ink:#e4eaee;--muted:#9ba7b1;--line:#2a353e;
--accent:#62b4bb;--ok:#82c78f;--ok-soft:#17301d;--due:#e3a457;--due-soft:#33261a;--bad:#f08c8c;--bad-soft:#3a1d1d;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 var(--f-body)}
main{max-width:860px;margin:0 auto;padding:28px 18px 60px}h1{font-size:1.7rem;margin:.2em 0}
h2{font-size:1.15rem;margin:1.8em 0 .5em;border-bottom:1px solid var(--line);padding-bottom:.25em}
a{color:var(--accent)}.muted{color:var(--muted);font-size:.92rem}.card{background:var(--card);border:1px solid var(--line);
border-radius:6px;padding:14px 16px;margin:10px 0}nav a{display:inline-block;margin:0 14px 8px 0;font-weight:600}
table{width:100%;border-collapse:collapse;font-size:.93rem}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
.tag{font:12px var(--f-mono);padding:1px 6px;border-radius:4px;white-space:nowrap}
.ok{background:var(--ok-soft);color:var(--ok)}.wait{background:var(--paper);color:var(--muted);border:1px solid var(--line)}
.run{background:var(--due-soft);color:var(--due)}.late,.bad{background:var(--bad-soft);color:var(--bad)}
.draft{border-left:4px solid var(--due);padding-left:12px}img{max-width:100%}
"""


def page(title: str, body: str, note: str = "") -> str:
    return (f"<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{html.escape(title)}</title><style>{STYLE}</style></head>\n<body><main>\n"
            f"{body}\n<p class=\"muted\">{note}</p>\n</main></body></html>\n")


def _slug(title: str) -> str:
    """GitHub's heading anchors, so the landing page's own #links work on the website too."""
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")


def _href(target: str) -> str:
    """A link written for the repository's front page, made to work from the website."""
    if re.match(r"^(https?:|mailto:|#)", target):
        return target
    return f"{REPO}/blob/main/{target}"


def _md(text: str) -> str:
    """The README's small Markdown subset (paragraphs, links, bold, lists)."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)   # block markers (e.g. datasets, 24 Dec 2026)
    out, para, items = [], [], []
    num = re.compile(r"^(\d+)\.\s+")

    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{_href(m.group(2))}">{m.group(1)}</a>', s)
        s = re.sub(r"&lt;(https?://[^\s&]+)&gt;", r'<a href="\1">\1</a>', s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<em>\1</em>", s)
        return s

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            if num.match(items[0]):
                start = num.match(items[0]).group(1)
                out.append(f'<ol start="{start}">' + "".join(f"<li>{inline(num.sub('', i))}</li>" for i in items) + "</ol>")
            else:
                out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
    quote: list[str] = []
    raw = False
    for line in text.splitlines():
        s = line.strip()
        if raw or (s.startswith("<") and not s.startswith("<!--")):   # pictures, the author photo
            if not raw:
                flush()
            out.append(line)
            opened = s.startswith("<picture") and "</picture>" not in s
            raw = (raw or opened) and "</picture>" not in s
            continue
        if s.startswith("#"):
            flush()
            level = len(s) - len(s.lstrip("#"))
            title = s.lstrip("#").strip()
            out.append(f'<h{level} id="{_slug(title)}">{inline(title)}</h{level}>')
            continue
        if s.startswith(">"):                          # a highlighted quote, e.g. the mission (24 Dec 2026)
            flush()
            quote.append(s.lstrip("> ").strip())
            continue
        if quote:
            out.append('<blockquote class="mission">' + inline(" ".join(quote)) + "</blockquote>")
            quote.clear()
        if not s:
            flush()
        elif s.startswith("- ") or num.match(s):
            if para:
                flush()
            items.append(s[2:] if s.startswith("- ") else s)
        elif items and line.startswith(("  ", "   ")):
            items[-1] += " " + s                      # a list item's wrapped line
        elif s.startswith("**") and s.endswith("**") and len(s) < 80:
            flush()
            out.append(f"<h3>{inline(s.strip('*'))}</h3>")
        else:
            if items:
                flush()
            para.append(s)
    flush()
    if quote:
        out.append('<blockquote class="mission">' + inline(" ".join(quote)) + "</blockquote>")
    return "\n".join(out)


def readme_section(name: str, readme: Path | None = None) -> str:
    from .pages import source_path                # the landing source after the flip (24 Dec 2026)
    text = (readme or source_path(ROOT)).read_text()
    m = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else ""


def landing_body(readme: Path | None = None) -> str:
    """The landing page as GitHub shows it, without its title and its line pointing to this website."""
    text = (readme or ROOT / "README.md").read_text()
    text = re.sub(r"\A# .*\n", "", text)
    text = re.sub(r"^\*\*Website:\*\*.*\n", "", text, count=1, flags=re.M)
    return text


def _updated() -> str:
    """The date the landing page (and so this page) last changed, from git (author, 24 Dec 2026)."""
    from .docdates import fmt, last_change
    return fmt(last_change(ROOT, "README.md"))


def home_html() -> str:
    from .credits import block_md
    credits = re.sub(r"^## .*\n", "", block_md())
    body = f"""
<h1>Internet Security Snapshot</h1>
<p class="muted">A pre-registered, self-funded, non-commercial study, quarterly through 2027.
<em>Updated {_updated()}</em></p>
<nav><a href="health/">Run health</a><a href="reviewer/">Reviewer's Desk</a><a href="witness/">Pilot witness guide</a>
<a href="{REPO}/blob/main/results.md">Latest results</a>
<a href="{REPO}/blob/main/prereg/PREREGISTRATION.md">The plan</a>
<a href="https://doi.org/10.17605/OSF.IO/3XT82">OSF registration</a>
<a href="{REPO}">Code and documents</a></nav>
{_md(landing_body())}
<h2 id="data-sources-and-credits">Data sources and credits</h2>
{_md(credits)}
"""
    return page("Internet Security Snapshot", body,
                "The same text as the study's landing page on GitHub, rebuilt from it automatically.")


# --- run health --------------------------------------------------------------------------------
PILOT = [  # (step, schedule id or None, date, how it shows done)
    ("Practice run (dry run)", "dry-run", "2026-12-01"),
    ("Full test run", "dry-run-full", "2026-12-15"),
    ("Decisions session", "freeze-session", "2026-12-21"),
    ("Core lock and OSF update", "freeze", "2026-12-29"),
    ("Pilot collection (quarterly pull)", None, "2027-01-01"),
    ("Hand-check window", None, "2027-01-04"),
    ("Final run", None, "2027-02-01"),
]


def _schedule() -> dict:
    d = yaml.safe_load((ROOT / "docs/schedule/schedule.yaml").read_text())
    items = d["items"] if isinstance(d, dict) and "items" in d else next(v for v in d.values() if isinstance(v, list))
    return {i["id"]: i for i in items}


def _runs(reports: Path) -> list[dict]:
    """Quarterly-pull runs on the run-reports branch: date, run id, quarter, run type, gaps, pushback."""
    out = []
    for d in sorted((reports / "reports").glob("*-run*")):
        m = re.match(r"(\d{4}-\d\d-\d\dT\d{4}Z)-run(\d+)$", d.name)
        if not m:
            continue
        for man in sorted(d.glob("manifest-*.json")):
            try:
                j = json.loads(man.read_text())
            except ValueError:
                continue
            gaps = sorted({e["source"] for e in j.get("files", []) if e.get("status") != "ok"})
            out.append({"stamp": m.group(1), "run_id": m.group(2), "quarter": j.get("quarter"), "run": j.get("run"),
                        "gaps": gaps, "pushback": bool(j.get("server_pushback"))})
    return out


def _latest_line(folder: Path) -> tuple[str, str]:
    files = sorted(folder.glob("*.md")) if folder.exists() else []
    if not files:
        return "", "none yet"
    text = files[-1].read_text()
    first = next((l.strip("#- ").strip() for l in text.splitlines() if l.strip() and not l.startswith("## ")), "")
    return files[-1].stem[:16], first


def _state(item: dict | None, date: str, today: dt.date, done_by_run: bool = False) -> str:
    if done_by_run or (item and item.get("done")):
        return "done"
    d = dt.date.fromisoformat(date)
    if d == today:
        return "running"
    return "late" if d < today else "waiting"


def _evidence(step: str, sid, date: str, runs: list[dict], state: str) -> str:
    """Public evidence for a pilot step (author's approved mock-up, 30 Nov 2026): links only to
    public material, and only once it exists."""
    def run_link(kinds, since=None, first=False):
        # first=True: the first run on or after the step's date (that dated test run), not a later one
        hits = [r for r in runs if r["quarter"] == "2026Q4" and r["run"] in kinds and (since is None or r["stamp"][:10] >= since)]
        if not hits:
            return ""
        pick = hits[0] if first else hits[-1]
        return (f'<a href="{REPO}/actions/runs/{pick["run_id"]}">run log</a> \u00b7 '
                f'<a href="{REPO}/tree/run-reports/reports">run report and manifest</a>')
    if sid in ("dry-run", "dry-run-full"):
        return run_link({"dry-run"}, date, first=True) or '<span class="muted">once it runs</span>'
    if step.startswith("Decisions"):
        return f'<a href="{REPO}/blob/main/docs/CORE_FREEZE_DECISIONS.md">decision record</a>' if state == "done" else '<span class="muted">decision record, once held</span>'
    if step.startswith("Core lock"):
        return f'<a href="{REPO}/releases/tag/core-v1.2">release core-v1.2</a>' if state == "done" else '<span class="muted">release core-v1.2, once tagged</span>'
    if step.startswith("Pilot collection"):
        return run_link({"provisional"}) or '<span class="muted">frozen copy and its checksum, once made</span>'
    if step.startswith("Hand-check"):
        return '<span class="muted">progress: items done out of the total (never the answers), from 4 Jan</span>'
    if step.startswith("Final run"):
        return run_link({"final"}) or '<span class="muted">final report and Zenodo record, once published</span>'
    return ""


def health_html(reports: Path, today: dt.date | None = None) -> str:
    today = today or dt.date.today()
    sch = _schedule()
    runs = _runs(reports)
    q4 = {r["run"] for r in runs if r["quarter"] == "2026Q4"}
    tag = lambda s: f'<span class="tag {dict(done="ok", waiting="wait", running="run", late="late").get(s, "wait")}">{s}</span>'
    rows = []
    for step, sid, date in PILOT:
        dry_after = any(r["quarter"] == "2026Q4" and r["run"] == "dry-run" and r["stamp"][:10] >= date for r in runs)
        by_run = (step.startswith("Pilot collection") and bool(q4 & {"provisional", "final"})) or \
                 (step.startswith("Final run") and "final" in q4) or \
                 (sid in ("dry-run", "dry-run-full") and dry_after)
        st = _state(sch.get(sid) if sid else None, date, today, by_run)
        if step == "Hand-check window":
            end = dt.date(2027, 1, 28)
            st = "done" if today > end else ("running" if today >= dt.date(2027, 1, 4) else "waiting")
            date = "2027-01-04 to 2027-01-28"
        rows.append(f"<tr><td>{date}</td><td>{html.escape(step)}</td><td>{tag(st)}</td>"
                    f"<td>{_evidence(step, sid, date, runs, st)}</td></tr>")
    last = runs[-1] if runs else None
    gh = [i for i in sch.values() if i.get("owner") == "github" and str(i.get("date", "")) >= today.isoformat()
          and not i.get("done")]
    nxt = min(gh, key=lambda i: str(i["date"])) if gh else None
    status = {}
    sp = reports / "landing" / "status.json"
    if sp.exists():
        try:
            status = json.loads(sp.read_text())
        except ValueError:
            status = {}
    perms = yaml.safe_load((ROOT / "config/sources.yaml").read_text()).get("permissioned", {})
    words = {"ok": ("ok", "answered"), "error": ("bad", "error"), "unchecked": ("wait", "checked at each pull"),
             "pending": ("wait", "awaiting permission")}
    granted = {p.get("name") for p in perms.values() if p.get("permission") == "granted"}

    def answer(r, name=""):
        cls, word = words.get(r.get("state"), ("wait", str(r.get("state", "?"))))
        if r.get("state") == "pending" and name in granted:
            word = "permission granted; awaiting access"
        return f'<span class="tag {cls}">{html.escape(word)}</span>'
    src_rows = [f"<tr><td>{html.escape(n)}</td><td>{answer(r, n)}</td></tr>" for n, r in (status.get("results") or {}).items()]
    perm_rows = [f"<tr><td>{html.escape(p['name'])}</td><td>{html.escape(p['permission'])}</td>"
                 f"<td>{'collected' if p.get('collect') else 'not collected'}</td></tr>" for p in perms.values()]
    rb_when, rb = _latest_line(reports / "reports" / "rebuild-check")
    pv_when, pv = _latest_line(reports / "reports" / "privacy-scan")
    recent = "".join(
        f"<tr><td>{r['stamp'][:10]}</td><td>{r['quarter']} {r['run']}</td>"
        f"<td>{tag('late') .replace('>late<', '>gaps: ' + html.escape(', '.join(r['gaps'])) + '<') if r['gaps'] else tag('done').replace('>done<', '>complete<')}</td>"
        f"<td>{'yes' if r['pushback'] else 'none'}</td>"
        f"<td><a href=\"{REPO}/actions/runs/{r['run_id']}\">run log</a></td></tr>" for r in reversed(runs[-8:]))
    body = f"""
<h1>Run health</h1>
<p class="muted">Updated {today.isoformat()} from the public run reports. Health only: findings and counts
appear only after the author's review, in the reports. <a href="../">Home</a></p>
<h2>The pilot, start to finish</h2>
<p class="muted">For the pilot witness and anyone checking that the plan was followed. Health only, no findings.</p>
<table><tr><th>When</th><th>Step</th><th>State</th><th>Public evidence</th></tr>{''.join(rows)}</table>
<p class="muted">States: waiting, running, done, late (a step past its date). Changes from the plan, each
dated: <a href="{REPO}/blob/main/prereg/DEVIATIONS.md">the deviations log</a>.</p>
<h2>Last and next run</h2>
<div class="card">Last quarterly run: {f"{last['stamp'][:10]}, {last['quarter']} {last['run']} (<a href='{REPO}/actions/runs/{last['run_id']}'>run log</a>)" if last else "none yet"}<br>
Next scheduled run: {f"{nxt['date']}, {html.escape(nxt['title'])}" if nxt else "none scheduled"}</div>
<h2>Sources</h2>
<p class="muted">Today's light check ({html.escape(str(status.get('checked', 'not yet run')))}):</p>
<table><tr><th>Source</th><th>Answer</th></tr>{''.join(src_rows) or '<tr><td colspan=2>not yet run</td></tr>'}</table>
<p class="muted">Sources that need permission:</p>
<table><tr><th>Source</th><th>Permission</th><th>Pull</th></tr>{''.join(perm_rows)}</table>
<h2>Checks</h2>
<div class="card">Rebuild check ({rb_when or '-'}): {html.escape(rb)}<br>Privacy scan ({pv_when or '-'}): {html.escape(pv)}</div>
<h2>Recent runs</h2>
<table><tr><th>Date</th><th>Run</th><th>Sources</th><th>Server pushback</th><th>Log</th></tr>{recent or '<tr><td colspan=5>none yet</td></tr>'}</table>
<h2>Evaluations</h2>
<p>Kept private until the author has reviewed them; published with each report.</p>
"""
    return page("Run health - Internet Security Snapshot", body, "Built by snapshot.site from the run-reports branch.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["home", "check", "health"])
    ap.add_argument("--reports", type=Path, help="checkout of the run-reports branch (health)")
    ap.add_argument("--out", type=Path, default=SITE / "health" / "index.html")
    a = ap.parse_args(argv)
    if a.cmd == "home":
        (SITE / "index.html").write_text(home_html())
        print("wrote site/index.html")
        return 0
    if a.cmd == "check":
        ok = (SITE / "index.html").exists() and (SITE / "index.html").read_text() == home_html()
        print("site/index.html current" if ok else "site/index.html out of date (run: python -m snapshot.site home)")
        return 0 if ok else 1
    if not a.reports:
        ap.error("health needs --reports")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(health_html(a.reports))
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
