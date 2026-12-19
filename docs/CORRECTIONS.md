# Corrections policy (R24) (updated 19 Dec 2026)

**Status: draft by Claude, 19 Dec 2026, for the author's approval on 28 Dec 2026.** Once approved it
is in force from the 1 Jan 2027 provisional release, together with the release checklist (R23,
`docs/RELEASE_CHECKLIST.md`).

## What counts as an error
A published figure, chart, statement or credit that is wrong because of a mistake by the study: a
code bug, a hand-check slip, a wrong source reading, a miscount, or wording that says more than the
figures show. A change caused by a source updating its own data is not an error; it is handled by
the provisional-to-final process and noted in the final report.

## How an error is reported
Anyone can report one: a GitHub issue in the public repository, or email to the project address
(internetsecuritysnapshot@gmail.com). Each report is acknowledged within seven days and recorded,
whether or not it turns out to be an error.

## How it is fixed
1. Claude checks the report against the frozen data and the code, and writes down what went wrong.
2. The author decides whether it is an error and approves the fix.
3. The fix is made in the code or data, and the affected report is rebuilt from the frozen data.
4. If the error touches a registered measure, a row is added to `prereg/DEVIATIONS.md`.

## How it is shown
- The original stays visible: the corrected report keeps the old figure struck through beside the
  new one, and the earlier version stays in the Git history and on OSF.
- A dated correction note goes at the top of the report: what was wrong, what it is now, why, and
  who reported it (with their permission; otherwise "a reader").
- Every correction is listed in one public log, `docs/CORRECTIONS_LOG.md`, newest first.

## How fast
- Errors that change a headline result or a credit: fixed and noted within seven days of being
  confirmed, and announced wherever the report was announced.
- Smaller errors: fixed in the next release, and logged the day they are confirmed.

## Frozen files
After the 29 Dec 2026 core freeze, locked and scoring files are never edited in place. A fix that
needs one is made as a dated deviation and applied from the next quarter, and the affected report
says so; the frozen version stays as it was.
