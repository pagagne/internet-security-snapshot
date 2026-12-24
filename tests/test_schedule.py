"""The schedule (docs/schedule/schedule.yaml) is valid, its outputs are current, and the
daily job opens each issue once."""
import datetime as dt
import json

from snapshot import schedule as S


def test_items_valid_and_unique():
    items = S.load()
    assert len({i["id"] for i in items}) == len(items)
    assert all(i["owner"] in S.OWNERS for i in items)
    occ = S.expand(items)
    assert len({o["uid"] for o in occ}) == len(occ)


def test_outputs_current():
    plan, ics = S.build()
    assert S.main(["check"]) == 0, "run: python -m snapshot.schedule build"
    assert S.PLAN.read_text() == plan + "\n"
    assert ics.count("BEGIN:VEVENT") == len(S.expand(S.load()))


def test_dst_offsets():
    assert S.ny_offset(dt.date(2026, 7, 1)) == -4
    assert S.ny_offset(dt.date(2026, 12, 1)) == -5
    assert S.to_utc(dt.date(2026, 11, 12), "10:00", False).hour == 15


def test_dry_run_dispatched_on_1_dec():
    d = S.due(S.expand(S.load()), dt.date(2026, 12, 1), catch_up=0)
    runs = [o for o in d["runs"] if o["uid"].startswith("dry-run@")]
    assert runs and runs[0]["dispatch"]["workflow"] == "quarterly-pull.yml"


def test_catch_up_after_missed_days():
    occ = S.expand(S.load())
    late = S.due(occ, dt.date(2026, 12, 4))       # three days after the dry run
    assert any(o["uid"].startswith("dry-run@") for o in late["runs"])
    gone = S.due(occ, dt.date(2026, 12, 1) + dt.timedelta(days=S.CATCH_UP_DAYS + 1))
    assert not any(o["uid"].startswith("dry-run@") for o in gone["runs"])


def test_act_is_idempotent():
    calls, bodies = [], []

    def gh(args):
        calls.append(args)
        if args[:2] == ["issue", "list"]:
            return json.dumps([{"body": b} for b in bodies])
        if args[:2] == ["issue", "create"]:
            bodies.append(args[args.index("--body") + 1])
            return "https://github.com/x/y/issues/1\n"
        return ""

    day = dt.date(2027, 1, 1)   # the 1 Dec dry run is marked done since 24 Dec 2026; the pilot pull is not
    first = S.act(day, gh=gh)
    assert first and any(l.startswith("run ") for l in first)
    n = len(calls)
    assert S.act(day, gh=gh) == []                 # second run: nothing new
    assert all(c[:2] == ["issue", "list"] for c in calls[n:])


def test_readme_schedule_generated():
    assert S.readme_path().read_text() == S.build_readme(), "run: python -m snapshot.schedule build"
    table = S.readme_table(S.expand(S.load()), S.load_milestones())
    assert "| 1 Dec 2026 | Dry run" in table
    assert "| 1 Jan / 1 Feb 2027 |" in table


def test_reviewer_feed_and_no_reviewer_issues():
    occ = S.expand(S.load())
    rev = S.reviewer_occ(occ)
    assert rev and all(o["owner"] == "reviewer" or "reviewer" in o["feeds"] for o in rev)
    assert S.REVIEWER_ICS.read_text().count("BEGIN:VEVENT") == len(rev)
    for day in (dt.date(2027, 4, 3), dt.date(2027, 4, 29)):
        assert not any(o["owner"] == "reviewer" for o in S.due(occ, day)["issues"])


def _events(text):
    return [e.split("END:VEVENT")[0] for e in text.split("BEGIN:VEVENT")[1:]]


def test_feeds_in_sync():
    """Every entry in the reviewer's feed is byte-for-byte the same entry in the full feed."""
    full = set(_events(S.ICS.read_text()))
    rev = _events(S.REVIEWER_ICS.read_text())
    assert rev and all(e in full for e in rev)
    assert all(any(f"SUMMARY:[{who}]" in e or f"SUMMARY:\u2705 DONE [{who}]" in e for who in S.RESPONSIBLE.values()) for e in full)
    assert any("SUMMARY:\u2705 DONE [" in e for e in full)     # finished items stay, marked done (31 Oct 2026)


def test_reviewer_desk_tasks_match_feed():
    import json
    tasks = json.loads(S.REVIEWER_JSON.read_text())["tasks"]
    assert [t["uid"] for t in tasks] == [o["uid"] for o in S.reviewer_occ(S.expand(S.load()))]
    assert all(t["title"][:1].isupper() for t in tasks)


def test_items_with_a_list_of_dates():
    occ = [o for o in S.expand(S.load()) if o["id"] == "sync-review"]
    assert [o["date"].isoformat() for o in occ][:2] == ["2026-10-25", "2026-11-02"]
    assert len({o["uid"] for o in occ}) == len(occ)


def test_calendar_links_are_full_urls():
    t = S._linked("see docs/HOW_IT_WORKS.md, prereg/ and https://github.com/x/blob/main/docs/a.md.")
    assert "https://github.com/pagagne/internet-security-snapshot/blob/main/docs/HOW_IT_WORKS.md" in t
    assert "https://github.com/pagagne/internet-security-snapshot/tree/main/prereg" in t
    assert t.count("https://github.com/x/blob/main/docs/a.md") == 1          # existing URLs untouched
    rev = S.REVIEWER_ICS.read_bytes().decode().replace("\r\n ", "")
    assert rev.count("BEGIN:VEVENT") == rev.count("pagagne.github.io/internet-security-snapshot/reviewer/")
    assert "doi.org/10.17605/OSF.IO/3XT82" in rev


def test_done_items_open_no_issue():
    """2 Nov 2026: finished items (done field or '- done' in the title) must not open issues."""
    import datetime as dt
    from snapshot import schedule as S
    d = S.due(S.expand(S.load()), dt.date(2026, 11, 2))
    calls = []
    log = S.act(dt.date(2026, 11, 2), dry=True, gh=lambda a: calls.append(a) or "[]")
    assert not any("kernel-fixdates-prefill" in x for x in log)
    assert all(o.get("done") == "" or o.get("done") for o in d["issues"])


def test_whats_due_lists_by_owner():
    import datetime as dt
    from snapshot import schedule as S
    md = S.whats_due(S.expand(S.load()), dt.date(2026, 11, 17), 14)
    assert md.startswith("# What's due") and "## Paul (author)" in md and "## Claude" in md


def test_primary_chat_label():
    import datetime as dt
    from snapshot import schedule as S
    occ = {o["id"]: o for o in S.expand(S.load())}
    assert occ["landing-flip-workflow"]["primary"] and not occ["terms-summaries"]["primary"]
    assert not occ["dry-run"]["primary"]            # github items are never primary-chat
    calls = []
    def gh(a):
        calls.append(a)
        return "[]" if a[:2] == ["issue", "list"] else ""
    S.act(dt.date(2027, 1, 14), gh=gh)   # the Publish results build (the earlier example) was done 2 Dec 2026
    made = [c for c in calls if c[:2] == ["issue", "create"]]
    race = [c for c in made if "conference talk lists" in " ".join(c)]
    assert race and "primary-chat" in race[0]
    assert "Primary chat" in " ".join(race[0]) and "work queue" not in " ".join(race[0])


def test_annual_plan_shows_when_the_schedule_last_changed():
    """Author, 19 Nov 2026: the generated plan says which schedule it was built from."""
    from snapshot import schedule as S
    assert S.STAMP.read_text().split(" ")[0] == S.schedule_hash()
    assert f"Built from the schedule as of" in S.PLAN.read_text().splitlines()[2]


def test_facts_block_from_schedule(tmp_path):
    """Current-facts page: the schedule block is rebuilt from schedule.yaml (author, 14 Dec 2026)."""
    import datetime as dt
    from snapshot import schedule as s
    away = [{"from": dt.date(2026, 12, 7), "to": dt.date(2026, 12, 18), "note": "travelling"}]
    occ, ms = s.expand(s.load()), s.load_milestones()
    during = s.facts_block(occ, ms, away, dt.date(2026, 12, 14))
    after = s.facts_block(occ, ms, away, dt.date(2026, 12, 20))
    assert "Author away until Fri 18 Dec 2026: travelling" in during
    assert "Author available" in after and "away until" not in after
    assert during.startswith(s.FACTS_START) and during.endswith(s.FACTS_END)
    f = tmp_path / "facts.md"
    f.write_text("# Facts\n\n" + s.FACTS_START + "\nold\n" + s.FACTS_END + "\n\n## Rest\n")
    assert s.update_facts(f, dt.date(2026, 12, 14))
    t = f.read_text()
    assert "old" not in t and "## Rest" in t and "Next milestones:" in t
    assert not s.update_facts(f, dt.date(2026, 12, 14))
