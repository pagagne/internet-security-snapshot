# Core freeze core-v1.2 (29 December 2026): summary and OSF update text (updated 29 Dec 2026)

Draft prepared 22 December 2026 for the author's freeze on 29 December (schedule item `freeze`).
Nothing here is final until the author approves it; the OSF update is posted by the author.

## What the freeze does

On 29 December the files that collect and score the data are recorded with their checksums in
`prereg/LOCKED.yaml` (baseline core-v1.2), by `python tools/freeze_lock.py`. After that, a change to
any of them needs a dated entry in `prereg/DEVIATIONS.md` first; `tests/test_locks.py` fails otherwise.
Locked: the data workflows (quarterly pull, rebuild check, honeypot and GreyNoise collection), the
container (`Dockerfile`, `requirements.lock`), every collector, the quarterly pull, the scoring code
(race, events, evaluation, labels, T7, automatic acceptance, agreement, seasonal series,
classification, cohort draw, fix dates), the cohort rules (v1.2), the AI credit term list (v1.3),
the root-cause map (v1.1), the automatic-yes rules (v1.3), and, though exploratory, the AI-attack
log's sweep lists and six quarterly questions. Support workflows and the report builders change
under a dated change log (`docs/WORKFLOWS.md`, "Lock list", adopted 22 December).

## What changed since the registration (20 October 2026)

Every change is a dated entry in `prereg/DEVIATIONS.md` (45 entries by 26 December), each stating its
reason and which results it affects. The main ones:

- **The race (T1):** scored on every newly attacked flaw rather than the random sample, which
  averages under one attacked flaw a quarter (23 October); fix and attack dates stored as ranges;
  fix dates taken from the first release users can install where a code change or advisory came
  first (22 December).
- **Labels:** printed as registered, with a companion check and the number of cases; no direction
  below 10 cases (6 December).
- **T5 (discovery pressure):** the seasonally adjusted level of monthly CVE records, with the 2026
  step flagged and the growth rate beside it (19 December).
- **T6 (b) (SEC filings):** Items 1.05, 8.01 and 7.01, read from the 8-K text and press releases
  only, with Item 1.05 shown alone as registered (22 December, after the author's hand check).
- **T7 (AI credits):** a floor and a headline; the headline counts any credit naming an AI tool or
  AI company; term list v1.3; a direction only when floor and headline agree; seasonally adjusted
  (15 to 22 December).
- **I6:** overlap shares and lead time instead of Cohen's kappa (15 December).
- **Sample:** a seeded random draw (21 October); "gateway" counts as an edge device only with a
  security word; the AI-credited pick need not be internet-facing (22 December).
- **Reporting additions that decide no label:** a CISA-only version of each headline figure; the
  "AI in attacks" panel beside T7; a "What changed" table in every final report; a re-run of all
  2027 quarters on 1 April 2028.

## Draft text for the OSF update (the author posts it)

> Core freeze core-v1.2, 29 December 2026. Before any scored data are collected (the pilot
> collection starts 1 January 2027 and the first scored quarter is Q1 2027), the study's collection
> and scoring code and configuration are frozen at commit dacc6ac of
> github.com/pagagne/internet-security-snapshot, tag core-v1.2. All changes since the registration
> of 20 October 2026 are listed with dates, reasons and affected results in prereg/DEVIATIONS.md
> (45 entries; those decided after test or practice data had been seen say so in their own text); the decisions behind them are in docs/CORE_FREEZE_DECISIONS.md. Checksums of the locked
> files are in prereg/LOCKED.yaml; any later change requires a dated deviation entry. The
> registered February 2027 lock after the pilot still applies.

The values were filled in on 29 December (commit dacc6ac, 45 entries).

## Done (29 December 2026)

- **Lock file:** `python tools/freeze_lock.py` wrote `prereg/LOCKED.yaml`, baseline core-v1.2, 39 files;
  freeze commit dacc6ac183322742b269e9efca0d450496ac2d09, pushed 11:00 ET at the author's yes; all
  checks and tests passed.
- **Release:** core-v1.2 on that commit, published by the author 11:13 ET.
- **Zenodo:** archived automatically; DOI of this release
  [10.5281/zenodo.25761278](https://doi.org/10.5281/zenodo.25761278); DOI of all versions (always the
  newest release) [10.5281/zenodo.25761277](https://doi.org/10.5281/zenodo.25761277).
- **OSF registration 3XT82:** update approved 11:53 ET, with the text above as its justification. OSF
  accepts an update only when an answer changes, so one dated line was added at the end of the
  Summary answer: "Update, 29 December 2026: core freeze core-v1.2 (release on GitHub; archived on
  Zenodo, DOI 10.5281/zenodo.25761278). See the justification above." Nothing else, and no file,
  was changed; OSF keeps the 20 October version in the registration's history.
- **OSF project 3smuq:** a line pointing to the GitHub repository and the Zenodo record (all-versions
  DOI) added to its description, 11:58 ET.
