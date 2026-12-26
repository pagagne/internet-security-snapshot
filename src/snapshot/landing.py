"""The landing page's two pictures (author's request and decisions, 31 Oct 2026).

1. Status banner: one small square per core data source. Green: it answered the daily check;
   red: it answered with an error or not at all; sources whose terms or keys rule out a daily
   check (ransomware.live, VulnCheck) show their result at the last quarterly pull, marked with a
   dot, read from that pull's manifest (gray only if none can be read; author, 26 Dec 2026); outlined: awaiting access (permission
   granted, but the study cannot collect it yet; author, 26 Dec 2026). Drawn by the Source status workflow once a day and
   saved on the run-reports branch (landing/), so main gets no daily commits. Each check is one
   light request that reads only the first bytes. The picture carries its check time, because a
   stopped workflow would otherwise leave old colours looking fresh.
2. Coverage ring: every kind of data the study needs, one slice each, sized by the measures it
   feeds (3 x core indicators + 1 x exploratory measures), coloured when actually collected and
   gray when missing. Drawn from config/coverage.yaml into docs/landing/ (kept current by a test).

GitHub shows README pictures but strips styles and scripts, so both are SVG files, each in a
light and a dark version chosen with <picture>.

  python -m snapshot.landing build           the rings (docs/landing/coverage-{core,exploratory}-{light,dark}.svg)
  python -m snapshot.landing check           fails if the ring is out of date
  python -m snapshot.landing status --out D  check the sources; write D/banner-{light,dark}.svg, status.json
  python -m snapshot.landing capture --label L --store S [--banner D]   dated snapshot + roll-up
  python -m snapshot.landing rollup --store S                          rebuild S/CHANGES.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
import time
from html import escape
from pathlib import Path

import yaml

from .util import _repo_root

CONFIG = "config/coverage.yaml"
OUT_DIR = "docs/landing"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
THEMES = {
    "light": {"text": "#1f2328", "muted": "#59636e", "core": "#1D9E75", "companion": "#7F77DD",
              "missing": "#d0d7de", "gap": "#ffffff", "ok": "#1a7f37", "error": "#cf222e",
              "unchecked": "#d0d7de", "outline": "#8c959f", "bg_dot": "#ffffff"},
    "dark": {"text": "#e6edf3", "muted": "#9198a1", "core": "#1D9E75", "companion": "#7F77DD",
             "missing": "#3d444d", "gap": "#0d1117", "ok": "#3fb950", "error": "#f85149",
             "unchecked": "#3d444d", "outline": "#9198a1", "bg_dot": "#0d1117"},
}


def load(root: Path | None = None) -> dict:
    return yaml.safe_load(((root or _repo_root()) / CONFIG).read_text())


RINGS = {   # author, 31 Oct 2026: core and exploratory data in separate rings, never combined
    "core": {"title": "Core data: the eight pre-registered indicators", "fill": "core",
             "size": "Slice size: how many of the eight core indicators the data feeds."},
    "exploratory": {"title": "Exploratory data: the companion measures (X1-X31)", "fill": "companion",
                    "size": "Slice size: how many exploratory measures the data feeds."},
}


def weight(piece: dict, ring: str | None = None) -> int:
    """Slice size. ring='core': core indicators fed; ring='exploratory': exploratory measures fed;
    no ring: both (3 per core indicator, 1 per exploratory measure), used to spot changes."""
    core = sum(1 for m in piece["measures"] if m.startswith("I"))
    expl = len(piece["measures"]) - core
    return core if ring == "core" else expl if ring == "exploratory" else 3 * core + expl


def ring_pieces(pieces: list[dict], ring: str) -> list[dict]:
    return [p for p in pieces if weight(p, ring)]


def share(p: dict) -> float:
    """How much of a slice is in hand: collected true = 1, "partial" = 0.5 (one of its two halves
    collected; author, 26 Dec 2026), otherwise 0."""
    return 0.5 if p.get("collected") == "partial" else 1.0 if p.get("collected") is True else 0.0


def collected_share(pieces: list[dict], ring: str | None = None) -> int:
    ps = ring_pieces(pieces, ring) if ring else pieces
    tot = sum(weight(p, ring) for p in ps)
    return round(100 * sum(weight(p, ring) * share(p) for p in ps) / tot)


def ring_svg(all_pieces: list[dict], theme: str, ring: str = "core") -> str:
    c = THEMES[theme]
    spec = RINGS[ring]
    pieces = ring_pieces(all_pieces, ring)
    cx, cy = 150, 172
    r, ri = 130, 62
    tot = sum(weight(p, ring) for p in pieces)
    a = -math.pi / 2
    out = []
    for i, p in enumerate(pieces, 1):
        b = a + 2 * math.pi * weight(p, ring) / tot
        pt = lambda t, R: (cx + R * math.cos(t), cy + R * math.sin(t))
        large = 1 if b - a > math.pi else 0
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pt(a, r), pt(b, r), pt(b, ri), pt(a, ri)
        fill = c[spec["fill"]] if p["collected"] else c["missing"]
        op = ' fill-opacity="0.45"' if share(p) == 0.5 else ""
        d = (f'M{x0:.2f} {y0:.2f}A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}'
             f'A{ri} {ri} 0 {large} 0 {x3:.2f} {y3:.2f}Z')
        if op:                                   # partly collected: half-strength colour over the gray
            out.append(f'<path d="{d}" fill="{c["missing"]}"/>')
        out.append(f'<path d="{d}" fill="{fill}"{op} stroke="{c["gap"]}" stroke-width="2">'
                   f'<title>{i}. {escape(p["name"])}{" (partly collected)" if op else ""}</title></path>')
        if b - a > 0.16:
            tx, ty = pt((a + b) / 2, (r + ri) / 2)
            ink = "#ffffff" if p["collected"] else c["muted"]
            out.append(f'<text x="{tx:.1f}" y="{ty + 4:.1f}" text-anchor="middle" font-size="11" fill="{ink}">{i}</text>')
        a = b
    out.append(f'<text x="{cx}" y="{cy + 2}" text-anchor="middle" font-size="26" font-weight="600" fill="{c["text"]}">'
               f'{collected_share(all_pieces, ring)}%</text>')
    out.append(f'<text x="{cx}" y="{cy + 22}" text-anchor="middle" font-size="12" fill="{c["muted"]}">collected</text>')
    out.insert(0, f'<text x="0" y="18" font-size="15" font-weight="600" fill="{c["text"]}">{escape(spec["title"])}</text>')
    # legend: two columns
    rows = len(pieces) if len(pieces) <= 10 else math.ceil(len(pieces) / 2)
    for i, p in enumerate(pieces):
        col, row = divmod(i, rows)
        x, y = 315 + col * 245, 52 + row * 20
        fill = c[spec["fill"]] if p["collected"] else c["missing"]
        ink = c["text"] if p["collected"] else c["muted"]
        op = ' fill-opacity="0.45"' if share(p) == 0.5 else ""
        under = f'<rect x="{x}" y="{y - 10}" width="11" height="11" rx="2" fill="{c["missing"]}"/>' if op else ""
        out.append(under + f'<rect x="{x}" y="{y - 10}" width="11" height="11" rx="2" fill="{fill}"{op}/>'
                   f'<text x="{x + 17}" y="{y}" font-size="12" fill="{ink}">{i + 1}. {escape(p["name"])}</text>')
    ly = max(52 + rows * 20 + 10, 52 + 200)
    keys = [("collected", spec["fill"], ""), ("missing", "missing", "")]
    if any(share(p) == 0.5 for p in pieces):
        keys.insert(1, ("partly collected", spec["fill"], ' fill-opacity="0.45"'))
    for k, (lab, key, op) in enumerate(keys):
        x = 315 + k * 140
        under = f'<rect x="{x}" y="{ly - 9}" width="10" height="10" rx="2" fill="{c["missing"]}"/>' if op else ""
        out.append(under + f'<rect x="{x}" y="{ly - 9}" width="10" height="10" rx="2" fill="{c[key]}"{op}/>'
                   f'<text x="{x + 15}" y="{ly}" font-size="11" fill="{c["muted"]}">{lab}</text>')
    out.append(f'<text x="315" y="{ly + 18}" font-size="11" fill="{c["muted"]}">{spec["size"]}</text>')
    h = max(320, ly + 30)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" viewBox="0 0 800 {h}" '
            f'font-family="{FONT}" role="img" aria-label="{escape(spec["title"])}: {collected_share(all_pieces, ring)}% collected">'
            + "".join(out) + "</svg>\n")


def gaps_text(pieces: list[dict], ring: str) -> str:
    """What is still gray in one ring and why (author, 23 Dec 2026: "under each ring on the landing
    page there should be a short description of the missing fields and why the data is not being
    filled yet"). Built from the `why` of each uncollected slice in config/coverage.yaml."""
    missing = [p for p in ring_pieces(pieces, ring) if share(p) < 1]
    if not missing:
        return "Every slice of this ring is collected."
    L = ["Still gray, and why:", ""]
    L += [f"- **{p['name']}**: {p.get('why', 'not collected yet.')}" for p in missing]
    return "\n".join(L)


WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
         "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def datasets_text(pieces: list[dict]) -> str:
    """The Mission's list of core datasets, from config/coverage.yaml (author, 24 Dec 2026: "This is a
    very important section and must be dynamic if the study changes"): collected first, then the
    rest, each with its `blurb`; the counts follow the file."""
    core = [p for p in pieces if p.get("tier") == "core"]
    have = [p for p in core if p.get("collected")]
    rest = [p for p in core if not p.get("collected")]
    w = lambda n: WORDS[n] if n < len(WORDS) else str(n)
    def item(n, p):
        b = p.get("blurb") or p["name"]
        label, _, text = b.partition(": ")
        return f"{n}. **{label}:** {text}" if text else f"{n}. {b}"
    L = [f"The study tracks {w(len(core))} core datasets. "
         + (f"All {w(len(core))} are collected now:" if not rest else
            f"{w(len(have)).capitalize()} {'is' if len(have) == 1 else 'are'} collected now:"), ""]
    L += [item(i, p) for i, p in enumerate(have, 1)]
    if rest:
        L += ["", f"{w(len(rest)).capitalize()} {'is' if len(rest) == 1 else 'are'} not collected automatically yet "
              "(why is listed under the rings below):", ""]
        L += [item(i, p) for i, p in enumerate(rest, len(have) + 1)]
    return "\n".join(L)


def _blocks(pieces: list[dict]) -> list[tuple[str, str, str]]:
    """Every generated block in the landing text: (start marker, end marker, text)."""
    out = [(f"<!-- gaps:{r}:start -->", f"<!-- gaps:{r}:end -->", gaps_text(pieces, r)) for r in RINGS]
    out.append(("<!-- datasets:start -->", "<!-- datasets:end -->", datasets_text(pieces)))
    return out


def readme_with_gaps(text: str, pieces: list[dict]) -> str:
    for start, end, body in _blocks(pieces):
        if start in text and end in text:
            a, b = text.index(start) + len(start), text.index(end)
            text = text[:a] + "\n" + body + "\n" + text[b:]
    return text


def build(root: Path | None = None) -> dict[str, str]:
    root = root or _repo_root()
    pieces = load(root)["pieces"]
    files = {f"{OUT_DIR}/coverage-{ring}-{t}.svg": ring_svg(pieces, t, ring) for ring in RINGS for t in THEMES}
    from .pages import PAGES, SOURCE, source_path, synced   # the landing source after the flip (24 Dec 2026)
    readme = source_path(root)
    if readme.exists() and ("<!-- gaps:" in readme.read_text() or "<!-- datasets:" in readme.read_text()):
        src = readme_with_gaps(readme.read_text(), pieces)
        files[str(readme.relative_to(root))] = src
        if (root / SOURCE).exists():                # copy the lists onto the public README too
            for n in PAGES:
                page = root / n
                if page.exists() and ("<!-- gaps:" in page.read_text() or "<!-- datasets:" in page.read_text()):
                    text = page.read_text()
                    for start, end, _ in _blocks(pieces):
                        new = synced(root, page, start, end, src)
                        text = _splice(text, new, start, end)
                    if text != page.read_text():
                        files[n] = text
    return files


def _splice(text: str, other: str, a: str, b: str) -> str:
    """text with the block between markers a and b taken from `other`."""
    if a not in text or a not in other:
        return text
    i, j = text.index(a), text.index(b) + len(b)
    k, l = other.index(a), other.index(b) + len(b)
    return text[:i] + other[k:l] + text[j:]


# ---- daily status -------------------------------------------------------------------------

def ping(src: dict, timeout: float = 30) -> dict:
    """One light request: read the status and the first bytes only."""
    import requests
    from .collect.http import UA, note_status
    ua = os.environ.get(src["ua_env"], "") if src.get("ua_env") else UA
    if src.get("ua_env") and not ua:
        return {"state": "unchecked", "detail": f"{src['ua_env']} not set"}
    for attempt in (1, 2):
        try:
            with requests.get(src["url"], headers={"User-Agent": ua}, timeout=timeout, stream=True) as r:
                note_status(src["url"], r.status_code)
                next(r.iter_content(512), b"")
                if r.status_code < 400:
                    return {"state": "ok", "code": r.status_code}
                res = {"state": "error", "code": r.status_code}
        except Exception as e:  # noqa: BLE001
            res = {"state": "error", "detail": type(e).__name__}
        if attempt == 1:
            time.sleep(5)
    return res


def banner_svg(sources: list[dict], results: dict, checked: str, theme: str) -> str:
    c = THEMES[theme]
    per_row, w = 5, 152
    out = [f'<text x="0" y="16" font-size="14" font-weight="600" fill="{c["text"]}">Core data sources</text>',
           f'<text x="760" y="16" text-anchor="end" font-size="11" fill="{c["muted"]}">checked {escape(checked)}</text>']
    for i, s in enumerate(sources):
        row, col = divmod(i, per_row)
        x, y = col * w, 44 + row * 26
        if s.get("pending"):
            sq = f'<rect x="{x + 0.75}" y="{y - 11.25}" width="11.5" height="11.5" rx="2" fill="none" stroke="{c["outline"]}" stroke-width="1.5"/>'
            ink = c["muted"]
        else:
            r = results.get(s["name"], {})
            state = r.get("state", "unchecked")
            sq = f'<rect x="{x}" y="{y - 12}" width="13" height="13" rx="2" fill="{c[state]}"/>'
            if r.get("at_pull"):            # result at the last pull, not today's check (26 Dec 2026)
                sq += f'<circle cx="{x + 6.5}" cy="{y - 5.5}" r="2.4" fill="{c["bg_dot"]}"/>'
            ink = c["text"] if state != "unchecked" else c["muted"]
        out.append(sq + f'<text x="{x + 20}" y="{y}" font-size="12" fill="{ink}">{escape(s["name"])}</text>')
    ly = 44 + math.ceil(len(sources) / per_row) * 26 + 4
    pulled = sorted({r["at_pull"] for r in results.values() if r.get("at_pull")})
    legend = [("answered today", "ok", False), ("error", "error", False)]
    if pulled:
        d = dt.date.fromisoformat(pulled[-1])
        legend.append((f"result at the last pull, {d.day} {d:%b}", "ok", True))
    if any(r.get("state") == "unchecked" for r in results.values()):
        legend.append(("checked at each pull", "unchecked", False))
    x = 0
    for lab, key, dot in legend:
        out.append(f'<rect x="{x}" y="{ly - 9}" width="10" height="10" rx="2" fill="{c[key]}"/>'
                   + (f'<circle cx="{x + 5}" cy="{ly - 4}" r="1.9" fill="{c["bg_dot"]}"/>' if dot else "")
                   + f'<text x="{x + 15}" y="{ly}" font-size="11" fill="{c["muted"]}">{lab}</text>')
        x += 30 + int(len(lab) * 6.2)
    out.append(f'<rect x="{x + 0.75}" y="{ly - 8.25}" width="8.5" height="8.5" rx="2" fill="none" stroke="{c["outline"]}" stroke-width="1.5"/>'
               f'<text x="{x + 15}" y="{ly}" font-size="11" fill="{c["muted"]}">awaiting access</text>')
    h = ly + 8
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="780" height="{h}" viewBox="-10 0 780 {h}" '
            f'font-family="{FONT}" role="img" aria-label="Core data source status, checked {escape(checked)}">'
            + "".join(out) + "</svg>\n")


def last_pull(root: Path | None = None) -> dict:
    """Each source's result at the most recent quarterly pull (dry runs included), read from the
    pull's manifest on the run-reports branch: {source key: "ok" | "error"} plus "_date".
    For sources that are not contacted daily (author, 26 Dec 2026: ransomware.live and VulnCheck
    looked missing in gray although they collected fine). Empty if the branch cannot be read."""
    import subprocess
    root = root or _repo_root()
    git = lambda *a: subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, check=True).stdout
    try:
        subprocess.run(["git", "fetch", "-q", "origin", "+run-reports:refs/remotes/origin/run-reports"], cwd=root, capture_output=True, check=False)
        names = git("ls-tree", "-r", "--name-only", "origin/run-reports", "reports/").split("\n")
        manifests = sorted(n for n in names if re.search(r"^reports/\d{4}-\d\d-\d\dT\d{4}Z-run\d+/manifest-[^/]+\.json$", n))
        if not manifests:
            return {}
        man = json.loads(git("show", f"origin/run-reports:{manifests[-1]}"))
    except (subprocess.CalledProcessError, ValueError, OSError):
        return {}
    res = {"_date": manifests[-1].split("/")[1][:10]}
    for f in man.get("files", []):
        if f.get("status") == "ok":
            res[f["source"]] = "ok"
        else:
            res.setdefault(f["source"], "error")
    return res


def status(out: Path, now: dt.datetime | None = None, pause: float = 2.0) -> dict:
    sources = load()["sources"]
    now = now or dt.datetime.now(dt.timezone.utc)
    results = {}
    pull = last_pull() if any(s.get("ping") is False for s in sources) else {}
    for s in sources:
        if s.get("pending"):
            results[s["name"]] = {"state": "pending"}
            continue
        if s.get("ping") is False:
            got = pull.get(s.get("pull_key", ""))
            results[s["name"]] = ({"state": got, "at_pull": pull["_date"]} if got else
                                  {"state": "unchecked", "detail": "checked at each quarterly pull, not daily"})
            continue
        results[s["name"]] = ping(s)
        time.sleep(pause)
    checked = now.strftime("%Y-%m-%d %H:%M UTC")
    out.mkdir(parents=True, exist_ok=True)
    for t in THEMES:
        (out / f"banner-{t}.svg").write_text(banner_svg(sources, results, checked, t))
    (out / "status.json").write_text(json.dumps({"checked": checked, "results": results}, indent=1) + "\n")
    return results


# ---- dated snapshots and the roll-up (author, 31 Oct 2026) ---------------------------------
# The landing page changes often, so its state is captured at the cutover, the pilot run and
# each quarterly run, with a roll-up of what changed (the annual one closes the year). Kept on
# the run-reports branch beside the daily banner (<store> = landing/): snapshots/<day>-<label>/
# and CHANGES.md, so main gets no automatic commits.


def capture(label: str, banner_dir: Path | None, day: str, store: Path, root: Path | None = None) -> Path:
    """Copy the ring, its config and (when given) the day's banner and status into
    <store>/snapshots/<day>-<label>/ with a summary.md."""
    import shutil
    root = root or _repo_root()
    d = store / "snapshots" / f"{day}-{label}"
    d.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (d / "captured.txt").write_text(stamp + "\n")   # shown in CHANGES.md (author, 19 Nov 2026)
    for f in (root / OUT_DIR).glob("coverage-*.svg"):
        shutil.copy2(f, d / f.name)
    shutil.copy2(root / CONFIG, d / "coverage.yaml")
    status_line = "Banner: not available for this capture."
    if banner_dir and (banner_dir / "status.json").exists():
        for f in ("banner-light.svg", "banner-dark.svg", "status.json"):
            shutil.copy2(banner_dir / f, d / f)
        st = json.loads((d / "status.json").read_text())
        counts = {}
        for v in st["results"].values():
            counts[v["state"]] = counts.get(v["state"], 0) + 1
        status_line = (f"Banner checked {st['checked']}: " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) + ".")
    cfg = yaml.safe_load((d / "coverage.yaml").read_text())
    pieces = cfg["pieces"]
    L = [f"# Landing-page snapshot: {label}, {day}", "", f"Captured {stamp}.", "",
         f"Data collected: core **{collected_share(pieces, 'core')}%**, exploratory "
         f"**{collected_share(pieces, 'exploratory')}%** (two separate rings). " + status_line, "",
         "![Core ring](coverage-core-light.svg)", "", "![Exploratory ring](coverage-exploratory-light.svg)", ""]
    if (d / "banner-light.svg").exists():
        L += ["![Source status banner](banner-light.svg)", ""]
    L += ["| # | Data | Collected | Core indicators fed | Exploratory measures fed |", "|---|---|---|---|---|"]
    L += [f"| {i} | {p['name']} | {'partly' if share(p) == 0.5 else 'yes' if p['collected'] else 'no'} | {weight(p, 'core')} | {weight(p, 'exploratory')} |"
          for i, p in enumerate(pieces, 1)]
    (d / "summary.md").write_text("\n".join(L) + "\n")
    return d


def _snapshots(store: Path) -> list[Path]:
    base = store / "snapshots"
    return sorted(p for p in base.iterdir() if (p / "coverage.yaml").exists()) if base.exists() else []


def captured_at(snap: Path) -> str:
    """When a snapshot was taken: captured.txt (from 19 Nov 2026), else the banner check time
    recorded with it, else its date."""
    f = snap / "captured.txt"
    if f.exists():
        return f.read_text().strip()
    st = snap / "status.json"
    if st.exists():
        try:
            return json.loads(st.read_text())["checked"] + " (banner check)"
        except (ValueError, KeyError):
            pass
    return snap.name[:10]


def snapshot_plan(today: dt.date) -> tuple[list[tuple[dt.date, str]], list[tuple[dt.date, str]]]:
    """(overdue, upcoming) landing snapshots from the schedule: (date, label)."""
    from . import schedule as S
    rows = [(o["date"], (o.get("dispatch") or {}).get("inputs", {}).get("label", o["id"]))
            for o in S.expand(S.load()) if str(o["id"]).startswith("landing-snapshot")]
    return ([r for r in rows if r[0] < today], [r for r in sorted(rows) if r[0] >= today])


def current_text(store: Path, cfg: dict, status: dict, today: dt.date) -> list[str]:
    """Today against the last snapshot, written daily by Source status (author, 24 Dec 2026: CHANGES.md
    looked stale between snapshots, "we need a method of ensuring it will not moving forward")."""
    snaps = _snapshots(store)
    L = ["", f"## Today ({today:%d %b %Y}) compared with the last snapshot", ""]
    st = status.get("results", {})
    now = (f"Core {collected_share(cfg['pieces'], 'core')}%, exploratory "
           f"{collected_share(cfg['pieces'], 'exploratory')}% collected")
    if snaps:
        last = snaps[-1]
        lcfg = yaml.safe_load((last / "coverage.yaml").read_text())
        lst = json.loads((last / "status.json").read_text())["results"] if (last / "status.json").exists() else {}
        d = _diff((lcfg, lst), (cfg, st))
        L.append(f"{now} (at {last.name}: core {collected_share(lcfg['pieces'], 'core')}%, exploratory "
                 f"{collected_share(lcfg['pieces'], 'exploratory')}%). " + (d if d and d != "No change." else "No change since then."))
    else:
        L.append(now + ".")
    seen = {p.name.split("-", 3)[-1] for p in snaps}
    overdue, upcoming = snapshot_plan(today)
    missed = [f"{lab} ({d:%d %b %Y})" for d, lab in overdue if lab not in seen]
    if missed:
        L += ["", "**Overdue snapshot:** " + ", ".join(missed) + ". Capture it with the Landing snapshot workflow."]
    if upcoming:
        d, lab = upcoming[0]
        L += ["", f"Next scheduled snapshot: {lab}, {d:%d %b %Y}. This section is rewritten every day."]
    return L


def rollup_text(store: Path, current: tuple[dict, dict, dt.date] | None = None) -> str:
    snaps = _snapshots(store)
    from .docdates import fmt
    L = ["# Landing page: what changed between snapshots", "",
         f"*Updated {fmt(current[2] if current else dt.date.today())}*", "",   # author, 24 Dec 2026
         "Generated by `python -m snapshot.landing rollup` from `snapshots/` beside this file (author's request, "
         "31 Oct 2026: capture the landing page at the cutover, the pilot run and every quarterly run, with an "
         "annual roll-up). Do not edit by hand.", "",
         "| Snapshot | Captured | Core collected | Exploratory collected | Sources answered | Change from the previous snapshot |",
         "|---|---|---|---|---|---|"]
    prev = None
    years: dict[str, list[tuple[str, dict, dict]]] = {}
    for s in snaps:
        cfg = yaml.safe_load((s / "coverage.yaml").read_text())
        st = json.loads((s / "status.json").read_text())["results"] if (s / "status.json").exists() else {}
        ok = sum(v["state"] == "ok" for v in st.values())
        checked = sum(v["state"] != "pending" for v in st.values())
        L.append(f"| [{s.name}](snapshots/{s.name}/summary.md) | {captured_at(s)} | {collected_share(cfg['pieces'], 'core')}% | "
                 f"{collected_share(cfg['pieces'], 'exploratory')}% | "
                 f"{f'{ok} of {checked}' if st else '-'} | {_diff(prev, (cfg, st)) if prev else 'first snapshot'} |")
        prev = (cfg, st)
        years.setdefault(s.name[:4], []).append((s.name, cfg, st))
    for y, items in sorted(years.items()):
        if len(items) > 1:
            (a_name, a_cfg, a_st), (b_name, b_cfg, b_st) = items[0], items[-1]
            L += ["", f"## {y} roll-up: {a_name} to {b_name}", "",
                  f"Core {collected_share(a_cfg['pieces'], 'core')}% to {collected_share(b_cfg['pieces'], 'core')}%, exploratory "
                  f"{collected_share(a_cfg['pieces'], 'exploratory')}% to {collected_share(b_cfg['pieces'], 'exploratory')}%. "
                  + _diff((a_cfg, a_st), (b_cfg, b_st))]
    if len(snaps) > 1:
        first, last = years[min(years)][0], years[max(years)][-1]
        L += ["", f"## Whole study so far: {first[0]} to {last[0]}", "",
              f"Core {collected_share(first[1]['pieces'], 'core')}% to {collected_share(last[1]['pieces'], 'core')}%, exploratory "
              f"{collected_share(first[1]['pieces'], 'exploratory')}% to {collected_share(last[1]['pieces'], 'exploratory')}%. "
              + _diff((first[1], first[2]), (last[1], last[2]))]
    if current:
        L += current_text(store, *current)
    return "\n".join(L) + "\n"


def _diff(a, b) -> str:
    (acfg, ast), (bcfg, bst) = a, b
    ap = {p["name"]: p for p in acfg["pieces"]}
    bp = {p["name"]: p for p in bcfg["pieces"]}
    out = []
    got = [n for n in bp if bp[n]["collected"] and not ap.get(n, {}).get("collected")]
    lost = [n for n in bp if not bp[n]["collected"] and ap.get(n, {}).get("collected")]
    added = [n for n in bp if n not in ap]
    dropped = [n for n in ap if n not in bp]
    reweighted = [n for n in bp if n in ap and weight(bp[n]) != weight(ap[n])]
    for lab, xs in (("now collected", got), ("no longer collected", lost), ("new", added),
                    ("removed", dropped), ("measures changed", reweighted)):
        if xs:
            out.append(f"{lab}: {', '.join(xs)}")
    moved = [f"{k} {ast.get(k, {}).get('state', '-')} to {v['state']}" for k, v in bst.items()
             if ast and ast.get(k, {}).get("state") != v["state"]]
    if moved:
        out.append("sources: " + ", ".join(moved))
    s = "; ".join(out) + "." if out else "no change."
    return s[0].upper() + s[1:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build"); sub.add_parser("check")
    st = sub.add_parser("status"); st.add_argument("--out", required=True, type=Path)
    cp = sub.add_parser("capture"); cp.add_argument("--label", required=True)
    cp.add_argument("--banner", type=Path); cp.add_argument("--date")
    cp.add_argument("--store", required=True, type=Path)
    ru = sub.add_parser("rollup"); ru.add_argument("--store", required=True, type=Path)
    ru.add_argument("--current", action="store_true",
                    help="add today's state against the last snapshot (daily, from Source status); exit 3 if a scheduled snapshot is overdue")
    a = ap.parse_args(argv)
    root = _repo_root()
    if a.cmd == "capture":
        import re
        if not re.fullmatch(r"[a-z0-9-]{1,40}", a.label):
            print("label: lower-case letters, digits and hyphens only"); return 2
        day = a.date or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
        d = capture(a.label, a.banner, day, a.store, root)
        (a.store / "CHANGES.md").write_text(rollup_text(a.store))
        print(f"captured {d.name}; CHANGES.md updated")
        return 0
    if a.cmd == "rollup":
        cur = None
        if a.current:
            today = dt.datetime.now(dt.timezone.utc).date()
            stf = a.store / "status.json"
            cur = (load(root), json.loads(stf.read_text()) if stf.exists() else {}, today)
        text = rollup_text(a.store, cur)
        (a.store / "CHANGES.md").write_text(text)
        print("CHANGES.md updated")
        if "**Overdue snapshot:**" in text:
            print("::error::a scheduled landing snapshot is overdue (see CHANGES.md)")
            return 3
        return 0
    if a.cmd == "status":
        res = status(a.out)
        bad = [k for k, v in res.items() if v["state"] == "error"]
        print(f"{sum(v['state'] == 'ok' for v in res.values())} answered, {len(bad)} errors"
              + (f": {', '.join(bad)}" if bad else ""))
        return 0
    files = build(root)
    if a.cmd == "build":
        for f, text in files.items():
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            (root / f).write_text(text)
        ps = load(root)["pieces"]
        print(f"rings: core {collected_share(ps, 'core')}%, exploratory {collected_share(ps, 'exploratory')}% collected; {len(files)} files (README gap lists included)")
        return 0
    stale = [f for f, text in files.items() if not (root / f).exists() or (root / f).read_text() != text]
    if stale:
        print("out of date: " + ", ".join(stale) + " (run python -m snapshot.landing build)")
        return 1
    print("landing pictures current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
