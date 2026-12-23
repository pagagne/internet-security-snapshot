# Corrections policy, R24 (updated 23 Dec 2026)

**Status: approved by the author on 23 Dec 2026** (drafted by Claude 19 Dec 2026 and rewritten the same day at his request; approved early, ahead of the 28 Dec 2026 slot). It applies from the 1 Jan 2027 provisional release,
together with the release checklist (R23, `docs/RELEASE_CHECKLIST.md`, approved by the author on
19 Dec 2026). It was checked against the study's other policies, which it follows rather than
repeats: the change policy (`docs/CHANGE_POLICY.md`), the terms of use and permissions registers
(`docs/TERMS_OF_USE.md`, `docs/PERMISSIONS.md`), the credits file (`config/credits.yaml`), the
evaluation flow (`docs/EVALUATION_FLOW.md`) and the run procedures (`docs/SOP_MANUAL_RUNS.md`).

## Why the study has a corrections policy

The Snapshot asks readers to trust figures they cannot easily recompute for themselves, so the
way it handles its own mistakes matters as much as the figures. The study was registered in
advance so that its results could not be bent to fit a story; a quiet fix after publication would
undo that promise just as surely as a changed rule would. The aim of this policy is simple: when
the study gets something wrong, a reader should be able to see what was published, what was wrong
with it, what the right answer is, and when and why it changed.

## What counts as an error, and what does not

An error is anything published that is wrong because of a mistake made by the study itself. That
includes a bug in the code that miscounts or misdates something, a slip in a hand check, a source
read or matched wrongly, a sum that does not add up, a chart that does not match its table, a
credit that is missing or worded differently from what the source asked for, and wording that
claims more than the figures show (for example, a sentence implying that AI caused a change when
the study only measures timing).

Some changes look like corrections but are not. Sources keep updating their own records after a
quarter closes: late listings, revised advisories, withdrawn entries. The study expects this, which
is why every quarter has a provisional report on the first of the month and a final report a month
later, built from a fresh pull. Differences between the provisional and the final are explained in
the final report, as the evaluation flow requires, and are not treated as errors. Likewise, a
measure that has stopped working because a source changed its format or terms is handled by the
change policy (section 7 of `docs/CHANGE_POLICY.md`), not here, unless the study itself published
something wrong along the way.

## How an error reaches the study

Anyone can point out a possible error, whether a reader, a source, the pilot witnesses, the
independent reviewer, or the study's own checks. The simplest way is a GitHub issue in the public
repository; email to the project address, internetsecuritysnapshot@gmail.com, works just as well.
Every report is acknowledged within seven days and recorded the same day it arrives, whatever the
outcome, so that a report later found to be mistaken still leaves a trace. Reports from
organisations are also logged in the correspondence record, like every other outside exchange.

## How a possible error is checked and decided

Claude first checks the report against the frozen data bundle and the code that produced the
published figures, and writes down in plain words what happened: whether the figure is wrong, why,
which pages and files it touches, and what the right figure is. Because every input is kept with
checksums, this check uses exactly the data the report was built from, not a newer pull.

The author then decides whether it is an error and approves the fix. Claude never publishes a
correction on its own judgement. If the author is away, the check is written up and waits for him,
unless the problem is one of the privacy cases described below, which are acted on at once.

## How the fix is made

Most errors are fixed in the code or the hand-check record, and the affected figures are rebuilt
from the same frozen data. A fix that changes no rule (a parsing bug, a typo in a lookup table) can
be made at any time; if it changes any published number, it is also logged as a dated row in
`prereg/DEVIATIONS.md`, as the change policy requires.

An error in a scored rule itself is different, because changing a rule mid-year would move the
goalposts. After the core freeze on 29 Dec 2026, locked and scoring files are never edited in
place. The fix follows the change policy: the old and new versions are reported side by side, the
switch happens at the March annual review, and the change is logged with its date, filed as an
update on the OSF registration and tagged. Until then, each affected report carries a note
explaining the known problem and what it does to the figures.

## How a correction is shown

Published report pages are frozen once published, and corrections are added to them as dated
notes; that wording is already printed at the foot of every report. So a correction never silently
replaces a figure. The note, placed at the top of the affected page, gives the date, the figure as
first published, the corrected figure, the reason, and who reported it (by name only with their
permission, otherwise "a reader"). Where it helps, the corrected table or chart is published beside
the original as a separate, dated version, and the original stays on the page. The earlier version
also stays in the Git history, in its tagged release and, for final reports, in its Zenodo
archive; a corrected final gets a new Zenodo version rather than overwriting the old one.

Every correction is also listed in one public corrections log (`docs/CORRECTIONS_LOG.md`, started
with the first correction), newest first, so that a reader does not need to know where to look.

A correction goes out through the same Publish results workflow as any report, after the author's
written approval for that change is recorded in `review/approvals.yaml`, and after the release
checklist has been worked through again.

## The exception: privacy and source conditions

One kind of error is not left visible: something published that should never have been public at
all. That covers personal or contact details, IP addresses or other host-level data, victim names
from ransomware.live, figures derived from VulnCheck beyond what its written permission covers,
and anything else that breaks a condition a source set for its data. Here the harm lies in leaving
the original up, so the material is removed at once, as the run procedures require for any
privacy finding (the leak is fixed first, then the checks are run again). The dated note still
says that something was removed and why, without repeating it. Removing it from the Git history as
well is a permanent deletion, which only the author does. If the error broke a source's
conditions, the study tells that source what happened and what was done, and records the exchange
the same day.

A related case is a source that withdraws its permission after figures have been published. The
change policy already stops collection at once. What happens to figures already published is
settled with the source, and the affected pages carry a dated note either way.

## How fast

An error that changes a headline result, a quarter's label, or a credit is fixed and noted within
seven days of being confirmed, and announced wherever the report itself was announced. A privacy
or source-condition error is removed the same day it is found. Smaller errors, such as a typo in a
figure caption that changes no number, are logged the day they are confirmed and fixed in the next
release.
