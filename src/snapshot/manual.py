"""Assembles "The Snapshot", the study's single manual (author's request, 29 Oct 2026).

Every document listed in config/manual.yaml is copied in full, in order, under its part. Each
document's own headings move down two levels (part = level 1, document = level 2), links to
other repository files become full GitHub links, and pictures point back to docs/. The result,
docs/manual/THE_SNAPSHOT.md, is generated: never edit it by hand. Checks fails if it is stale.

The single file is too large for GitHub to display (about 770 KB, 30 Oct 2026), so the build
also writes a GitHub copy split into parts (author's request, 30 Oct 2026): docs/manual/parts/,
one file per part, split further at document boundaries when a part is larger than MAX_FILE,
and docs/manual/README.md, a contents page with one dropdown per part linking to each section.
The manual is kept as Markdown only (author's decision, 31 Oct 2026). None of these outputs is committed: the manual is
part of the report and stays private until then (author's decision, 30 Oct 2026); the Manual
publish workflow copies them to the private repository pagagne/snapshot-manual.

  python -m snapshot.manual build
  python -m snapshot.manual check
"""
from __future__ import annotations

import argparse
import glob
import os
import functools
import re
import subprocess
import sys
import datetime as dt
from pathlib import Path

import yaml

from .util import _repo_root

CONFIG = "config/manual.yaml"
REPO_URL = "https://github.com/pagagne/internet-security-snapshot/blob/main/"
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")


def load(root: Path) -> dict:
    return yaml.safe_load((root / CONFIG).read_text())


PRIVATE = "exploratory/"   # kept in the private repository pagagne/snapshot-manual (author, 31 Oct 2026)
PRIVATE_URL = "https://github.com/pagagne/snapshot-manual/blob/main/"


def _source(d: str) -> str:
    return f"*Source: [`{d}`]({PRIVATE_URL if d.startswith(PRIVATE) else REPO_URL}{d})*"


def expand(root: Path, patterns: list[str]) -> list[str]:
    out = []
    for p in patterns:
        hits = sorted(Path(x).relative_to(root).as_posix() for x in glob.glob(str(root / p)))
        if not hits and p.startswith(PRIVATE) and not os.environ.get("SNAPSHOT_REQUIRE_PRIVATE"):
            continue   # private exploratory work: absent from the public checkout (author, 31 Oct 2026)
        if not hits:
            raise FileNotFoundError(f"{CONFIG}: nothing matches {p}")
        out += [h for h in hits if h not in out]
    return out


def all_docs(root: Path, cfg: dict) -> list[str]:
    return [d for part in cfg["parts"] for d in expand(root, part["docs"])]


def _anchor(path: str) -> str:
    return "doc-" + re.sub(r"[^a-z0-9]+", "-", path.lower()).strip("-")


GH_LINK = re.compile(r"\]\(([^)#\s]*)#doc-")
IMG = re.compile(r'(<img\b[^>]*?\bsrc=")([^"]+)"')


def _fix_links(text: str, src: str, out_dir: str, included: set[str], where=None) -> str:
    """where(doc) gives the file a manual section lives in, for the split GitHub copy
    (None: everything is in one file)."""
    base = Path(src).parent

    def sub(m):
        bang, label, target = m.groups()
        if re.match(r"^[a-z]+:|^#|^mailto:", target):
            return m.group(0)
        path, _, frag = target.partition("#")
        resolved = Path(base, path).as_posix()
        resolved = re.sub(r"(^|/)\./", r"\1", resolved)
        while "/../" in "/" + resolved:
            resolved = re.sub(r"[^/]+/\.\./", "", resolved, count=1)
        if bang:                                   # picture: keep it local, relative to the manual
            rel = Path(*([".."] * len(Path(out_dir).parts)), resolved).as_posix()
            return f"![{label}]({rel})"
        if resolved in included and not frag:
            return f"[{label}]({where(resolved) if where else ''}#{_anchor(resolved)})"
        base_url = PRIVATE_URL if resolved.startswith(PRIVATE) else REPO_URL   # private files live in the private repository
        return f"[{label}]({base_url}{resolved}{'#' + frag if frag else ''})"
    def img(m):                                    # HTML pictures (<img src="...">), e.g. the README timeline
        target = m.group(2)
        if re.match(r"^[a-z]+:|^/|^#", target):
            return m.group(0)
        resolved = Path(base, target).as_posix()
        resolved = re.sub(r"(^|/)\./", r"\1", resolved)
        while "/../" in "/" + resolved:
            resolved = re.sub(r"[^/]+/\.\./", "", resolved, count=1)
        rel = Path(*([".."] * len(Path(out_dir).parts)), resolved).as_posix()
        return f'{m.group(1)}{rel}"'
    return IMG.sub(img, LINK.sub(sub, text))


def _shift_headings(text: str, by: int = 2) -> str:
    out, fence = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and re.match(r"^#{1,6} ", line):
            hashes = len(line) - len(line.lstrip("#"))
            line = "#" * min(6, hashes + by) + line[hashes:]
        out.append(line)
    return "\n".join(out)


def _chapters(text: str) -> list[str]:
    """A document's chapters: its level-2 headings, outside code blocks (author, 11 Nov 2026)."""
    out, fence = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and line.startswith("## "):
            out.append(re.sub(r"[*_`]", "", line[3:]).strip())
    return out


def _chapter_anchor(path: str, k: int) -> str:
    return f"{_anchor(path)}-c{k}"


def _mark_chapters(text: str, path: str) -> str:
    """Put an anchor before each level-2 heading so the contents can link to it."""
    out, fence, k = [], False, 0
    for line in text.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and line.startswith("## "):
            k += 1
            out += [f'<a id="{_chapter_anchor(path, k)}"></a>', ""]
        out.append(line)
    return "\n".join(out)


def _numbers(parts) -> dict[str, str]:
    """Document numbers: part.document, e.g. 4.1 (author, 11 Nov 2026)."""
    return {d: f"{i}.{j}" for i, (_, docs) in enumerate(parts, 1) for j, d in enumerate(docs, 1)}


def _contents_entry(root: Path, d: str, num: str, href_doc: str, href_ch) -> list[str]:
    text = (root / d).read_text()
    L = [f"  - {num} [{_title(text, d)}]({href_doc}) (`{d}`)"]
    for k, ch in enumerate(_chapters(text), 1):
        L.append(f"    - {num}.{k} [{ch}]({href_ch(k)})")
    return L


# Files that cannot carry a title of their own (the project instructions are pasted into the
# Claude project settings word for word): the manual names them here (26 Dec 2026).
NAMED = {"PROJECT_INSTRUCTIONS.md": "Project instructions (pasted into the Claude project settings; first-line rule of 26 Dec 2026)"}


def _title(text: str, path: str) -> str:
    m = re.search(r"^# (.+)$", text, re.M)
    if m:
        return m.group(1).strip()
    return NAMED.get(Path(path).name, path)


def build_text(root: Path | None = None) -> str:
    root = root or _repo_root()
    cfg = load(root)
    out_dir = str(Path(cfg["output"]).parent)
    parts = [(p["name"], expand(root, p["docs"])) for p in cfg["parts"]]
    included = {d for _, docs in parts for d in docs}
    L = [f"# {cfg['title']}", "", f"**{cfg['subtitle']}**", "",
         "Generated from the study's documents by `python -m snapshot.manual build` (config: "
         f"`{CONFIG}`). Do not edit this file: change the source document and rebuild. Each "
         "section names its source file; the repository is the single source of truth.", "",
         "## Contents", ""]
    nums = _numbers(parts)
    L += ["Documents are numbered part.document; each document's chapters are listed under it, and its "
          "title carries the date of its last change.", ""]
    for name, docs in parts:
        L.append(f"- **{name}**")
        for d in docs:
            L += _contents_entry(root, d, nums[d], f"#{_anchor(d)}", lambda k, d=d: f"#{_chapter_anchor(d, k)}")
    L.append("")
    for name, docs in parts:
        L += ["", f"# {name}", ""]
        for d in docs:
            L.append(_section(root, d, out_dir, included, None, nums[d]))
    return "\n".join(L).rstrip() + "\n"


MAX_FILE = 300_000      # bytes; GitHub stops displaying larger Markdown files
PARTS_DIR = "docs/manual/parts"
INDEX = "docs/manual/README.md"


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:48].strip("-")


def _stamp(root: Path, d: str) -> str:
    w = _doc_changed(str(root), d)
    return f" Last changed: {w:%d %b %Y, %H:%M} UTC." if w else ""


def _section(root: Path, d: str, out_dir: str, included: set[str], where, num: str = "") -> str:
    text = (root / d).read_text().strip()
    title = _title(text, d)
    body = re.sub(r"^# .+\n?", "", text, count=1, flags=re.M) if text.startswith("# ") else text
    body = _mark_chapters(body, d)
    return "\n".join(["", f'<a id="{_anchor(d)}"></a>', "", f"## {(num + ' ') if num else ''}{title}", "",
                      _source(d) + _stamp(root, d), "",
                      _shift_headings(_fix_links(body, d, out_dir, included, where)).strip(), ""])


@functools.lru_cache(maxsize=None)
def _doc_changed(root: str, d: str):
    """(UTC datetime, path) of the last commit that changed one document, or None."""
    try:
        real = (Path(root) / d).resolve()      # follows the exploratory link into the private clone
        repo = str(real.parent)
        if subprocess.run(["git", "-C", repo, "rev-parse", "--is-shallow-repository"],
                          capture_output=True, text=True, check=True).stdout.strip() == "true":
            return None
        iso = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cI", "--", real.name],
                             capture_output=True, text=True, check=True).stdout.strip()
        return dt.datetime.fromisoformat(iso).astimezone(dt.timezone.utc) if iso else None
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def _last_changed(root: Path, docs: list[str]) -> str:
    """When the newest of these documents last changed, from git (author's request, 29 Nov 2026:
    a time stamp on every part and every document). Empty when git history is unavailable."""
    found = [(w, d) for d in docs if (w := _doc_changed(str(root), d))]
    if not found:
        return ""
    best, which = max(found)
    return f"{best:%d %b %Y, %H:%M} UTC (`{which}`)"

def build_parts(root: Path | None = None) -> dict[str, str]:
    """The GitHub copy: {path: text} for every part file and the contents page."""
    root = root or _repo_root()
    cfg = load(root)
    parts = [(p["name"], expand(root, p["docs"])) for p in cfg["parts"]]
    included = {d for _, docs in parts for d in docs}
    nums = _numbers(parts)
    # pass 1: sizes, to group documents into files under MAX_FILE
    plan = []          # (part index, part name, [docs])
    for i, (name, docs) in enumerate(parts, 1):
        group, size = [], 0
        for d in docs:
            n = len(_section(root, d, PARTS_DIR, included, lambda x: "").encode())
            if group and size + n > MAX_FILE:
                plan.append((i, name, group)); group, size = [], 0
            group.append(d); size += n
        plan.append((i, name, group))
    files = []
    for i, name, group in plan:
        same = [g for g in plan if g[0] == i]
        k = same.index((i, name, group)) + 1
        suffix = f"-{k}" if len(same) > 1 else ""
        files.append((f"{PARTS_DIR}/{i:02d}-{_slug(name)}{suffix}.md", name, group, k, len(same)))
    home = {d: Path(f).name for f, _, g, _, _ in files for d in g}
    out = {}
    for n, (f, name, group, k, of) in enumerate(files):
        me = Path(f).name
        where = lambda d, me=me: "" if home[d] == me else home[d]
        nav = ["[Contents](../README.md)"]
        if n:
            nav.insert(0, f"[← Previous]({Path(files[n - 1][0]).name})")
        if n + 1 < len(files):
            nav.append(f"[Next →]({Path(files[n + 1][0]).name})")
        head = name + (f" (file {k} of {of})" if of > 1 else "")
        L = [f"# {head}", "", " · ".join(nav), "",
             f"*Part of [{cfg['title']}](../README.md), generated by `python -m snapshot.manual build`; do not edit.*", ""]
        stamp = _last_changed(root, group)
        if stamp:
            L[-1:-1] = ["", f"**Last changed:** {stamp}. Each document below carries its own stamp under its title."]
        L += [_section(root, d, PARTS_DIR, included, where, nums[d]) for d in group]
        L += ["", " · ".join(nav), ""]
        out[f] = "\n".join(L).rstrip() + "\n"
    I = [f"# {cfg['title']}", "", f"**{cfg['subtitle']}**", "",
         "![Cover](cover.jpg)", "",
         "**Read the manual here.** Open a part below to see its sections; each link goes straight to "
         "that section, and every document shows when it last changed. This copy is rebuilt within "
         "minutes of any change, split into parts so GitHub can display each one (author's request, "
         "30 Oct 2026). Private until the report is published.", "",
         "*Other copies, not for reading:* the whole manual as one file, `THE_SNAPSHOT.md` in this "
         "folder, is too large for GitHub to display; open it from the file list and use **Download raw "
         "file** if you need it in one piece. The Google Drive copy (Snapshot-backup, manual) is a "
         "backup refreshed on Sundays and the 3rd of each month; Drive shows it as plain text without "
         "working links. Generated by `python -m snapshot.manual build`; do not edit. Documents are "
         "numbered part.document, each with its chapters.", ""]
    for i, (name, docs) in enumerate(parts, 1):
        stamp = _last_changed(root, docs)
        when = f"; last changed {stamp.split(' (')[0]}" if stamp else ""
        I += ["<details>", f"<summary><b>{name}</b> ({len(docs)} sections{when})</summary>", ""]
        for d in docs:
            I += [ln[2:] for ln in _contents_entry(root, d, nums[d], f"parts/{home[d]}#{_anchor(d)}",
                                                    lambda k, d=d: f"parts/{home[d]}#{_chapter_anchor(d, k)}")]
        I += ["", "</details>", ""]
    out[INDEX] = "\n".join(I).rstrip() + "\n"
    # GitHub renames every id to "user-content-<id>" and maps plain #links with a script that the
    # GitHub mobile app does not run, so link to the renamed ids directly (author, 29 Nov 2026).
    return {f: GH_LINK.sub(r"](\1#user-content-doc-", txt) for f, txt in out.items()}


def unlisted(root: Path | None = None) -> list[str]:
    """Markdown files in the repository that are neither in the manual nor excluded."""
    import subprocess
    root = root or _repo_root()
    cfg = load(root)
    try:
        files = subprocess.run(["git", "ls-files", "*.md"], cwd=root, capture_output=True, text=True,
                               check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):   # no git (the analysis container): walk the tree
        skip = {".git", "data", "build", "research-out", "__pycache__", ".venv"}
        files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*.md")
                       if not skip & set(p.relative_to(root).parts) and ".egg-info" not in str(p)
                       and not any(x.startswith(".") for x in p.relative_to(root).parts))
    import fnmatch
    known = set(all_docs(root, cfg)) | set(cfg.get("excluded", {}))
    patterns = [k for k in cfg.get("excluded", {}) if "*" in k]   # e.g. reports/*.md (24 Dec 2026)
    return [f for f in files if f not in known and not f.startswith(("tests/", "docs/manual/"))
            and not any(fnmatch.fnmatch(f, pat) for pat in patterns)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "check"])
    a = ap.parse_args(argv)
    root = _repo_root()
    out = root / load(root)["output"]
    text = build_text(root)
    if a.cmd == "build":
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
        parts = build_parts(root)
        pdir = root / PARTS_DIR
        pdir.mkdir(parents=True, exist_ok=True)
        for old in pdir.glob("*.md"):
            if f"{PARTS_DIR}/{old.name}" not in parts:
                old.unlink()
        for f, t in parts.items():
            (root / f).write_text(t)
        print(f"{out.relative_to(root)}: {len(text.split()):,} words; GitHub copy in {len(parts) - 1} part files")
        return 0
    missing = unlisted(root)
    if missing:
        print("Not in the manual (add to config/manual.yaml, or to `excluded` with a reason): " + ", ".join(missing))
        return 1
    build_parts(root)   # must build; the outputs are private and never committed (author, 30 Oct 2026)
    print("manual builds; every document is listed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
