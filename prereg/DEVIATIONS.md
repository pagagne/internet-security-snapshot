# Deviations from the pre-registration

*Updated 2 Jan 2027*

**Locked after the pilot (author, 7 Nov 2026).** This log is where the study's methods were
settled before it starts counting. It stays open through the pilot quarter (Q4 2026, reported
on 1 January and 1 February 2027). Once the pilot is over and the procedures are locked in
February 2027, the methods recorded here are fixed: no entry below is edited or removed, and
nothing is changed to suit a result. The only later changes allowed are those in
[`docs/CHANGE_POLICY.md`](../docs/CHANGE_POLICY.md): fixing an error or a measure that has
stopped working, decided only at the March annual review, reported side by side with the old
version for four quarters, and added at the end of this log as a new dated entry. After the
lock, new questions and proposals are recorded in the inquiry log
([`docs/INQUIRIES.md`](../docs/INQUIRIES.md)) and weighed only at the March review.

Every change made after the pre-registration is frozen is recorded here: the date, what
changed, why, and which results it affects. The status (added 4 Dec 2026 at the author's request) says
whether each change is adopted, pending a decision, superseded or reversed, and when. Until the
February 2027 lock an entry's status is updated in place as decisions are made; after the lock a
change of status is added as a new dated entry instead. The frozen original is never edited.

Layout (author, 24 Dec 2026): until 24 Dec 2026 this log was one table; it is now an index followed by
numbered, dated entries so it reads on a phone. The wording of every entry is exactly as it was in the
table ("row" in older entries means an entry). Five entries of 19 Dec 2026 (26 to 30) were written
without their "Results affected" cell; they say so rather than have one added after the fact.
The missing cells were supplied on 26 Dec 2026 as a separate dated entry (entry 45), leaving
those five entries as they were.
New entries are added at the end in the same form.

## Index

One line per change; the number links to the full entry. Status in one word (the entry gives the dates).

- [**1.**](#d01) 20 Oct 2026 · 8 (AI-credit matching): "whole word" matching treats hyphens and punctuation as word… *(Adopted)*
- [**2.**](#d02) 20 Oct 2026 · 8 (AI-credit term list, config/ai_credit_terms.yaml): Term list expanded from v1.0 to v1.1 at the author's request *(Superseded)*
- [**3.**](#d03) 20 Oct 2026 · 8 (hand check): Written criteria for the hand check of AI-credit matches, in… *(Adopted)*
- [**4.**](#d04) 20 Oct 2026 · 8 (AI-credit term list): Term list v1.2 *(Adopted)*
- [**5.**](#d05) 21 Oct 2026 · 7.2 (cohort selection): The one pick per slot each month is now made by a seeded random draw… *(Adopted)*
- [**6.**](#d06) 22 Oct 2026 · Data sources (NVD): NVD records are read from the FKIE-CAD mirror of the NVD API 2.0 data… *(Adopted)*
- [**7.**](#d07) 22 Oct 2026 · 8 (hand check of AI-credit matches): Clear-cut AI credits are accepted without a hand check when a tool or… *(Confirmed)*
- [**8.**](#d08) 22 Oct 2026 · 8 and T7 reporting: T7 is also reported as a range, floor (pattern-accepted credits only)… *(Adopted)*
- [**9.**](#d09) 22 Oct 2026 · 8 (automatic yes, config/ai_credit_auto_accept.yaml v1.1): Removed the "in collaboration with X" pattern and bare "with X" from… *(Reversed)*
- [**10.**](#d10) 22 Oct 2026 · 11 (validation): The five cases are counted as CVE-2024-3400, CVE-2025-3248, PaperCut… *(Adopted)*
- [**11.**](#d11) 23 Oct 2026 · 2 (runs) and 8 (hand check): The automatic run on the 1st produces a draft evaluation, published… *(Adopted)*
- [**12.**](#d12) 23 Oct 2026 · 8 (automatic yes, config/ai_credit_auto_accept.yaml v1.2): A credit stating the finder worked "in collaboration with" an AI tool… *(Superseded)*
- [**13.**](#d13) 23 Oct 2026 · 3 (T7, I8) and 8 (automatic yes, config/ai_credit_auto_accept.yaml v1.3): T7 headline *(Adopted)*
- [**14.**](#d14) 23 Oct 2026 · 3 (T1(a)), 8, 9: T1(a), the race, is computed on every CVE first added to CISA KEV in… *(Confirmed)*
- [**15.**](#d15) 24 Oct 2026 · 9 (software): The lockfile promised in section 9 is added (requirements.lock,… *(Adopted)*
- [**16.**](#d16) 2 Dec 2026 · Exploratory measures (X3, AI-attack log): Each logged case is coded for its way in (way_in *(Adopted)*
- [**17.**](#d17) 6 Dec 2026 · Reporting of labels: Each Rising, Falling or Steady label is printed as registered,… *(Decided)*
- [**18.**](#d18) 6 Dec 2026 · 8 (hand check): Fix and attack dates are stored as ranges *(Adopted)*
- [**19.**](#d19) 6 Dec 2026 · 8 (fix-date hand check): Change to which fix dates are checked by hand *(Adopted)*
- [**20.**](#d20) 6 Dec 2026 · Reporting: Beside each headline figure, a version computed only from CISA's… *(Adopted)*
- [**21.**](#d21) 6 Dec 2026 · Runs and annual check: All four 2027 quarters are re-run on 1 April 2028 and published as a… *(Adopted)*
- [**22.**](#d22) 6 Dec 2026 · Data sources: If a core source stops or changes, the CVE record and vendor… *(Adopted)*
- [**23.**](#d23) 6 Dec 2026 · Lock list (prereg/LOCKED.yaml): The lock with the core is widened from the data-collection workflows… *(Adopted)*
- [**24.**](#d24) 15 Dec 2026 · I8 / T7 (AI-credited share): Reported as two figures *(Adopted)*
- [**25.**](#d25) 15 Dec 2026 · I6 (agreement among the exploitation lists; methods check, never labelled): Cohen's kappa is not reported *(Adopted)*
- [**26.**](#d26) 19 Dec 2026 · I5 / T5 (discovery pressure): The measure is the seasonally adjusted level of monthly published CVE… *(Withdrawn)*
- [**27.**](#d27) 19 Dec 2026 · I5 / T5 (discovery pressure): The scored form is the seasonally adjusted level of monthly published… *(Decided)*
- [**28.**](#d28) 19 Dec 2026 · T5 (and, when built, T6 and T7 monthly series): STL on log monthly counts, period 12, robust, stable seasonal… *(Adopted)*
- [**29.**](#d29) 19 Dec 2026 · T7 (AI-credited share): The floor and headline monthly shares are seasonally adjusted with… *(Adopted)*
- [**30.**](#d30) 19 Dec 2026 · T6 (a) (ransomware postings): The seasonally adjusted series (Section 9, T5 settings) reads the… *(Adopted)*
- [**31.**](#d31) 22 Dec 2026 · T6 (b) (SEC cyber-incident filings): Counted from the pilot *(Adopted)*
- [**32.**](#d32) 22 Dec 2026 · Fix dates (T1, T2, T3 race clock): Where a fix date comes from a code commit or a security advisory, the… *(Adopted)*
- [**33.**](#d33) 22 Dec 2026 · Root-cause tag (descriptive breakdown of T-measures): The root-cause map v1.1 (proposals/root_cause_map_v1.1.yaml) replaces… *(Adopted)*
- [**34.**](#d34) 22 Dec 2026 · T7 (AI-credited share), direction label: T7 is labelled Rising or Falling only when both the floor (credits… *(Adopted)*
- [**35.**](#d35) 22 Dec 2026 · T7 (AI-credited share), term list: AI credit term list v1.3 *(Adopted)*
- [**36.**](#d36) 22 Dec 2026 · Cohort slot (a), edge devices: The keyword 'gateway' matches only with VPN, remote access, SSL,… *(Adopted)*
- [**37.**](#d37) 22 Dec 2026 · Cohort slot (d), AI-credited: The internet-facing requirement (cohort rules, eligibility) does not… *(Decided)*
- [**38.**](#d38) 22 Dec 2026 · Reporting (beside T7): An "AI in attacks this quarter" panel beside the AI-credit measure,… *(Adopted)*
- [**39.**](#d39) 22 Dec 2026 · Reporting (provisional and final): A change is big if a label changes, a headline figure moves more than… *(Adopted)*
- [**40.**](#d40) 22 Dec 2026 · 3 (T1(a)), exploratory lines: For open-source flaws a "fix first public" date (earliest public fix… *(Adopted)*
- [**41.**](#d41) 22 Dec 2026 · Exploratory measures (X3, AI-attack log): Prompt injection is a way in (way_in prompt_injection) *(Adopted)*
- [**42.**](#d42) 23 Dec 2026 · X3 quarterly questions (exploratory): (1) The reporting-lag question (q6) and the race question (q1) now… *(Confirmed)*
- [**43.**](#d43) 24 Dec 2026 · Exploratory measures (X3, AI-attack log), wording: The conference source is called a sweep, not a scan; nothing about what is… *(Adopted)*
- [**44.**](#d44) 25 Dec 2026 · Exploratory measures (X3, AI-attack log), sweep date: The quarterly web sweep moves from the 2nd to the 3rd of January, April, July and October… *(Adopted)*
- [**45.**](#d45) 26 Dec 2026 · Correction to entries 26 to 30 (results affected): The "Results affected" cells missing from the five entries of 19 Dec 2026 are supplied here… *(Correction)*

## Entries (oldest first)

<a id="d01"></a>
### 1. 20 Oct 2026 · 8 (AI-credit matching)

**Status:** Adopted 20 Oct 2026

- **What changed:** Implementation note, not a rule change: "whole word" matching treats hyphens and punctuation as word boundaries, so "GPT-5" matches the term "GPT". The term list itself is unchanged.
- **Why:** The first test run's code treated hyphens as part of a word and would have missed credits such as "GPT-5.4-Cyber". Found while testing the collector on live data; no quarterly result had been computed.
- **Results affected:** T7 (I8), cohort category (d): six more candidate matches across all CVEs to date, each still subject to the hand check

<a id="d02"></a>
### 2. 20 Oct 2026 · 8 (AI-credit term list, `config/ai_credit_terms.yaml`)

**Status:** Adopted 20 Oct 2026; superseded the same day by v1.2 (next row but one)

- **What changed:** Term list expanded from v1.0 to v1.1 at the author's request: model and tool names from other frontier labs (ChatGPT, Sec-Gemini, DeepMind, Llama, Meta AI, Copilot, Grok, Mistral, Amazon Nova), Chinese and other Asian labs including those known for distilled models (DeepSeek, Qwen, Kimi, GLM, ERNIE, Hunyuan, Doubao, MiniMax, Baichuan, StepFun, SenseNova, SparkDesk, 01.AI, InternLM, HyperCLOVA, EXAONE, Sakana AI, PLaMo), Meta security tooling (Purple Llama, CyberSecEval), and a new `lab_names` group (OpenAI, Anthropic, xAI, Z.ai, Moonshot AI, Zhipu, Meta Superintelligence, Alibaba Qwen, ByteDance Seed). Lab-name matches count only if the credit says an AI tool took part in the discovery (docs/HAND_CHECK.md).
- **Why:** The registered list was weighted toward US labs; the study asks how AI is involved, so tools from all major labs should be visible. Made before any quarterly result was computed, but after the collector test had shown credit texts, so it is logged rather than treated as part of the plan.
- **Results affected:** T7 (I8) and cohort category (d). Candidate matches to date rise from 425 to 595 (153 matched only on a lab name, each needing review). As Section 8 requires, every quarter reports T7 under both the registered v1.0 list and v1.1, with v1.1 labeled as the deviation.

<a id="d03"></a>
### 3. 20 Oct 2026 · 8 (hand check)

**Status:** Adopted 20 Oct 2026

- **What changed:** Clarification, not a rule change: written criteria for the hand check of AI-credit matches, in docs/HAND_CHECK.md.
- **Why:** The registered plan says matches are "checked by hand" without stating the criteria; writing them down before the first quarter keeps decisions consistent and reviewable.
- **Results affected:** None directly; makes T7 decisions auditable

<a id="d04"></a>
### 4. 20 Oct 2026 · 8 (AI-credit term list)

**Status:** Adopted 20 Oct 2026

- **What changed:** Term list v1.2: more Chinese labs and tools (MiMo, LongCat, Pangu; Qihoo 360's vulnerability-discovery models Tulongfeng, Yitianzhen, Yitian Tulong; "Qihoo 360" as a lab name). Adds a newcomer process: a watchlist (`config/ai_credit_watchlist.yaml`), an automatic quarterly scan for AI-looking credits that match no term, and a manual sweep of leaderboards and Chinese filing lists. Watchlist candidates count only after promotion with a version bump and a dated entry here.
- **Why:** Author's request to keep the measure current as new frontier and Chinese players appear.
- **Results affected:** T7 and cohort category (d). Reported under the registered list (v1.0) and the current list every quarter; each promotion's effect is listed.

<a id="d05"></a>
### 5. 21 Oct 2026 · 7.2 (cohort selection)

**Status:** Adopted 21 Oct 2026

- **What changed:** The one pick per slot each month is now made by a seeded random draw instead of "the first eligible CVE in order of publication". Each eligible CVE gets the key SHA-256("internet-security-snapshot\|YYYY-MM\|slot\|CVE ID"); the lowest key is picked. Slots are still filled a→b→c→d, one per slot, at most four a month, empty slots stay empty, and no outcome data (EPSS, KEV, exploitation) is used. In slots (c) and (d), a drawn CVE that fails the hand check is recorded and the next in draw order is taken. Rules in `config/cohort_rules.yaml` v1.1; code in `src/snapshot/cohort.py`.
- **Why:** "Earliest published" would pick from the first days of every month, favouring vendors and CNAs that publish early or in batches; that bias repeats every month and never averages out. A random draw from the whole month removes it, and the hash makes it reproducible by anyone. Eligible pools in Apr–Sep 2026 were 11–58 (slot a), 37–86 (b), over 1,300 before the internet-facing check (c) and 3–34 candidates (d), so every slot has a real pool to draw from; small pools limit precision, not fairness. Made before any cohort, including the retrospective baseline (Q4 2025–Q3 2026), was selected.
- **Results affected:** Cohort-based measures: T1, T2, T3 and the root-cause tag. No result had been computed.

<a id="d06"></a>
### 6. 22 Oct 2026 · Data sources (NVD)

**Status:** Adopted 22 Oct 2026

- **What changed:** Implementation note, not a rule change: NVD records are read from the FKIE-CAD mirror of the NVD API 2.0 data on GitHub (fkie-cad/nvd-json-data-feeds, pinned by commit in each manifest), with NVD's own yearly feed files as the fallback. The data and format are NVD's; only the download route changes.
- **Why:** In test runs NVD's servers timed out (API) or throttled downloads to about 20 KB/s (feed files: 109 minutes), close to the job's two-hour limit.
- **Results affected:** None; same records. Each manifest names the route used.

<a id="d07"></a>
### 7. 22 Oct 2026 · 8 (hand check of AI-credit matches)

**Status:** Adopted 22 Oct 2026; **confirmed 22 Dec 2026** (author, freeze item 12)

- **What changed:** Clear-cut AI credits are accepted without a hand check when a tool or model name (never a lab name alone) appears in a published role pattern ("in collaboration with X", "using X", "found by X", a model name with its version, "X agents", the tool thanked as reporter) or the CVE record types the credit as "tool", and no wording makes the AI the subject of the flaw (`config/ai_credit_auto_accept.yaml`, code `src/snapshot/autoaccept.py`). A seeded random 10% (at least 3) of auto-accepted texts is still shown to the author each quarter; a "no" suspends that pattern. Each auto-accepted row in `review/decisions.csv` records the rule that accepted it. To be confirmed at the 22 December core-freeze session.
- **Why:** Author's request to cut the hand-check load: on Q3 2026, 45 of 90 distinct credit texts are clear-cut, leaving 45 for the author. Made before any quarter was scored; the author's practice answers were not yet recorded.
- **Results affected:** T7 and cohort slot (d). T7 continues to be reported under the registered v1.0 list as well.

<a id="d08"></a>
### 8. 22 Oct 2026 · 8 and T7 reporting

**Status:** Range reporting adopted 22 Oct 2026; the direction rule **adopted 22 Dec 2026** (author, freeze item 14; row of that date); the ceiling was dropped 15 Dec 2026 (row of that date), so the rule reads floor and headline

- **What changed:** Addition, not a replacement: T7 is also reported as a range, floor (pattern-accepted credits only) to ceiling (all credits mentioning a listed AI term), around the registered hand-checked figure. Five earlier author decisions are re-shown unmarked each quarter and a consistency rate is published. Proposed (decision item 14): call T7's direction only when floor and ceiling agree.
- **Why:** Practice hand check showed many credits do not say how a flaw was found; the range shows how much borderline calls can matter, and agreement of both edges protects the trend from them.
- **Results affected:** T7 only. The registered hand-checked T7 is still reported.

<a id="d09"></a>
### 9. 22 Oct 2026 · 8 (automatic yes, `config/ai_credit_auto_accept.yaml` v1.1)

**Status:** Reversed 23 Oct 2026 (row dated 23 Oct, automatic yes v1.2)

- **What changed:** Removed the "in collaboration with X" pattern and bare "with X" from the automatic-yes rules.
- **Why:** In the practice hand check the author answered No to a spot-checked "in collaboration with Claude" credit, deliberately: the wording does not say what the AI did. Bare "with X" has the same ambiguity. Such credits now go to the author.
- **Results affected:** T7 floor and slot (d): on Q3 2026 test data the floor falls and more credits go to the hand check.

<a id="d10"></a>
### 10. 22 Oct 2026 · 11 (validation)

**Status:** Adopted 22 Oct 2026

- **What changed:** Implementation note: the five cases are counted as CVE-2024-3400, CVE-2025-3248, PaperCut CVE-2026-81578, PaperCut CVE-2026-82078 and the Zammad pair (both must pass). T_patch for the validation is the author's hand-checked fix date, made in the Hand Check app without seeing `prereg/ground_truth_reference.csv`. With only CISA KEV available as an exploitation source, T_exploit can pass only as "later, explained by free-source coverage"; this is reported as a known weakness until VulnCheck or Shadowserver data is available.
- **Why:** The registered text lists the cases without saying how pairs count, and does not say where T_patch comes from in the validation.
- **Results affected:** Validation only.

<a id="d11"></a>
### 11. 23 Oct 2026 · 2 (runs) and 8 (hand check)

**Status:** Adopted 23 Oct 2026

- **What changed:** Clarification, not a rule change: the automatic run on the 1st produces a draft evaluation, published once the author has reviewed it (within two days); the quarterly hand-check window runs from the 4th to the 28th, so answers are in for the final run on the 1st of the next month. `config/ai_credit_auto_accept.yaml` added to the locked files (`prereg/LOCKED.yaml`).
- **Why:** The pre-registration promises author approval of every release; the review step makes that explicit for provisional reports. Locking the automatic-yes rules means they cannot change without a logged deviation.
- **Results affected:** None; timing of publication only

<a id="d12"></a>
### 12. 23 Oct 2026 · 8 (automatic yes, `config/ai_credit_auto_accept.yaml` v1.2)

**Status:** Adopted 23 Oct 2026; superseded the same day by v1.3 (next row)

- **What changed:** A credit stating the finder worked "in collaboration with" an AI tool or an AI lab now counts as AI involvement and is accepted automatically (pattern `collaboration`, the only pattern in which a lab name qualifies). Affiliation alone ("X of OpenAI") and bare "with X" still go to the author. Reverses the 22 Oct removal.
- **Why:** Author's decision after a full review: credits do not say what the AI did, and splitting that hair adds judgment without adding information; a stated collaboration is taken as involvement. Q3 2026: 76 of 297 AI-term CVEs use this wording (39 naming a tool, 37 a lab only).
- **Results affected:** T7 floor and hand-checked figure: Q3 2026 floor 0.43% to 0.53%; ceiling unchanged (0.81%); slot (d) candidates with such credits pass without a hand check

<a id="d13"></a>
### 13. 23 Oct 2026 · 3 (T7, I8) and 8 (automatic yes, `config/ai_credit_auto_accept.yaml` v1.3)

**Status:** Adopted 23 Oct 2026; to be re-evaluated on pilot data in Feb 2027

- **What changed:** T7 headline: a credit that mentions an AI tool or a frontier AI lab in any wording counts as AI involvement (pattern `mention`; affiliation such as "X of OpenAI" and bare "with Claude" included; Qihoo 360, a security company, excluded). The registered narrower measure, credits naming an AI tool in a clear role, is computed automatically and reported alongside as the low end of the T7 range; a direction is called only when both move the same way. To be re-evaluated on the Q4 2026 pilot data in February 2027, before the 15 March 2027 review.
- **Why:** Author's decision: people credited from an AI company can be taken to be using AI; credits rarely say how a flaw was found, and per-credit judgment adds work without adding information. Keeping the narrow figure alongside shows how much rests on that assumption (for example, growth in labs' security staff would raise the headline without any change in AI use).
- **Results affected:** T7: Q3 2026 test data headline 0.81%, narrow 0.43% of 36,732 CVEs. AI-credit hand checks reduce to spot checks and rare edge cases (name collisions, AI as the subject of the flaw). Slot (d) candidates pass without a hand check

<a id="d14"></a>
### 14. 23 Oct 2026 · 3 (T1(a)), 8, 9

**Status:** Adopted 23 Oct 2026; **confirmed 22 Dec 2026** (author, freeze item 0)

- **What changed:** T1(a), the race, is computed on every CVE first added to CISA KEV in the quarter (older CVEs included) as the median days from the fix (T_patch) to first exploitation, with fix dates from vendor sources and flagged cases hand-checked. The registered cohort-based T1(a) is reported alongside for four quarters. The share exploited before any fix existed is not scored; it stays exploratory (X10) and may be promoted at a March review. Cohort selection unchanged.
- **Why:** The registered cohort holds 0.3 to 0.4 exploited flaws a quarter (back-test, Q2-Q3 2026), so the registered median is almost never estimable; the zero-day share moves about 7 points either way from one quarter's 75-100 flaws and is a minimum (KEV waits for remediation guidance). Author's decision; to be confirmed at the 22 December 2026 freeze session (wording corrected 4 Dec 2026: the session has not yet been held).
- **Results affected:** T1(a): estimable every quarter; Q2-Q3 2026 preview at least 15 and 8 days. Labels for T1(a) start with the first scored quarter as before

<a id="d15"></a>
### 15. 24 Oct 2026 · 9 (software)

**Status:** Adopted 24 Oct 2026

- **What changed:** Implementation note, not a rule change: the lockfile promised in section 9 is added (`requirements.lock`, hash-locked, versions as available on 23 Oct 2026); all workflows install from it, GitHub Actions are pinned to commit SHAs and Python to 3.12.15, and each run manifest records the environment. Committed build folders, which held stale copies of the code, are removed.
- **Why:** Section 9 says versions are pinned in the lockfile at the frozen commit, but none existed: `pyproject.toml` gives only minimum versions, so each run installed the newest releases. Found in the statistical review (`docs/STATISTICAL_REVIEW_2026-10-24.md`, point 8). No quarterly result had been computed.
- **Results affected:** None expected: the lock holds the newest releases as of 23 Oct 2026, which the October test runs installed

<a id="d16"></a>
### 16. 2 Dec 2026 · Exploratory measures (X3, AI-attack log)

**Status:** Adopted 2 Dec 2026

- **What changed:** Addition, exploratory only, never scored: each logged case is coded for its way in (`way_in`: known_flaw, new_flaw, misconfiguration, credentials, other, not_stated), read from the case's primary report, with the CVE linked where one is named; from the January 2027 pilot. Author's decision 30 Nov 2026 (`docs/BUILD_OUT.md` item 59a).
- **Why:** Shows whether AI-run attacks get in through known flaws, the part the race measures, or another way.
- **Results affected:** None (exploratory).

<a id="d17"></a>
### 17. 6 Dec 2026 · Reporting of labels

**Status:** Adopted 6 Dec 2026 (author; decision item 19, decided before any scored result)

- **What changed:** Addition: each Rising, Falling or Steady label is printed as registered, followed by "supported" or "not supported by the check" (a simple statistical test) and the number of flaws it rests on; with fewer than 10 flaws the label reads "too few cases" instead of a direction. The registered labelling rule is unchanged.
- **Why:** The study's simulation shows the registered two-quarter rule labels pure noise in about half of quarters; the check cuts that to about one in eight. Decided before any results so it cannot look chosen to suit one.
- **Results affected:** Every published label (how it is printed; below 10 flaws, no direction is shown)

<a id="d18"></a>
### 18. 6 Dec 2026 · 8 (hand check)

**Status:** Adopted 6 Dec 2026 (author; decision item 20)

- **What changed:** Addition: fix and attack dates are stored as ranges; 20 earlier answers are re-shown unmarked each quarter; a blind second coder answers 20 items; pass mark 80% raw agreement and AC1 at least 0.7, below which the quarter is recoded with tightened notes and the release says so; cards are blind (no attack date); if no human second coder is available, a blind Claude check is reported as an "AI backup check".
- **Why:** Tests whether the hand checks are reliable, with a pass mark fixed before any hand-check data.
- **Results affected:** Hand-checked dates and AI-credit decisions; reliability reported each quarter

<a id="d19"></a>
### 19. 6 Dec 2026 · 8 (fix-date hand check)

**Status:** Adopted 6 Dec 2026 (author; decision item 29)

- **What changed:** Change to which fix dates are checked by hand: every flaw first attacked before, or within 7 days after, its fix is checked in full, and the rest are sampled; the script makes the choice and the checker sees only the fix evidence, never the attack date or the reason a flaw was picked. Every flagged revision and every flaw whose sources disagree by more than a day is still checked.
- **Why:** Puts the effort where a day's error changes the result, with blinding so knowing a flaw is a close call cannot bias the date.
- **Results affected:** T1(a) and the attacked-before-fix share

<a id="d20"></a>
### 20. 6 Dec 2026 · Reporting

**Status:** Adopted 6 Dec 2026 (author; new item N2 from the 4 Dec outside review)

- **What changed:** Addition: beside each headline figure, a version computed only from CISA's public files, which anyone can rerun. It never decides a label.
- **Why:** Some inputs (VulnCheck's list) cannot be published record by record; this lets outsiders check the method end to end.
- **Results affected:** None (reporting only)

<a id="d21"></a>
### 21. 6 Dec 2026 · Runs and annual check

**Status:** Adopted 6 Dec 2026 (author; decision item 21)

- **What changed:** Addition: all four 2027 quarters are re-run on 1 April 2028 and published as a completeness addendum to the March 2028 annual check; published labels never change because of it.
- **Why:** Each quarter's last month gets only about a month of follow-up in the final run; the re-run shows how much that understated the figures.
- **Results affected:** None (addendum only)

<a id="d22"></a>
### 22. 6 Dec 2026 · Data sources

**Status:** Adopted 6 Dec 2026 (author; decision item 27)

- **What changed:** Addition: if a core source stops or changes, the CVE record and vendor advisories substitute for NVD fields, and OSV or the EU vulnerability database for a pause of the CVE programme or CISA's list; a measure is declared a gap for a quarter if its source is missing for more than 30 days of it; every substitution is shown on the release and logged.
- **Why:** Decided before any source fails (NIST already cut NVD enrichment in 2026), so the substitute is not chosen after seeing what it shows.
- **Results affected:** Any quarter in which a core source fails

<a id="d23"></a>
### 23. 6 Dec 2026 · Lock list (`prereg/LOCKED.yaml`)

**Status:** Adopted in principle 6 Dec 2026 (author; decision item 22); file list reviewed and adopted 22 Dec 2026 (author, core-freeze session: "Lock list adopted with today's additions"; status updated in the 27 Dec deep dive)

- **What changed:** The lock with the core is widened from the data-collection workflows and the container to include the scoring code (the race, evaluation and events modules); locked items change only at the March review or to fix a breakage, each with a dated row here.
- **Why:** The 4 Dec 2026 outside review found a scored result could change without touching a locked file.
- **Results affected:** None directly; protects every scored result

<a id="d24"></a>
### 24. 15 Dec 2026 · I8 / T7 (AI-credited share)

**Status:** Adopted 15 Dec 2026 (author; decision items 13 and 14, from the 15 Dec full dry run)

- **What changed:** Reported as two figures: the floor (an AI tool named in a clear role) and the headline (an AI tool, or an AI company named in the credit in any way, including a person credited by affiliation with an AI company and a company named with no role). The ceiling is no longer reported.
- **Why:** Under the 23 Oct 2026 rule the ceiling always equals the headline (both dry runs); the author confirmed the rule on 15 Dec: "Count them all as AI if the person reporting is associated with an AI company."
- **Results affected:** Presentation of T7; no figure changes

<a id="d25"></a>
### 25. 15 Dec 2026 · I6 (agreement among the exploitation lists; methods check, never labelled)

**Status:** Adopted 15 Dec 2026 (author; from the 15 Dec full dry run)

- **What changed:** Cohen's kappa is not reported. I6 reports the share of CISA KEV flaws also on VulnCheck KEV, the share on VulnCheck KEV only, and the median days VulnCheck KEV lists a shared flaw before CISA; Shadowserver joins the same shares when its data arrives (Fleiss' kappa likewise dropped).
- **Why:** CISA KEV was wholly inside VulnCheck KEV in the dry run window, so kappa is 0 whatever the real agreement; the shares say what kappa was meant to show.
- **Results affected:** I6 only (never labelled)

<a id="d26"></a>
### 26. 19 Dec 2026 · I5 / T5 (discovery pressure)

**Status:** Adopted 19 Dec 2026 (author, decided early by cards; decision item 25); **Withdrawn 19 Dec 2026 (author, "I want to revaluate item 25 and take back my changes of choseing option 3"); item 25 reopened.**

- **What changed:** The measure is the seasonally adjusted level of monthly published CVE records (Section 9), with the year-over-year growth rate (Section 6) printed beside it as a descriptive figure and the PELT changepoint flag (February 2026). Its baseline starts after the February 2026 break: each quarter is compared with the median of the quarters before it from 2026Q2 on, at most four and at least two, so Q4 2026 rests on two quarters and Q1 2027 on three (stated on the page); the usual four-quarter median resumes once it holds only post-break quarters. The registered rule's label (four preceding quarters) is reported beside it for four quarters.
- **Why:** The 2026 surge (about threefold, broad across issuers, confirmed against NVD within 0.3%) sits inside the registered baseline year; the registered text was also inconsistent on the form (growth rate in Section 6, level in Section 9). A rule chosen after seeing the data, so logged as a deviation and shown side by side (docs/CHANGE_POLICY.md section 4). Notes: docs/decisions/I5_BASELINE_NOTES.md.
- **Results affected:** (not given in the original row)

<a id="d27"></a>
### 27. 19 Dec 2026 · I5 / T5 (discovery pressure)

**Status:** Adopted 19 Dec 2026 (author, decided early by cards after re-evaluating; decision item 25). A clarification, not a change of rule

- **What changed:** The scored form is the seasonally adjusted level of monthly published CVE records (Section 9: log-transformed, STL), compared with the registered baseline, the median of the four preceding quarters (Section 4), with the PELT changepoint flag (the early-2026 break; the month flagged depends on the PELT settings fixed before the freeze). The year-over-year growth rate (Section 6) is printed beside the label as a descriptive figure. While the baseline still holds pre-break quarters, the label text says the rise is one step in 2026 rather than a continuing climb, and that part of it comes from a few issuers assigning many more identifiers.
- **Why:** The registration described I5 as a growth rate (Section 6) and T5 as an adjusted level (Section 9); this settles the form in favour of the method section without changing the baseline or the label rule. Replaces the option 3 row above, withdrawn the same day. Notes: docs/decisions/I5_BASELINE_NOTES.md.
- **Results affected:** (not given in the original row)

<a id="d28"></a>
### 28. 19 Dec 2026 · T5 (and, when built, T6 and T7 monthly series)

**Status:** Adopted 19 Dec 2026 (author, by card: "Standard rules"; Claude's proposal). A clarification: Section 9 names the methods but no settings

- **What changed:** STL on log monthly counts, period 12, robust, stable seasonal smoother (35), fitted only on complete calendar years before the evaluated quarter's year; the current year's months use each calendar month's average factor over the last three fitted years; the quarter's adjusted value is the sum of its three adjusted months. PELT on the log series, l2 cost, minimum segment six months, penalty 2 x sigma^2 x log(n) with sigma from the median absolute month-to-month change; a break is reported as the first month of the new level. Code: src/snapshot/series.py.
- **Why:** Settings fixed by standard rules rather than chosen by looking at the result; set after the data had been seen (the 2026 series), which is stated here. With them the 2026 break is flagged at March 2026 (the old level ends in February), alongside earlier steps in 2019, 2022 and 2024.
- **Results affected:** (not given in the original row)

<a id="d29"></a>
### 29. 19 Dec 2026 · T7 (AI-credited share)

**Status:** Adopted 19 Dec 2026 (author, by card: "Adjust now"; Claude had recommended no adjustment, since a share of the same month's total largely cancels the publishing season). A clarification

- **What changed:** The floor and headline monthly shares are seasonally adjusted with the same settings as T5 (STL on the log share, fitted on complete earlier years); months with no AI credits are set to half the smallest positive share so the log exists; the quarter's value is the mean of its three adjusted months. Direction still follows the adopted rule (floor and headline must agree). Code: src/snapshot/series.py, t7_adjusted_share.
- **Why:** AI credits begin in February 2026, so the fitted seasonal pattern is nearly flat until real history builds up; the adjusted share therefore stays close to the raw share during 2027. Stated so readers know the adjustment's limits.
- **Results affected:** (not given in the original row)

<a id="d30"></a>
### 30. 19 Dec 2026 · T6 (a) (ransomware postings)

**Status:** Adopted 19 Dec 2026 (author, by card: "Background + backfill")

- **What changed:** The seasonally adjusted series (Section 9, T5 settings) reads the published monthly background totals (data/background/, from January 2023), extended each quarter with the study's own collection, with the evaluated bundle's months on top; July to September 2026 filled by the approved backfill task (three requests, 30 minutes apart, totals only).
- **Why:** The quarterly bundle holds only its own quarter, so the series needs a kept history; totals only, as ransomware.live's permission requires.
- **Results affected:** (not given in the original row)

<a id="d31"></a>
### 31. 22 Dec 2026 · T6 (b) (SEC cyber-incident filings)

**Status:** Adopted 22 Dec 2026 (author, by card: "All three, filtered"; Claude's recommendation)

- **What changed:** Counted from the pilot: Form 8-K filings under Item 1.05, plus Items 8.01 and 7.01 where the 8-K's own text or a press-release exhibit (EX-99) describes an incident at the company (strict reading, as in the 15 Dec dry run); attached contracts, agreements and other exhibits are not read. The filter is applied by EDGAR file type before the strict reading. The Item 1.05 count alone is printed beside the total so the registered measure stays visible.
- **Why:** The author's hand check of 20 strictly matched filings that morning: companies reported every real incident as a voluntary 8.01 filing, and every false match was a contract or risk-factor exhibit whose security text promises there was no incident.
- **Results affected:** T6 (b) counts from Q4 2026; Item 1.05 alone unchanged and shown beside

<a id="d32"></a>
### 32. 22 Dec 2026 · Fix dates (T1, T2, T3 race clock)

**Status:** Adopted 22 Dec 2026 (author, by card: "Use release date"; Claude's recommendation; freeze item N4)

- **What changed:** Where a fix date comes from a code commit or a security advisory, the date used is the release date of the first released version containing the fix; the commit or advisory date is kept beside it. Where no release can be found, the earlier date is kept and the flaw is flagged for the hand check. If the lookup is not reliable by 28 Dec 2026, the fallback is flag-only (dates unchanged, every such date sent to the hand check), recorded here.
- **Why:** The author's full-dry-run hand check (22 Dec): of 14 fix dates checked, 3 were corrected, two of them by three to four weeks from the commit or advisory to the release users could install, which makes defenders look faster than they are.
- **Results affected:** Fix-date-based measures from Q4 2026

<a id="d33"></a>
### 33. 22 Dec 2026 · Root-cause tag (descriptive breakdown of T-measures)

**Status:** Adopted 22 Dec 2026 (author, by card; Claude's recommendation; freeze item 1)

- **What changed:** The root-cause map v1.1 (proposals/root_cause_map_v1.1.yaml) replaces v1.0: common unmapped CWEs added to existing classes, and five classes added (cryptography and verification, resource exhaustion, information exposure, race conditions, unspecific input validation). The baseline year is re-sorted with v1.1 so comparisons use one map.
- **Why:** Under v1.0, 29% of cohort-eligible CVEs (38% of all) fell in other/unknown in the Q3 2026 test, mostly through CWEs the map did not cover; v1.1 lowers this to 14% (19% of all). The tag is descriptive and never selects flaws or sets a label.
- **Results affected:** Root-cause breakdowns from Q4 2026 and the re-sorted baseline; no label

<a id="d34"></a>
### 34. 22 Dec 2026 · T7 (AI-credited share), direction label

**Status:** Adopted 22 Dec 2026 (author, by card; Claude's recommendation; freeze item 14)

- **What changed:** T7 is labelled Rising or Falling only when both the floor (credits naming an AI tool) and the headline (tool, AI programme or AI company named) sit on the same side of their four-quarter baselines for two quarters running; otherwise the label reads "unclear". The headline is the figure shown first.
- **Why:** Since 15 Dec T7 is reported as floor and headline (no ceiling). Requiring both to agree keeps a label from resting on a change in how credits are written (for example labs naming themselves more often) rather than on AI-found flaws.
- **Results affected:** T7 labels from Q4 2026

<a id="d35"></a>
### 35. 22 Dec 2026 · T7 (AI-credited share), term list

**Status:** Adopted 22 Dec 2026 (author, by card; Claude's recommendation; freeze item 9)

- **What changed:** AI credit term list v1.3: watchlist names that clearly mean a tool or automated engine are promoted (tool names; ordinary-word names only in qualified phrases); 'human team?' companies stay watched. Built 23 Dec, before the 29 Dec freeze
- **Why:** The 2 Dec scan found the list missed about a third of disclosed AI credits (129 CVEs crediting watched tools)
- **Results affected:** T7 headline from the Q4 2026 pilot; T7 is still reported under the registered list v1.0 as well, so no history is rewritten

<a id="d36"></a>
### 36. 22 Dec 2026 · Cohort slot (a), edge devices

**Status:** Adopted 22 Dec 2026 (author, by card; Claude's recommendation; freeze item 10)

- **What changed:** The keyword 'gateway' matches only with VPN, remote access, SSL, secure or security (cohort rules v1.2)
- **Why:** Baseline year: 7 of 12 edge picks entered on 'gateway' alone; 6 were not edge devices
- **Results affected:** Baseline-year cohort re-drawn (seeded, repeatable); Q4 2026 pilot onward. Race measures unaffected

<a id="d37"></a>
### 37. 22 Dec 2026 · Cohort slot (d), AI-credited

**Status:** Decided 22 Dec 2026 (author, by card; freeze item 11)

- **What changed:** The internet-facing requirement (cohort rules, eligibility) does not apply to slot (d); the hand check for slot (d) confirms the AI credit only, as built
- **Why:** AI finders work mostly on open-source code (browsers, media and encryption libraries); in the baseline year only 5 of 12 months had an internet-facing AI-credited candidate
- **Results affected:** Slot (d) from the Q4 2026 pilot; reported with a note that it is not comparable with slots a-c on exposure. T7 unaffected

<a id="d38"></a>
### 38. 22 Dec 2026 · Reporting (beside T7)

**Status:** Adopted 22 Dec 2026 (author, by card; Claude's recommendation; freeze item 24)

- **What changed:** Addition, decides no label: an "AI in attacks this quarter" panel beside the AI-credit measure, from the X3 log (cases, confirmed share, known-flaw way in, corroborated cases listed beside, AI-victim cases apart), with pointers to X25 and X12
- **Why:** Readers see AI used by attackers next to AI used to find flaws, without a scored claim
- **Results affected:** None (context only), from the Q4 2026 pilot

<a id="d39"></a>
### 39. 22 Dec 2026 · Reporting (provisional and final)

**Status:** Adopted 22 Dec 2026 (author, by card; Claude's recommendation; freeze item 26)

- **What changed:** Addition, decides no label: a change is big if a label changes, a headline figure moves more than 20% or half its uncertainty width (whichever is larger), or the case count moves more than 20% or crosses 10; every final report opens with a "What changed since the provisional report" table giving each big change one of five causes
- **Why:** Explains provisional-to-final differences openly; the 17 Dec drift check found sources barely rewrite history
- **Results affected:** None (explanation only), from the Q4 2026 final (1 Feb 2027)

<a id="d40"></a>
### 40. 22 Dec 2026 · 3 (T1(a)), exploratory lines

**Status:** Adopted 22 Dec 2026 (author, by card; Claude's recommendation; freeze item 28)

- **What changed:** Addition, decides no label: for open-source flaws a "fix first public" date (earliest public fix commit or patch, by script) is recorded, with two exploratory lines each quarter: the hidden window (median days to the CVE record) and a sensitivity check of T1(a) from that date
- **Why:** Fixes often go public in code weeks before the record (November 2026 research); the registered clock stays for scoring
- **Results affected:** None to the scored T1(a); two exploratory lines from the Q4 2026 pilot

<a id="d41"></a>
### 41. 22 Dec 2026 · Exploratory measures (X3, AI-attack log)

**Status:** Adopted 22 Dec 2026 (author, by cards; Claude's recommendation; freeze item N3)

- **What changed:** Addition, exploratory only: prompt injection is a way in (way_in prompt_injection); cases where an AI system is itself attacked or misled are logged (ai_role ai_system_attacked, ai_victim yes), marked apart and never counted as attacks that used AI
- **Why:** Agent-to-agent and prompt-injection attacks are growing (METR, 31 Aug 2026) and belong in the log without inflating its counts
- **Results affected:** None (exploratory); the X3 counts exclude AI-victim cases

<a id="d42"></a>
### 42. 23 Dec 2026 · X3 quarterly questions (exploratory)

**Status:** Adopted 23 Dec 2026 (Claude, within the author's go-ahead to move risk R7 up); month-only rule confirmed by the author the same day (card: "Keep the 15th")

- **What changed:** (1) The reporting-lag question (q6) and the race question (q1) now use attack dates known only to the month, counted as the 15th; the number of month-only dates is printed. (2) Under the six questions, two counts (risk R7, watch-list W14): cases found by routes already in use before the quarter (dated in config/exploratory.yaml, X3 route_starts) and cases from all routes, with a note when fewer than half come from the older routes.
- **Why:** The attack-date back-fill of 23 Dec found that many reports give the attack date only to the month; the lag question had silently left those out. The two counts were planned for 30 Dec so growth from wider looking is not read as more attacks.
- **Results affected:** X3 Part 2 tables from Q4 2026; exploratory only, no label

<a id="d43"></a>
### 43. 24 Dec 2026 · Exploratory measures (X3, AI-attack log), wording

**Status:** Adopted 24 Dec 2026 (author: "Yes and process a deviation to update all of them")

- **What changed:** The conference source is called a sweep, not a scan; nothing about what is collected changes. In the locked X3 sweep settings (config/exploratory.yaml), "Conference talk lists, scanned twice a year" now reads "swept twice a year"; the same word is changed in the method description, the schedule task ("Sweep conference talk lists for AI-attack cases") and the attack-log catalogue label. The lock checksum for the X3 sweep block is renewed.
- **Why:** The study reads public talk lists; it never scans anyone's systems, and "scan" suggested otherwise (author, 24 Dec).
- **Results affected:** None (wording only; same conferences, same timing, same rules)

<a id="d44"></a>
### 44. 25 Dec 2026 · Exploratory measures (X3, AI-attack log), sweep date

**Status:** Adopted 25 Dec 2026 (author: "With all that you have to do on 2 January, the conference sweep and the quarterly web sweep can be done on a lighter day. I just want the data to be available for the pilot run reports.")

- **What changed:** The quarterly web sweep moves from the 2nd to the 3rd of January, April, July and October, in the locked X3 sweep settings (config/exploratory.yaml) and the schedule; the conference sweep (not locked) moves with it to the 3rd of January and July. The lock checksum for the X3 sweep block is renewed.
- **Why:** The 2nd is the provisional publish day. The 3rd is free of other Claude work and still comes before the hand-check window opens on the 4th, so the sweep's candidates are checked by the author and appear in the pilot reports as planned.
- **Results affected:** None (one day later; same searches, same quarter covered, same rules)

<a id="d45"></a>
### 45. 26 Dec 2026 · Correction to entries 26 to 30 (results affected)

**Status:** Correction, 26 Dec 2026 (author: "yes", after reviewing the five entries). Written a week after the decisions; it changes none of them

- **What changed:** The "Results affected" cells missing from the five entries of 19 Dec 2026 are supplied here, so each states its effect; the entries themselves are left as written.
  - [Entry 26](#d26), I5 / T5 baseline after the 2026 break: **none**; withdrawn the same day, never applied.
  - [Entry 27](#d27), I5 / T5 form: the discovery-pressure figure is reported as the seasonally adjusted level of monthly published CVE records, with the year-over-year growth rate printed beside it; the registered four-quarter baseline and the label rule are unchanged.
  - [Entry 28](#d28), Section 9 settings: the seasonally adjusted values and the month a break is flagged, for the T5 series and, as each is built, the T6 and T7 monthly series (the 2026 break flagged at March 2026).
  - [Entry 29](#d29), T7 adjustment: the quarterly AI-credited share (floor and headline) is the mean of three adjusted months; during 2027 it stays close to the raw share, as the seasonal pattern is nearly flat until history builds.
  - [Entry 30](#d30), T6 (a) history: the ransomware series' history (the published background totals from January 2023 plus the study's own collection, July to September 2026 backfilled); each quarter's own counts are unchanged.
- **Why:** Every entry should state which results it affects; these five were written before that cell was part of the form. Supplied before the 29 Dec freeze, which points to this log.
- **Results affected:** None (a record correction only)

<a id="d46"></a>
### 46. 2 Jan 2027 · Container's pinned packages (requirements.lock), security patch

**Status:** Adopted 2 Jan 2027 (author, card: "Update now (Recommended)"), after the core freeze (core-v1.2); the first change to a locked file.

- **What changed:** pyarrow moves from 26.0.0 to the patch release 26.0.1 in requirements.lock (and its copy requirements.txt), with the new release's published hashes. Nothing else changes. The lock checksum for requirements.lock in prereg/LOCKED.yaml is updated to point to this entry.
- **Why:** A critical flaw in the Brotli decoder bundled with pyarrow (CVE-2026-111497, GitHub advisory GHSA-9v8h-qqgm-4m35) is fixed in 26.0.1. The study barely exposes it (its own data files do not use Brotli compression), but the final run of 1 February and later runs should not use a library with a known critical flaw.
- **Results affected:** None expected (a patch release; same code paths, same files). Checked by the test suite on 2 Jan 2027 and by the scheduled rebuild check of the latest frozen bundle (10 Jan 2027), which must reproduce the pilot's figures exactly; any difference is reported here.

