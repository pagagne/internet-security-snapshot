# Sync review: keeping everything in step (updated 20 Dec 2026)

A repeatable check that the repository, the Claude docs, the calendars, the scheduled tasks
and the Reviewer's Desk all say the same thing. First run 24 Oct 2026 at the author's request.
Scheduled weekly, every Monday, until the 17 Feb 2027 document lock (author, 16 Nov 2026), then three days before each provisional report
(`sync-review` and `sync-review-quarterly` in `docs/schedule/schedule.yaml`), and on request.

Who runs it: the primary chat (named in the private `PRIMARY_CHAT.md` and the project doc
`claude/PRIMARY-CHAT.md`), before and after the cutover (author, 16 Nov 2026). In December 2026 the Monday
reviews of 7 and 14 Dec are automated checks only, and the documentation deep-dive passes of 8, 17
and 27 Dec are the month's review; the full weekly review resumes 4 Jan 2027 (author, 30 Nov 2026,
decision sheet `docs/decisions/2026-11-30-simplify-process.md`, item 2). Each review also checks that the primary-chat note, the project
instructions (source `PROJECT_INSTRUCTIONS.md`) and START HERE agree. Diagrams of both stages: `docs/SOP_MANUAL_RUNS.md`, section 8.

![Sync flow after the 29 Dec 2026 lock](diagrams/sync_flow_locked.png)

Many checks already run on every push (Checks workflow): tests, schedule outputs (plan, both
calendar feeds, README table, the Desk's task list), diagram review stamps, the reviewer feed
matching the full feed, and the Desk's copy of the sample inputs. The review covers what those
cannot see.

## Pass 1: the repository
1. `git log` since the last review: list every change; anything not on main (open PRs, branches
   left to delete).
2. `pytest -q`, `python -m snapshot.schedule check`, `python -m snapshot.diagrams check`: all clean.
   For a diagram warning, compare the diagram with the files it depends on, fix, redraw
   (render the PNG in the workspace with `mmdc` and commit it with the source; the Diagrams
   workflow only attaches a cross-check copy) and re-stamp.
3. Search the docs for statements that may have gone stale: dates that differ from
   `docs/ANNUAL_PLAN.md`, "by hand", "goes public", "not yet", "to do" items that are done,
   names of files or tasks that no longer exist.
4. Overlaps and gaps in `docs/schedule/schedule.yaml`: two items doing the same job, an item
   that depends on something not yet in place (for example a task for someone not yet
   confirmed), a decision that needs an author item.

## Pass 2: sync between places
5. Claude docs against their repository copies (map: `exploratory/docs/artifacts/README.md`, private since 5 Nov 2026): export each
   doc as markdown and diff it with its copy. Differences other than repo-internal links are
   fixed in both places.
6. Pictures in the Claude docs that were drawn from repository diagrams: replace any that were
   redrawn since.
7. The author's Google Calendar: subscribed to the feed; no hand-made "Snapshot:" events added
   since (any found are moved into the schedule and removed, with the author's agreement).
8b. The project doc `claude/WHATS-DUE.md` is dated today or yesterday (the morning report
   refreshes it), and no issue labelled `primary-chat` is overdue.
8c. The landing page's news line: the latest milestone in `docs/schedule/schedule.yaml` is no older
   than the latest notable event in the session logs (author, 17 Nov 2026); add any missing one.
8a. The critical-documents register (`docs/DOCUMENT_REGISTER.md`) lists every document the
   study depends on and where each copy lives; add any new one.
8. Scheduled tasks (Claude account): the morning report, the newsletter review and the next
   sync review are each scheduled once (the daily work queue stays disabled since 30 Nov 2026); one-off check-ins are still needed, and none duplicate a schedule item
   after the cutover.
   `START_HERE_NEW_CHAT.md` (private repository, root, and its Claude project copy) matches:
   its "where things stand" and its list of chat-tied tasks with their messages (author,
   11 Nov 2026), so a new chat could take over the same day.
9. GitHub issues: open `schedule` issues match what is due; done work is closed with a comment. No `source-watch`
   issue is older than seven days without a summary for the author (R20, from 18 Nov 2026).
10. The README's data-source tables match `docs/PERMISSIONS.md` (status of every request) and the
    switches in `config/sources.yaml` (a test checks the switches against PERMISSIONS.md).
10b. Privacy: `python -m snapshot.privacy` and `python -m snapshot.privacy --ref origin/run-reports`
    both clean (the daily scan does this too); read the newest session logs and decision sheets
    for names, contacts or not-yet-public information the patterns cannot catch.
10c. Current facts (`CURRENT_FACTS.md`, private root, and its project copy; author, 14 Dec 2026):
    follow each line's pointer to its source (file, decision record, issue or original email) and
    confirm it still says the same; fix or remove any line the source contradicts (the source
    wins). The block "From the schedule" is generated: check only that it was rebuilt this week.
    Check too that the week's session logs record the author's decisions in his own words with a
    pointer to where he gave them (the raw record), not only a summary.
11. Claude project docs (map: `docs/artifacts/README.md`; `claude/operations.md`,
    `claude/annual-plan.md`, `claude/handover-session-1.md`, `claude/session-logs.md`,
    `claude/pilot-expectations.md`): re-upload any whose repository file changed; the private
    inventory matches the Drive folder.

## Pass 3: things that run on their own
12. Workflow runs since the last review (Actions API and `reports/log/` on the `run-reports`
    branch): every scheduled run happened and passed; any failure explained.
13. The next automatic events (the next dispatched run, the next cron run): their inputs,
    permissions and dates are right.
14. The Reviewer's Desk: open it in a browser, exercise each tab, check the task list and the
    worksheets list; republish the private preview if `site/reviewer/` changed.

## Findings
Send the author one message with four lists, each item one short descriptive line:
- **Confirmed**: checked and correct.
- **Fixed**: what was wrong, where, and what it says now.
- **Conflicts resolved**: where two sources disagreed, which one was kept and why.
- **Still for you**: anything only the author can do, with a date where there is one.

Any questions for the author are asked together, at the end, in one list (or one question
card), never spread across messages.
