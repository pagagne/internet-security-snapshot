"""The study's schedule as code (docs/schedule/schedule.yaml).

    python -m snapshot.schedule build        # write docs/ANNUAL_PLAN.md and docs/schedule/snapshot.ics
    python -m snapshot.schedule check        # exit 1 if those files are out of date
    python -m snapshot.schedule due [--date YYYY-MM-DD]   # JSON: issues to open, runs to start
    python -m snapshot.schedule act [--date ...] [--dry-run]   # open them / start them (needs gh)

The daily Schedule workflow (.github/workflows/schedule.yml) calls `due` and opens one GitHub
issue per author or Claude item when it falls due, and starts the workflow named by any GitHub
item with a `dispatch` block. Issues are the durable to-do list: any Claude session, or the
author, can see what is open without depending on a particular chat.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

import yaml

from .util import REPO_ROOT

SOURCE = REPO_ROOT / "docs/schedule/schedule.yaml"
ICS = REPO_ROOT / "docs/schedule/snapshot.ics"
REVIEWER_ICS = REPO_ROOT / "docs/schedule/reviewer.ics"   # the external reviewer's own feed
REVIEWER_JSON = REPO_ROOT / "site/reviewer/tasks.json"   # read by the reviewer's desk page
PLAN = REPO_ROOT / "docs/ANNUAL_PLAN.md"
# When the schedule last changed (author, 19 Nov 2026: the annual plan shows the date it was built
# from): "<sha256 of schedule.yaml> <YYYY-MM-DD>", rewritten by `build` only when the file changes.
STAMP = REPO_ROOT / "docs/schedule/schedule.stamp"
README = REPO_ROOT / "README.md"
BEGIN, END = "<!-- schedule:begin -->", "<!-- schedule:end -->"
OWNERS = ("author", "reviewer", "claude", "github")
OWNER_NAME = {"author": "Author", "reviewer": "External reviewer", "claude": "Claude", "github": "GitHub (automatic)"}
# Who is responsible, as shown at the start of every calendar title and in the plan's Who column
RESPONSIBLE = {"author": "Paul", "reviewer": "Reviewer", "claude": "Claude", "github": "GitHub"}
# Claude items open a day early (author, 12 Nov 2026): GitHub starts the daily Schedule run about
# 4 hours late, after the 08:32 ET work queue, so a same-day issue would wait a day.
DEFAULT_OPEN = {"author": 2, "reviewer": 0, "claude": 1, "github": 0}


# --- time zone: America/New_York without relying on system tz data ---------------------
def _nth_sunday(year: int, month: int, n: int) -> dt.date:
    d = dt.date(year, month, 1)
    d += dt.timedelta(days=(6 - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def ny_offset(day: dt.date, hour: int = 12) -> int:
    """UTC offset in hours for America/New_York (US rules since 2007)."""
    start = _nth_sunday(day.year, 3, 2)   # second Sunday in March, 02:00 local
    end = _nth_sunday(day.year, 11, 1)    # first Sunday in November, 02:00 local
    dst = (start < day < end) or (day == start and hour >= 2) or (day == end and hour < 2)
    return -4 if dst else -5


def to_utc(day: dt.date, hhmm: str, utc: bool) -> dt.datetime:
    h, m = map(int, hhmm.split(":"))
    t = dt.datetime(day.year, day.month, day.day, h, m)
    return t if utc else t - dt.timedelta(hours=ny_offset(day, h))


# --- loading and expanding -----------------------------------------------------------
def load(path: Path = SOURCE) -> list[dict]:
    items = yaml.safe_load(path.read_text())["items"]
    seen = set()
    for it in items:
        missing = {"id", "owner", "title"} - set(it)
        if missing:
            raise ValueError(f"{it.get('id', '?')}: missing {sorted(missing)}")
        if it["id"] in seen:
            raise ValueError(f"duplicate id {it['id']}")
        seen.add(it["id"])
        if it["owner"] not in OWNERS:
            raise ValueError(f"{it['id']}: owner must be one of {OWNERS}")
        if sum(k in it for k in ("date", "dates", "repeat")) != 1:
            raise ValueError(f"{it['id']}: give exactly one of date, dates or repeat")
        if "dispatch" in it and it["owner"] != "github":
            raise ValueError(f"{it['id']}: only github items can dispatch a workflow")
    return items


def _months(frm: str, until: str):
    y, m = map(int, frm.split("-"))
    uy, um = map(int, until.split("-"))
    while (y, m) <= (uy, um):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def expand(items: list[dict]) -> list[dict]:
    """One occurrence per date, sorted by date then owner."""
    out = []
    for it in items:
        if "date" in it:
            d = it["date"] if isinstance(it["date"], dt.date) else dt.date.fromisoformat(str(it["date"]))
            dates = [d]
        elif "dates" in it:
            dates = [d if isinstance(d, dt.date) else dt.date.fromisoformat(str(d)) for d in it["dates"]]
        else:
            r = it["repeat"]
            dates = [dt.date(y, m, r["day"]) for y, m in _months(str(r["from"]), str(r["until"])) if m in r["months"]]
        for d in dates:
            occ = {
                "uid": f"{it['id']}@{d.isoformat()}",
                "id": it["id"], "owner": it["owner"], "title": it["title"], "date": d,
                "details": " ".join(str(it.get("details", "")).split()),
                "time": it.get("time"), "utc": bool(it.get("utc")),
                "minutes": int(it.get("minutes", 30)), "days": int(it.get("days", 1)),
                "open": int(it.get("open", DEFAULT_OPEN[it["owner"]])),
                "dispatch": it.get("dispatch"),
                "feeds": list(it.get("feeds") or []),
                # Claude items belong to the primary chat unless marked `queue: true` (author,
                # 16 Nov 2026): the daily work queue sees only the public repository
                "primary": it["owner"] == "claude" and not it.get("queue"),
                # finished items stay in the calendar, marked done (author, 31 Oct 2026): a `done`
                # field (date or note), or the older "- done ..." in the title
                "done": str(it["done"]) if it.get("done") else ("yes" if re.search(r"\s-\s+done\b", it["title"]) else ""),
            }
            out.append(occ)
    return sorted(out, key=lambda o: (o["date"], o["time"] or "", OWNERS.index(o["owner"]), o["id"]))


# --- outputs -------------------------------------------------------------------------
def _ics_text(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> list[str]:
    out, b = [], line.encode()
    while len(b) > 75:
        cut = 75
        while (b[cut] & 0xC0) == 0x80:   # do not split a UTF-8 character
            cut -= 1
        out.append(b[:cut].decode())
        b = b" " + b[cut:]
    out.append(b.decode())
    return out


ALL_FEED = ("Internet Security Snapshot",
            "Every action item of the study: author, external reviewer, Claude and automatic GitHub runs. "
            "Source: docs/schedule/schedule.yaml in github.com/pagagne/internet-security-snapshot")
REVIEWER_FEED = ("Internet Security Snapshot: reviewer",
                 "The external reviewer's tasks and the project dates they depend on. "
                 "Source: docs/schedule/schedule.yaml in github.com/pagagne/internet-security-snapshot")


def reviewer_occ(occ: list[dict]) -> list[dict]:
    return [o for o in occ if o["owner"] == "reviewer" or "reviewer" in o["feeds"]]


REPO_URL = "https://github.com/pagagne/internet-security-snapshot"
PRIVATE_URL = "https://github.com/pagagne/snapshot-manual"   # exploratory/ lives there (31 Oct 2026)
DESK_URL = "https://pagagne.github.io/internet-security-snapshot/reviewer/"
_PATH = re.compile(r"(?<![\w/.:-])((?:docs|prereg|site|config|src|apps|tools|exploratory|\.github)/(?:[\w./-]*[\w/])?)")


def _linked(text: str) -> str:
    """Repository paths become full GitHub links, so they open from a calendar app."""
    def url(m):
        path = m.group(1)
        kind = "tree" if path.endswith("/") or "." not in path.rsplit("/", 1)[-1] else "blob"
        base = PRIVATE_URL if path.startswith("exploratory/") else REPO_URL   # private: opens for the author only
        return f"{base}/{kind}/main/{path.rstrip('/')}"
    return _PATH.sub(url, text)


def _description(o: dict) -> str:
    who, role = RESPONSIBLE[o["owner"]], OWNER_NAME[o["owner"]]
    parts = [f"Responsible: {who}" + ("" if role.lower().startswith(who.lower()) else f" ({role.lower()})"), _linked(o["details"])]
    if o["owner"] == "reviewer" or "reviewer" in o["feeds"]:
        parts.append(f"Reviewer's Desk (tasks, worksheets, second-coder rounds): {DESK_URL} (live from 4 Dec 2026)")
    parts.append(f"Source: {REPO_URL}/blob/main/docs/schedule/schedule.yaml")
    return "\n\n".join(parts)


def ics(occ: list[dict], feed: tuple[str, str] = ALL_FEED) -> str:
    name, desc = feed
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//internet-security-snapshot//schedule//EN",
         "CALSCALE:GREGORIAN", "METHOD:PUBLISH", f"X-WR-CALNAME:{_ics_text(name)}",
         f"X-WR-CALDESC:{_ics_text(desc)}", "X-WR-TIMEZONE:America/New_York"]
    for o in occ:
        tag = f"[{RESPONSIBLE[o['owner']]}]"
        L += ["BEGIN:VEVENT", f"UID:{o['uid']}@internet-security-snapshot", "DTSTAMP:20261024T000000Z"]
        if o["time"]:
            s = to_utc(o["date"], o["time"], o["utc"])
            e = s + dt.timedelta(minutes=o["minutes"])
            L += [f"DTSTART:{s:%Y%m%dT%H%M%SZ}", f"DTEND:{e:%Y%m%dT%H%M%SZ}"]
        else:
            L += [f"DTSTART;VALUE=DATE:{o['date']:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{o['date'] + dt.timedelta(days=o['days']):%Y%m%d}",
                  "TRANSP:TRANSPARENT"]
        mark = "\u2705 DONE " if o.get("done") else ""
        L += [f"SUMMARY:{_ics_text(f'{mark}{tag} Snapshot: ' + o['title'])}",
              f"DESCRIPTION:{_ics_text(_description(o))}",
              f"CATEGORIES:{OWNER_NAME[o['owner']]}", "END:VEVENT"]
    L.append("END:VCALENDAR")
    return "\r\n".join(x for line in L for x in _fold(line)) + "\r\n"


def _when(o: dict) -> str:
    d = f"{o['date']:%a %d %b %Y}"
    if o["days"] > 1:
        d += f" to {o['date'] + dt.timedelta(days=o['days'] - 1):%d %b}"
    if o["time"]:
        d += f", {o['time']} {'UTC' if o['utc'] else 'ET'}"
    return d


WORKFLOWS_DIR = REPO_ROOT / ".github/workflows"
_DOW = ["Sundays", "Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays"]


def _cron_words(expr: str) -> str:
    """Plain words for the cron forms the study uses (minute hour day month weekday, UTC)."""
    mi, hr, dom, mon, dow = expr.split()
    t = f"{int(hr):02d}:{int(mi):02d} UTC"
    w, s = (int(hr) - 5) % 24, (int(hr) - 4) % 24
    t += f" ({w:02d}:{int(mi):02d} ET in winter, {s:02d}:{int(mi):02d} in summer)"
    if dom == "*" and mon == "*" and dow == "*":
        return f"daily, {t}"
    if dom == "*" and mon == "*":
        return f"{', '.join(_DOW[int(d)] for d in dow.split(','))}, {t}"
    months = "every month" if mon == "*" else ", ".join(dt.date(2000, int(m), 1).strftime("%b") for m in mon.split(","))
    return f"day {dom}, {months}, {t}"


def workflow_timers(root: Path = WORKFLOWS_DIR) -> list[tuple[str, str, list[str]]]:
    """(workflow name, file, plain-word timers) for every workflow with a GitHub timer."""
    import re
    out = []
    for f in sorted(root.glob("*.yml")):
        text = f.read_text()
        crons = re.findall(r'cron:\s*"([^"]+)"', text)
        if not crons:
            continue
        m = re.search(r"^name:\s*(.+)$", text, re.M)
        out.append((m.group(1).strip().strip('"') if m else f.stem, f.name, [_cron_words(c) for c in crons]))
    return out


def schedule_hash() -> str:
    import hashlib
    return hashlib.sha256((REPO_ROOT / "docs/schedule/schedule.yaml").read_bytes()).hexdigest()


def schedule_changed_on() -> str:
    """Date of the schedule's last change, from the stamp (today if the stamp is missing or stale)."""
    if STAMP.exists():
        h, _, d = STAMP.read_text().strip().partition(" ")
        if h == schedule_hash():
            return d
    return dt.date.today().isoformat()


def plan(items: list[dict], occ: list[dict]) -> str:
    changed = dt.date.fromisoformat(schedule_changed_on())
    L = ["# Annual plan: every action item, by who does it", "",
         f"Built from the schedule as of {changed.day} {changed:%b %Y} (the date of its last change).", "",
         "Generated from `docs/schedule/schedule.yaml` by `python -m snapshot.schedule build`; do not edit by hand.",
         "The same items are in the calendar feeds `docs/schedule/snapshot.ics` (everything) and",
         "`docs/schedule/reviewer.ics` (the external reviewer's items), and each author or Claude item",
         "opens a GitHub issue when it falls due (label `schedule`, plus `owner:author` or `owner:claude`).", ""]
    L += ["## Automatic workflow timers", "",
          "Every workflow that GitHub starts on its own timer, read from `.github/workflows/` at build time "
          "(GitHub often starts timed runs hours late; what each one does: `docs/WORKFLOWS.md`). Runs started "
          "by the Schedule workflow on a given date are in the calendar below.", "",
          "| Workflow | File | Timer |", "|---|---|---|"]
    for name, fname, timers in workflow_timers():
        L.append(f"| {name} | `{fname}` | {'; '.join(timers)} |")
    L.append("")
    repeating = [it for it in items if "repeat" in it]
    L += ["## Every quarter and every month", "", "| Who | What | When |", "|---|---|---|"]
    for it in sorted(repeating, key=lambda i: (OWNERS.index(i["owner"]), min(i["repeat"]["months"]), i["repeat"]["day"])):
        r = it["repeat"]
        months = "every month" if len(r["months"]) == 12 else ", ".join(dt.date(2000, m, 1).strftime("%b") for m in r["months"])
        when = f"day {r['day']}, {months}, {r['from']} to {r['until']}"
        if it.get("days", 1) > 1:
            when += f" ({it['days']} days)"
        if it.get("time"):
            when += f", {it['time']} {'UTC' if it.get('utc') else 'ET'}"
        L.append(f"| {OWNER_NAME[it['owner']]} | {it['title']} | {when} |")
    L.append("")
    L += ["## Calendar: every dated item in order", "",
          "The same list as the calendar feeds, one row per occurrence (repeating items included).", "",
          "| When | Who is responsible | What |", "|---|---|---|"]
    for o in occ:
        L.append(f"| {_when(o)} | {RESPONSIBLE[o['owner']]} | {o['title']} |")
    L.append("")
    one_off = [o for o in occ if o["id"] not in {i["id"] for i in repeating}]
    for owner in OWNERS:
        L += [f"## {OWNER_NAME[owner]}: dated items", "", "| When | What | Details |", "|---|---|---|"]
        for o in [o for o in one_off if o["owner"] == owner]:
            L.append(f"| {_when(o)} | {o['title']} | {o['details'].replace('|', '/')} |")
        L.append("")
    return "\n".join(L)


CATCH_UP_DAYS = 6   # a missed daily run is made up for within this many days


def due(occ: list[dict], today: dt.date, catch_up: int = CATCH_UP_DAYS) -> dict:
    """Items whose issue should be open (or run started) by today, looking back `catch_up`
    days so a missed daily run loses nothing. The caller skips anything already done."""
    lo = today - dt.timedelta(days=catch_up)
    issues = [o for o in occ if o["owner"] in ("author", "claude")
              and lo <= o["date"] - dt.timedelta(days=o["open"]) <= today]
    runs = [o for o in occ if o["dispatch"] and lo <= o["date"] <= today]
    js = lambda o: {"uid": o["uid"], "owner": o["owner"], "title": o["title"], "when": _when(o),
                    "details": o["details"], "dispatch": o["dispatch"], "done": o.get("done", ""),
                    "primary": o.get("primary", False)}   # done kept (2 Nov 2026 fix); primary-chat label (16 Nov)
    return {"date": today.isoformat(), "issues": [js(o) for o in issues], "runs": [js(o) for o in runs]}


def dispatch_args(w: dict) -> list[str]:
    """GitHub CLI arguments that start workflow `w` ({workflow, inputs}).

    Workflows that contact anything outside the repository have no Run button (author, 29 Oct
    2026): they listen for a repository_dispatch event named after their file, with the inputs
    as client_payload. GitHub lets the Schedule workflow's own token start them this way.
    """
    import os
    repo = os.environ.get("GITHUB_REPOSITORY", "pagagne/internet-security-snapshot")
    event = w["workflow"].removesuffix(".yml")
    args = ["api", "-X", "POST", f"repos/{repo}/dispatches", "-f", f"event_type={event}"]
    for k, v in (w.get("inputs") or {}).items():
        args += ["-f", f"client_payload[{k}]={v}"]
    return args


MARKER = "<!-- schedule-uid: {} -->"


def issue_body(o: dict) -> str:
    return "\n\n".join([
        f"**When:** {o['when']}  \n**Who:** {OWNER_NAME[o['owner']]}"
        # the daily work queue was retired on 30 Nov 2026: every Claude item is the primary chat's
        + ("  \n**Primary chat**" if o["owner"] == "claude" else ""),
        o["details"],
        "Close this issue when it is done (or comment why it was skipped). Source: "
        "`docs/schedule/schedule.yaml`; how the study runs: `docs/OPERATIONS.md`.",
        MARKER.format(o["uid"]),
    ])


def act(today: dt.date, dry: bool = False, gh=None) -> list[str]:
    """Open the due issues and start the due runs, skipping any already done. `gh` runs a
    GitHub CLI command (list of args) and returns its stdout; injectable for tests."""
    import re
    import subprocess
    gh = gh or (lambda args: subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout)
    d = due(expand(load()), today)
    existing = gh(["issue", "list", "--label", "schedule", "--state", "all", "--limit", "1000", "--json", "body"])
    done = set(re.findall(r"<!-- schedule-uid: (\S+) -->", existing))
    log = []
    for o in d["issues"]:
        if o["uid"] in done or o.get("done"):
            continue
        args = ["issue", "create", "--title", f"[{OWNER_NAME[o['owner']]}] {o['title']} ({o['when']})",
                "--label", "schedule", "--label", f"owner:{o['owner']}", "--body", issue_body(o)]
        if o.get("primary"):
            args += ["--label", "primary-chat"]
        log.append("open " + o["uid"])
        if not dry:
            gh(args)
    for o in d["runs"]:
        if o["uid"] in done or o.get("done"):
            continue
        w = o["dispatch"]
        log.append(f"run {o['uid']} ({w['workflow']})")
        if not dry:
            gh(dispatch_args(w))
            url = gh(["issue", "create", "--title", f"[GitHub] Started: {o['title']} ({o['when']})", "--label", "schedule",
                      "--label", "owner:github", "--body", issue_body(o) + "\n\nStarted automatically by the Schedule workflow."]).strip()
            gh(["issue", "close", url, "--comment", "Run started; see the Actions tab for its result."])
    return log


def load_milestones(path: Path = SOURCE) -> list[dict]:
    return yaml.safe_load(path.read_text()).get("milestones") or []


def _dates(ds: list[dt.date]) -> str:
    """1 Dec 2026; 1 Jan / 1 Feb 2027; 21 Dec 2026 / 4 Jan 2027."""
    if len({d.year for d in ds}) == 1:
        return " / ".join(f"{d.day} {d:%b}" for d in ds) + f" {ds[0].year}"
    return " / ".join(f"{d.day} {d:%b %Y}" for d in ds)


def readme_table(occ: list[dict], milestones: list[dict]) -> str:
    by_uid = {o["uid"]: o for o in occ}
    by_id: dict[str, list[dict]] = {}
    for o in occ:
        by_id.setdefault(o["id"], []).append(o)
    rows = []
    for m in milestones:
        if "when" in m:
            when, key = str(m["when"]), dt.datetime.strptime(str(m["when"]), "%d %b %Y").date()
        else:
            ds = []
            for ref in m["at"]:
                if ref in by_uid:
                    ds.append(by_uid[ref]["date"])
                elif len(by_id.get(ref, [])) == 1:
                    ds.append(by_id[ref][0]["date"])
                else:
                    raise ValueError(f"milestone '{m['text']}': no single occurrence '{ref}'")
            text = _dates(ds)
            if len(m["at"]) == 1:
                o = by_uid.get(m["at"][0]) or by_id[m["at"][0]][0]
                if o["days"] > 1:
                    end = o["date"] + dt.timedelta(days=o["days"] - 1)
                    text = (f"{o['date'].day}-{end.day} {end:%b %Y}" if end.month == o["date"].month
                            else f"{o['date'].day} {o['date']:%b} - {end.day} {end:%b %Y}")
            when, key = m.get("prefix", "") + text + m.get("suffix", ""), ds[0]
        rows.append((key, f"| {when} | {m['text']} |"))
    rows.sort(key=lambda r: r[0])
    return "\n".join(["| Date | Milestone |", "|---|---|", *(r for _, r in rows)])


def news_events(occ: list[dict], milestones: list[dict]) -> list[tuple[dt.date, str]]:
    """Dated plain headlines for the news line (author, 6 Nov 2026): each milestone's `news`
    (one per date), plus an automatic headline for every quarterly report not already listed."""
    by_uid = {o["uid"]: o for o in occ}
    by_id: dict[str, list[dict]] = {}
    for o in occ:
        by_id.setdefault(o["id"], []).append(o)
    ev: list[tuple[dt.date, str]] = []
    for m in milestones:
        heads = m.get("news") or m["text"]
        if "when" in m:
            ev.append((dt.datetime.strptime(str(m["when"]), "%d %b %Y").date(), heads if isinstance(heads, str) else heads[0]))
            continue
        heads = [heads] * len(m["at"]) if isinstance(heads, str) else heads
        for ref, h in zip(m["at"], heads):
            o = by_uid.get(ref) or by_id[ref][0]
            ev.append((o["date"], h))
    taken = {d for d, _ in ev}
    for o in occ:
        if o["id"] in ("pull-provisional", "pull-final") and o["date"] not in taken:
            q = o["date"] - dt.timedelta(days=1 if o["id"] == "pull-provisional" else 32)
            name = f"Q{(q.month - 1) // 3 + 1} {q.year}"
            ev.append((o["date"], f"{name} results published (" +
                       ("first look)" if o["id"] == "pull-provisional" else "final version)")))
    return sorted(ev)


def readme(text: str, table: str) -> str:
    if BEGIN not in text or END not in text:
        raise ValueError(f"README.md needs {BEGIN} and {END} around the schedule table")
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{BEGIN}\n<!-- Generated from docs/schedule/schedule.yaml (milestones); edit there, then run python -m snapshot.schedule build. -->\n{table}\n{END}{tail}"


def _flow_out():
    from .datedflow import OUT
    return OUT


def _flow_out_dark():
    from .datedflow import OUT_DARK
    return OUT_DARK


def _flow_svg_dark() -> bytes:
    from .datedflow import build_dark
    return build_dark().encode()


def _flow_svg() -> bytes:
    from .datedflow import build as build_flow
    return build_flow().encode()


def build() -> tuple[str, str]:
    items = load()
    occ = expand(items)
    return plan(items, occ), ics(occ)


def build_reviewer_ics() -> str:
    return ics(reviewer_occ(expand(load())), REVIEWER_FEED)


def build_reviewer_json() -> str:
    """The reviewer's tasks for site/reviewer/index.html (same occurrences as reviewer.ics)."""
    rows = []
    for o in reviewer_occ(expand(load())):
        end = o["date"] + dt.timedelta(days=o["days"] - 1)
        title = o["title"].removeprefix("Optional - ")
        rows.append({"uid": o["uid"], "title": title[:1].upper() + title[1:],
                     "optional": o["title"].startswith("Optional"), "who": RESPONSIBLE[o["owner"]],
                     "start": o["date"].isoformat(), "end": end.isoformat(), "when": _when(o),
                     "minutes": o["minutes"] if o["time"] else None, "details": o["details"]})
    return json.dumps({"source": "docs/schedule/schedule.yaml", "tasks": rows}, indent=1) + "\n"


def readme_paths() -> list[Path]:
    """README.md before the flip; the landing source and results.md after it (24 Dec 2026; snapshot.pages)."""
    from .pages import pages_with
    return pages_with(REPO_ROOT, BEGIN)


def readme_path() -> Path:
    return readme_paths()[0]


def build_readme(path: Path | None = None) -> str:
    return readme((path or readme_path()).read_text(), readme_table(expand(load()), load_milestones()))


def whats_due(occ: list[dict], today: dt.date, days: int = 14) -> str:
    """Plain list of the next `days` days by owner, for the project doc claude/WHATS-DUE.md.

    Added 16 Nov 2026 after the first handover test: a chat that cannot attach the repositories
    (for example on claude.ai) reads this project doc to say what is due. The primary chat
    refreshes it with every morning report.
    """
    end = today + dt.timedelta(days=days)
    who = {"author": "Paul (author)", "claude": "Claude", "reviewer": "Reviewer", "github": "GitHub (automatic)"}
    L = [f"# What's due: {today:%a %d %b %Y} to {end:%a %d %b %Y}", "",
         "Written by the primary chat from docs/schedule/schedule.yaml (refreshed with each morning",
         f"report; this copy {today:%d %b %Y}). Open GitHub issues and the latest session log come first",
         "when you can reach them. Items marked done are left out.", ""]
    for owner in ("author", "claude", "github"):
        rows = [o for o in occ if today <= o["date"] <= end and o["owner"] == owner and not o["done"]]
        L.append(f"## {who[owner]}")
        L.append("")
        L += [f"- {_when(o)}: {o['title']}" + ""
              for o in rows] or ["- nothing scheduled"]
        L.append("")
    return "\n".join(L)


def load_away(path: Path = SOURCE) -> list[dict]:
    """The author's away periods (top-level `away:` in schedule.yaml; added 14 Dec 2026)."""
    out = []
    for a in yaml.safe_load(path.read_text()).get("away") or []:
        out.append({"from": dt.date.fromisoformat(str(a["from"])),
                    "to": dt.date.fromisoformat(str(a["to"])), "note": a.get("note", "")})
    return out


FACTS_START, FACTS_END = "<!-- schedule:start -->", "<!-- schedule:end -->"


def facts_block(occ: list[dict], milestones: list[dict], away: list[dict], today: dt.date) -> str:
    """The schedule-driven part of CURRENT_FACTS.md: away status, the next milestones and the
    author's items for two weeks. Rebuilt from docs/schedule/schedule.yaml with every morning
    report (author, 14 Dec 2026: the facts page is tied to the schedule, not edited by hand)."""
    L = [FACTS_START, f"## From the schedule (rebuilt {today:%d %b %Y} from docs/schedule/schedule.yaml)", ""]
    now = [a for a in away if a["from"] <= today <= a["to"]]
    soon = [a for a in away if today < a["from"] <= today + dt.timedelta(days=30)]
    if now:
        L += [f"- Author away until {a['to']:%a %d %b %Y}" + (f": {a['note']}" if a["note"] else "") for a in now]
    else:
        L.append("- Author available (no away period today).")
    L += [f"- Author away {a['from']:%d %b} to {a['to']:%d %b %Y}" + (f": {a['note']}" if a["note"] else "")
          for a in soon]
    by_uid = {o["uid"]: o for o in occ}
    by_id: dict[str, list[dict]] = {}
    for o in occ:
        by_id.setdefault(o["id"], []).append(o)
    ms = []
    for m in milestones:
        if "when" in m:
            d = dt.datetime.strptime(str(m["when"]), "%d %b %Y").date()
        else:
            ds = [o["date"] for ref in m["at"]
                  for o in ([by_uid[ref]] if ref in by_uid else by_id.get(ref, [])[:1])]
            ds = [x for x in ds if x >= today]
            if not ds:
                continue
            d = min(ds)
        if d >= today:
            ms.append((d, m["text"]))
    ms.sort()
    L += ["", "Next milestones:", ""] + [f"- {d:%a %d %b %Y}: {t}" for d, t in ms[:8]]
    end = today + dt.timedelta(days=14)
    mine = [o for o in occ if today <= o["date"] <= end and o["owner"] == "author" and not o["done"]]
    L += ["", "The author's items, next two weeks:", ""]
    L += [f"- {_when(o)}: {o['title']}" for o in mine] or ["- none"]
    L += ["", FACTS_END]
    return "\n".join(L)


def update_facts(path: Path, today: dt.date) -> bool:
    """Replace the block between the schedule markers in `path`; True if the file changed."""
    text = path.read_text()
    i, j = text.index(FACTS_START), text.index(FACTS_END) + len(FACTS_END)
    new = text[:i] + facts_block(expand(load()), load_milestones(), load_away(), today) + text[j:]
    if new != text:
        path.write_text(new)
    return new != text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build"); sub.add_parser("check")
    d = sub.add_parser("due"); d.add_argument("--date")
    w = sub.add_parser("whats-due"); w.add_argument("--date"); w.add_argument("--days", type=int, default=14)
    f = sub.add_parser("facts"); f.add_argument("file"); f.add_argument("--date")
    x = sub.add_parser("act"); x.add_argument("--date"); x.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "whats-due":
        today = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(dt.timezone.utc).date()
        print(whats_due(expand(load()), today, a.days))
        return 0
    if a.cmd == "facts":
        today = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(dt.timezone.utc).date()
        print("updated" if update_facts(Path(a.file), today) else "unchanged")
        return 0
    if a.cmd in ("due", "act"):
        today = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(dt.timezone.utc).date()
        if a.cmd == "due":
            print(json.dumps(due(expand(load()), today), indent=2))
        else:
            for line in act(today, dry=a.dry_run) or ["nothing due"]:
                print(line)
        return 0
    md, cal = build()
    if a.cmd == "build":
        h = schedule_hash()
        if not STAMP.exists() or STAMP.read_text().split(" ")[0] != h:
            STAMP.write_text(f"{h} {dt.date.today().isoformat()}\n")
            md, cal = build()
        PLAN.write_text(md + "\n")
        ICS.write_bytes(cal.encode())
        REVIEWER_ICS.write_bytes(build_reviewer_ics().encode())
        REVIEWER_JSON.parent.mkdir(parents=True, exist_ok=True)
        REVIEWER_JSON.write_text(build_reviewer_json())
        for p in readme_paths():
            p.write_text(build_readme(p))
        from .pages import sync_blocks             # results.md after the flip (24 Dec 2026)
        sync_blocks(REPO_ROOT, BEGIN, END)
        from .datedflow import write as write_flow   # dated data-flow diagram (29 Nov 2026), light and dark (24 Dec 2026)
        write_flow()
        from .refs import run as stamp_refs   # every marked date in the documents follows (snapshot.refs)
        moved = stamp_refs(REPO_ROOT, write=True)
        print(f"wrote {PLAN.relative_to(REPO_ROOT)}, {ICS.relative_to(REPO_ROOT)} and the reviewer feed and the README schedule table"
              + (f"; updated {len(moved)} marked dates in the documents" if moved else ""))
        return 0
    if not STAMP.exists() or STAMP.read_text().split(" ")[0] != schedule_hash():
        print("out of date: docs/schedule/schedule.stamp (run: python -m snapshot.schedule build)")
        return 1
    stale = [p for p, want in ((PLAN, (md + "\n").encode()), (ICS, cal.encode()), (REVIEWER_ICS, build_reviewer_ics().encode()), (REVIEWER_JSON, build_reviewer_json().encode()), (_flow_out(), _flow_svg()), (_flow_out_dark(), _flow_svg_dark())) + tuple((p, build_readme(p).encode()) for p in readme_paths())
             if not p.exists() or p.read_bytes() != want]
    from .pages import stale_blocks
    stale += [REPO_ROOT / n for n in stale_blocks(REPO_ROOT, BEGIN, END)]
    if stale:
        print("out of date: " + ", ".join(str(p.relative_to(REPO_ROOT)) for p in stale) + " (run: python -m snapshot.schedule build)")
        return 1
    print("schedule outputs are current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
