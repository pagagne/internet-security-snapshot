# Decision sheet: simplifying the study's working process (30 Nov 2026) (updated 30 Nov 2026)

Asked by the author on 30 Nov 2026, a week after the cutover. Nothing here touches the
registered method, the data collection, the locked core or the privacy rules. Each item is decided
on its own; nothing changes until the author says so.

**Why now.** Since the 23 Nov cutover the Schedule workflow has run 39 times without a failure,
the watchdog has not fired, and the dated work flows through issues. The friction is elsewhere:
copies that drift (19 tracked copies), four overlapping reviews, a daily report that runs whether
or not anything happened, and a work queue with almost nothing to do. Simplifying before the
29 Dec freeze is cheaper than during the pilot.

## 1. Fewer copies

**Proposal.** Keep only the copies someone reads: the Claude project docs START-HERE-NEW-CHAT,
WHATS-DUE, correspondence and PRIMARY-CHAT; the Volunteer Roles Google Doc; the Hand Check app.
Retire the project copies operations, workflows, annual-plan, sop-manual-runs and
pilot-expectations, and the How It Works and Invitation artifacts, each replaced by a one-line
pointer to the GitHub file (as done for the manual on 29 Nov).
**Does:** cuts the copy list from 19 to about 8 and most of the re-uploads.
**Risks:** a chat without GitHub access sees less detail (it still has what's due and START
HERE); the How It Works artifact link already sent to applicants would show a pointer, so it is
kept until the witness is chosen (4 Dec) and retired after.
**Recommendation:** yes.

## 2. One review in December

**Proposal.** The three documentation deep-dive passes (8, 17, 27 Dec) become the December
review. The weekly sync review shrinks to the automated checks (tests, schedule, links, copies,
privacy) on 7 and 14 Dec, reporting only problems; the full weekly review resumes 4 Jan 2027.
**Does:** removes duplicated work while the author travels.
**Risks:** a cross-document inconsistency could wait up to ten days; the daily report still
catches failures.
**Recommendation:** yes.

## 3. A quieter morning report

**Proposal.** The morning report still runs every day and still refreshes WHATS-DUE, but sends
a message only when there is a reply, a failure, an open privacy, watchdog, source-watch or
release-hold issue, or an item due for the author that day or overdue. On a quiet day it logs
"nothing to report" in the session log only.
**Does:** fewer messages and less usage.
**Risks:** less day-to-day reassurance; the author can still ask "anything new?" at any time.
**Recommendation:** yes.

## 4. Retire the daily work queue

**Proposal.** Retire the "Snapshot: Claude work queue" scheduled task (08:32 ET). Its one useful
job, starting Schedule when GitHub skipped a day, moves into the morning report (one check, no
new task). Every Claude item then belongs to the primary chat; the `queue: true` marker and the
`primary-chat` label stay in the code but stop mattering.
**Does:** one moving part fewer; no daily fresh session.
**Risks:** if the primary chat is lost, routine Claude items wait until a new primary is set up
(START HERE section 1, about ten minutes); data collection is unaffected (GitHub workflows and the
watchdog). OPERATIONS and START HERE need a short rewrite of the "four kinds of work".
**Recommendation:** yes.

## 5. Move process history out of the working documents (during proofreading)

**Proposal.** As the author proofreads (30 Nov - 26 Dec), dated "author's decision" notes in the
running text move to the decision log (docs/BUILD_OUT.md) and the document keeps only how things
work now, with one "Decisions behind this page" link.
**Does:** shorter, easier documents for the proofreading and the reviewer.
**Risks:** reasons sit one click away; must be done carefully so no decision is lost (each move
is checked in the deep-dive passes).
**Recommendation:** yes, page by page, as part of the deep dives.
