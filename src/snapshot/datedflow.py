"""The dated data-flow timeline (docs/diagrams/dated_flow.svg), drawn from the schedule.

Approved by the author on 29 Nov 2026 (docs/LOCK_READINESS.md section 9). Four lanes run across
the months: collect, hand check, publish and the two locks. Every date is read from
docs/schedule/schedule.yaml, and `python -m snapshot.schedule build` redraws it with the annual
plan and the calendar feed, so a moved date moves its mark; Checks fails if it is out of date.
If a schedule item named in EVENTS is renamed or its repeat changes, the build stops and says so.
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/diagrams/dated_flow.svg"
OUT_DARK = ROOT / "docs/diagrams/dated_flow-dark.svg"   # dark-theme copy (author, 24 Dec 2026)

# Dark theme (author, 24 Dec 2026: bold, bright text; no dark-green fills, so marks still to come
# are hollow rings with a bright outline and done marks are solid bright mint or coral).
DARK = {"#FFFFFF": "#0D1117", "#5F5E5A": "#E6EDF3", "#2C2C2A": "#FFFFFF", "#B4B2A9": "#3D444D",
        "#E1F5EE": "#0D1117", "#0F6E56": "#4ADEAA", "#1D9E75": "#4ADEAA", "#FAECE7": "#0D1117",
        "#993C1D": "#FF9A7A", "#D85A30": "#FF9A7A", "#F1EFE8": "#1C2128"}
START, END = dt.date(2026, 12, 1), dt.date(2027, 5, 1)
X0, X1 = 160, 640                      # x of START and END
TEAL, CORAL, GRAY = "#1D9E75", "#D85A30", "#5F5E5A"
FILL = {"teal": ("#E1F5EE", "#0F6E56"), "coral": ("#FAECE7", "#993C1D")}
# The author's travel with patchy internet (author, 28 Nov 2026); not a schedule item. Shaded only
# while it is still ahead or under way (24 Dec 2026: the past band made the drawing look stale).
AWAY = (dt.date(2026, 12, 7), dt.date(2026, 12, 18))

# lane, schedule id (or "id@YYYY-MM-DD" for one date of a repeating item), label, side, shape,
# horizontal nudge for the label. A label sits above (-18) or below (+22) its lane.
EVENTS = [
    ("Collect", "dry-run", "dry run", "above", "dot", 0),
    ("Collect", "dry-run-full", "full run", "below", "dot", 0),
    ("Collect", "pull-provisional@2027-01-01", "pilot", "above", "dot", 12),
    ("Collect", "pull-final@2027-02-01", "final", "above", "dot", 0),
    ("Collect", "pull-provisional@2027-04-01", "Q1", "above", "dot", 0),
    ("Collect", "pull-final@2027-05-01", "final", "below", "dot", -38),
    # ("Hand check", "dry-run-hand-check", ...): superseded, merged into the 22 Dec hand check (author, 6 Dec)
    ("Hand check", "dry-run-full-hand-check", "", "below", "dot", 0),
    ("Hand check", "hand-check-window@2027-01-04", "window", "above", "bar", 0),
    ("Hand check", "hand-check-window@2027-04-04", "window", "above", "bar", 0),
    ("Publish", "landing-page", "site live", "above", "dot", 6),
    ("Publish", "landing-flip", "page goes live", "below", "dot", 0),   # the flip moved to 30 Dec (author, 23 Dec 2026), then to 24 Dec (author, 24 Dec 2026)
    ("Publish", "pull-provisional@2027-01-01+1", "pilot", "above", "dot", 0),   # added 24 Dec 2026
    ("Publish", "pull-final@2027-02-01+1", "final report", "above", "dot", 22),
    ("Publish", "pull-provisional@2027-04-01+1", "Q1 report", "above", "dot", 52),
    ("Locks", "freeze-session", "decisions", "above", "dot", -11),
    ("Locks", "freeze", "core freeze", "below", "square", 21),
    ("Locks", "document-lock", "document lock", "above", "square", 0),
    ("Locks", "annual-review@2027-03-15", "plan review", "below", "dot", 0),
]
LANES = {"Collect": 94, "Hand check": 174, "Publish": 254, "Locks": 334}
BAR_DAYS = 24                                   # the hand-check window runs the 4th to the 28th


def schedule_dates() -> dict[str, dt.date]:
    items = yaml.safe_load((ROOT / "docs/schedule/schedule.yaml").read_text())
    items = items if isinstance(items, list) else items.get("items", [])
    out = {}
    for i in items:
        if isinstance(i, dict) and "id" in i and i.get("date"):
            d = i["date"]
            out[i["id"]] = d if isinstance(d, dt.date) else dt.date.fromisoformat(str(d)[:10])
    return out, {i["id"]: i for i in items if isinstance(i, dict) and "id" in i}


def resolve(ref: str, dates: dict, items: dict) -> dt.date:
    plus = 0
    if "+" in ref:
        ref, n = ref.split("+")
        plus = int(n)
    if "@" in ref:
        iid, day = ref.split("@")
        if iid not in items:
            raise SystemExit(f"schedule item {iid} not found")
        d = dt.date.fromisoformat(day)
        rep = items[iid].get("repeat") or {}
        if d.month not in rep.get("months", []) or d.day != rep.get("day"):
            raise SystemExit(f"{iid} does not repeat on {day}: the schedule changed, update EVENTS")
    else:
        if ref not in dates:
            raise SystemExit(f"schedule item {ref} has no date")
        d = dates[ref]
    return d + dt.timedelta(days=plus)


def x(d: dt.date) -> float:
    return round(X0 + (d - START).days * (X1 - X0) / (END - START).days, 1)


def fmt(d: dt.date) -> str:
    return f"{d.day} {d:%b}"


def build() -> str:
    dates, items = schedule_dates()
    t = lambda x_, y, s, anchor="middle", cls="ts": (
        f'<text x="{x_}" y="{y}" text-anchor="{anchor}" font-family="Helvetica, Arial, sans-serif" '
        f'font-size="{14 if cls == "th" else 12}" font-weight="{500 if cls == "th" else 400}" '
        f'fill="{"#2C2C2A" if cls == "th" else GRAY}">{s}</text>')
    S = ['<svg xmlns="http://www.w3.org/2000/svg" width="680" height="410" viewBox="0 0 680 410" role="img">',
         "<title>Dated data flow, December 2026 to May 2027</title>",
         "<desc>Collect, hand check, publish and the two locks, with every date from the study schedule.</desc>",
         '<rect width="680" height="410" fill="#FFFFFF"/>']
    # done marks are solid (author, 24 Dec 2026: the drawing "looks stale"): read from the schedule's
    # done field, so the drawing stays deterministic (no "today" line) and moves only with the schedule
    # a repeating item's occurrences are done up to its done_through date (author, 2 Jan 2027: the
    # pilot's collection and report still showed as open rings); one-off items use their done field
    def done(ref):
        if "@" not in ref and "+" not in ref:
            return bool((items.get(ref) or {}).get("done"))
        thru = (items.get(ref.split("@")[0]) or {}).get("done_through")
        return bool(thru) and resolve(ref, dates, items) <= (thru if isinstance(thru, dt.date) else dt.date.fromisoformat(str(thru)))
    away_ahead = any(not done(r) and resolve(r, dates, items) <= AWAY[1] for _, r, *_ in EVENTS)
    if away_ahead:
        S.append(f'<rect x="{x(AWAY[0])}" y="50" width="{round(x(AWAY[1]) - x(AWAY[0]), 1)}" height="300" fill="#F1EFE8"/>')
    m = START
    while m <= END:
        S.append(f'<line x1="{x(m)}" y1="50" x2="{x(m)}" y2="350" stroke="#B4B2A9" stroke-width="0.5" stroke-dasharray="3 3"/>')
        S.append(t(x(m), 38, f"{m:%b}"))
        m = (m.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    for lane, y in LANES.items():
        S.append(t(40, y + 5, lane, "start", "th"))
        S.append(f'<line x1="150" y1="{y}" x2="650" y2="{y}" stroke="{CORAL if lane == "Locks" else TEAL}" stroke-width="1" opacity="0.5"/>')
    pos = {}
    for lane, ref, label, side, shape, nudge in EVENTS:
        d = resolve(ref, dates, items)
        cx, y = x(d), LANES[lane]
        fill, stroke = FILL["coral" if lane == "Locks" else "teal"]
        if done(ref):
            fill = stroke
        if shape == "dot":
            S.append(f'<circle cx="{cx}" cy="{y}" r="6" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
        elif shape == "square":
            S.append(f'<rect x="{cx - 6}" y="{y - 6}" width="12" height="12" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
        else:
            w = round(x(d + dt.timedelta(days=BAR_DAYS)) - cx, 1)
            S.append(f'<rect x="{cx}" y="{y - 6}" width="{w}" height="12" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
            cx = round(cx + w / 2, 1)
        text = f"{fmt(d)} {label}".strip() if shape != "bar" else f"{d:%B}"
        anchor = "end" if cx + nudge > 620 else "middle"
        S.append(t(cx + nudge if anchor == "middle" else 640, y - 18 if side == "above" else y + 22, text, anchor))
        pos[ref] = (cx, y)
    for ref in ("pull-provisional@2027-01-01", "pull-provisional@2027-04-01"):
        cx, _ = pos[ref]
        S.append(f'<line x1="{cx}" y1="101" x2="{cx}" y2="246" stroke="{TEAL}" stroke-width="1" stroke-dasharray="3 3"/>')
    if away_ahead:
        S.append(t(round((x(AWAY[0]) + x(AWAY[1])) / 2, 1), 384,
                   f"Shaded: the author away, {AWAY[0].day}-{AWAY[1].day} {AWAY[1]:%b}"))
        S.append(t(500, 384, "Squares: the two locks"))
    else:
        S.append(t(340, 384, "Solid marks: done. Open marks: still to come. Squares: the two locks."))
    S.append(t(340, 402, "Every date drawn from docs/schedule/schedule.yaml"))
    S.append("</svg>")
    return "\n".join(S) + "\n"


def build_dark() -> str:
    """The same drawing in the dark palette, with bold text and thicker outlines."""
    import re
    svg = build()
    svg = re.sub("|".join(DARK), lambda m: DARK[m.group(0)], svg)
    return re.sub(r"(<svg[^>]*>)", r"\1<style>text{font-weight:600} circle,rect[rx]{stroke-width:2}</style>", svg, count=1)


def write() -> None:
    OUT.write_text(build())
    OUT_DARK.write_text(build_dark())


if __name__ == "__main__":
    write()
    print(f"wrote {OUT.relative_to(ROOT)}")
    sys.exit(0)
