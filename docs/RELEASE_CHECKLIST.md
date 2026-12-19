# Release checklist, R23 (updated 19 Dec 2026)

**Status: approved by the author on 19 Dec 2026** ("okay I approved that release checklist for
r23"); drafted by Claude the same day. It applies from the 1 Jan 2027 provisional release, together with the corrections policy (R24,
`docs/CORRECTIONS.md`).

**When it is used.** Before every public release: each quarterly provisional and final report, the
landing-page flip, and any public file that carries figures.

**How it is used.** Claude checks items 1 to 17 and records each answer, yes or no, in the run's
release note. If any answer is no, the release waits until the item is fixed, or until the author
decides in writing to release anyway with the gap stated on the page. The checklist is not a
sign-off: nothing is released until the author signs off himself (last section).

The items are numbered 1 to 17 straight through, so each can be cited by number alone.

## Privacy and data rules
1. The privacy scan (`python -m snapshot.privacy`) is clean on the release commit, with no new
   baseline lines added for the release.
2. No contact details, IP addresses, host-level data or victim names anywhere in the release.
3. ransomware.live figures are aggregates only (no victim names, nothing polled more often than
   every 30 minutes).
4. Nothing derived from VulnCheck beyond what its written permission covers (attribution only for
   the community KEV data; anything more waits for a further written yes).
5. No exploratory figures in public files, except the ransomware background series (monthly totals
   only, author, 17 Dec 2026).

## Permissions and credits
6. Every source used in the release has a granted permission or an open licence in
   `docs/PERMISSIONS.md`; sources without a written yes (for the pilot: CrowdSec and Censys unless
   one arrives) are left out and listed as not used.
7. Each source is credited on the page where its figures appear, with the exact line in
   `config/credits.yaml` (the source's own wording where it gives one, for example "Data provided
   by GreyNoise." and "Source: Ransomware.live"), and no source used is missing from that file.

## Figures shown honestly
8. Every rate or share shows its case count beside it (for example "12 of 40").
9. Measures below their minimum case count are shown as "too few cases", not as a figure.
10. Provisional reports say "provisional" at the top and name the date of the final.
11. Any measure that could not be measured (a source missing, or a gap in collection) is listed as
    not measured, with the reason.
12. Corroborated attack-log cases (no primary report) are listed beside the totals, never counted.
13. Any departure from the registered plan is in `prereg/DEVIATIONS.md` and linked from the report.

## Wording
14. The text claims no more than the figures show: no causal claims from the race figures, no
    "AI caused" where the plan only measures timing, and the pilot never called confirmatory.
15. Every number in the text matches the generated tables (checked by script, not by eye).

## Build and links
16. Tests pass; the build is reproducible from the frozen data (checksums match).
17. Links check clean (`python -m snapshot.links`).

## Author's sign-off
Not a checklist item, and never filled in by Claude. The author signs off each release himself, in
his own words, after reading the report and the completed checklist. The release note records:

- Release: (which report or page)
- Signed off by: Paul A. Gagne
- Date and time:
- His words, quoted exactly (from chat or email):

Without this record the release does not go out.
