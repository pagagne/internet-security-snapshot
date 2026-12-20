# Background series (not scored)

`ransomware_monthly_2023-01_2026-06.csv`: ransomware leak-site posts per month, January 2023 to
June 2026, totals only, from the study's backfill of ransomware.live (research task
`ransomware_backfill`, 15-16 Dec 2026; one request per month, 30 minutes apart; no victim names
kept). Published as background for the monthly ransomware chart by the author's decision of
17 Dec 2026.

`ransomware_monthly_2026-07_2026-09.csv`: July to September 2026, the same totals from the same
backfill task (run of 19 Dec 2026, three requests 30 minutes apart), added so the series has no
gap before the study's own quarterly collection (from October 2026).

These files are not scored themselves, but since 19 Dec 2026 (author, "Background + backfill")
they are the history the T6 (a) seasonal adjustment and baseline read (registration Section 9;
src/snapshot/series.py), with each quarter's own months on top. After every final pull the
quarter's three monthly totals are appended here (schedule item ransomware-background-extend).
Source: ransomware.live (credit as in docs/PERMISSIONS.md).
