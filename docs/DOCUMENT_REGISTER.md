# Critical documents register (updated 14 Dec 2026)

The documents the study depends on: what each is for, who keeps it, where every copy lives,
whether it is a **reference** document (rules and procedures, changed rarely and deliberately) or
a **living record** (changes as the study runs), and when it locks. Built 16 Nov 2026 at the
author's request; kept current at every sync review until the lock. After the pilot, Claude cleans
up this list and checks every cross-reference by 10 Feb 2027; the author approves the lock on
17 Feb 2027 (schedule items `document-cleanup` and `document-lock`).

**Lock scope (author's decision, 16 Nov 2026: option 1).** Only the **reference** documents lock:
each is fingerprinted (like the locked core) and the checks fail if one changes without a dated,
logged entry under `docs/CHANGE_POLICY.md`. **Living records stay open** (session logs,
correspondence, the inquiry log, WHATS-DUE, the permissions and terms registers, the primary-chat
note, the schedule), so the study keeps running. Locking everything (option 2) was set aside: it
would stop the daily records, permission updates and a change of primary chat. The "Locks" column
gives each document's lock date; the final list is confirmed on 17 Feb 2027.

Copies: **P** = Claude project doc (`claude/...`), **A** = Claude artifact or Claude Doc (links in
the private artifact map, `exploratory/docs/artifacts/README.md`), **D** = Drive. "Private" means
the private repository `pagagne/snapshot-manual`; everything else is in this public repository.

## 1. The registered study (already locked)

| Document | Purpose | Keeper | Copies | Kind | Locks |
|---|---|---|---|---|---|
| `prereg/PREREGISTRATION.md` | The registered plan (OSF DOI 10.17605/OSF.IO/3XT82) | Author | OSF | Reference | Locked since 20 Oct 2026 (`prereg/LOCKED.yaml`) |
| `prereg/LOCKED.yaml` | Checksums of the locked core | Claude | - | Reference | Changes only with a deviation |
| `prereg/DEVIATIONS.md` | Every change to the registered plan | Claude, author approves | - | Living (new entries only) | Entries never edited; locked with the procedures in Feb 2027 |
| `prereg/ground_truth_reference.csv` | Validation answers, recorded in advance | Claude | - | Reference | Locked (written before the run) |

## 2. How the study is run

| Document | Purpose | Keeper | Copies | Kind | Locks |
|---|---|---|---|---|---|
| `docs/schedule/schedule.yaml` | Every dated task by owner; the single source for dates | Claude | Calendar feed, README table | Living | Never (dates move by logged edits) |
| `docs/ANNUAL_PLAN.md` | The schedule as one table (generated) | Generated | P `annual-plan.md` | Living | Never (generated) |
| `docs/OPERATIONS.md` | How the study runs without one chat | Claude | P `operations.md` | Reference | 17 Feb 2027 |
| `docs/SOP_MANUAL_RUNS.md` | Running workflows by hand; the one-primary-chat procedure | Claude, author adopts | P `sop-manual-runs.md` | Reference | Adopted 8 Feb 2027; locks 17 Feb |
| `docs/WORKFLOWS.md` | What each workflow does and how critical it is | Claude | P `workflows.md` | Reference | Workflows lock 29 Dec 2026; this page 17 Feb 2027 |
| `docs/SYNC_REVIEW.md` | Checklist that keeps copies in step | Claude | - | Reference | 17 Feb 2027 |
| `docs/LOCK_READINESS.md` | What to finish before the core freeze and the document lock; what keeps changing; the first report section by section | Claude | - | Living until the lock | Updated at each sync review; closed 17 Feb 2027 |
| Private `exploratory/docs/artifacts/copies.yaml` | Every copy outside its source file, with the fingerprint when last brought into step (`python -m snapshot.copies`) | Primary chat | - | Living | Never |
| `docs/HANDOVER.md` | Repository rules (24 Oct handover) | Claude | P `handover-session-1.md` | Reference | 17 Feb 2027 |
| `docs/HAND_CHECK.md` | Written rules for the hand decisions | Claude, author approves | - | Reference | 17 Feb 2027 |
| `docs/CHANGE_POLICY.md` | How anything locked may change | Author | - | Reference | Locked with the core, 29 Dec 2026 |
| `docs/PRIVACY.md` | Private by design | Claude | - | Reference | 17 Feb 2027 |
| `docs/DOCUMENT_REGISTER.md` | This register | Claude | - | Reference | Locked last, 17 Feb 2027 |

## 3. Handover and the primary chat (private)

| Document | Purpose | Keeper | Copies | Kind | Locks |
|---|---|---|---|---|---|
| `CURRENT_FACTS.md` (private root) | One page of current facts, read first by a new chat; its schedule block is rebuilt from the schedule each morning | Primary chat | P `CURRENT-FACTS.md` | Living (schedule block generated) | Never (living) |
| `START_HERE_NEW_CHAT.md` (private root) | Short reference for a new chat: setup, reading order, where things stand, tasks to recreate | Primary chat | P `START-HERE-NEW-CHAT.md` | Living (status section) | Sections 1-4 and 7: 17 Feb 2027; status section stays open |
| `PRIMARY_CHAT.md` (private root) | Names the primary chat | Primary chat | P `PRIMARY-CHAT.md` | Living | Never (changes on promotion) |
| `PROJECT_INSTRUCTIONS.md` (private root) | Source text of the project's custom instructions | Primary chat, author pastes | Project settings | Reference | 17 Feb 2027 |
| Project doc `claude/WHATS-DUE.md` | Next two weeks by owner (from the schedule) | Primary chat, each morning | - | Living | Never (generated) |

## 4. Methods and decisions

| Document | Purpose | Keeper | Copies | Kind | Locks |
|---|---|---|---|---|---|
| `docs/HOW_IT_WORKS.md` | Plain-language overview | Claude | A How It Works | Reference | 17 Feb 2027 |
| `docs/EVALUATION_FLOW.md` | How the data flows to each measure | Claude | - | Reference | 17 Feb 2027 |
| `docs/RESEARCH_PLAN.md` | Research window and its findings | Claude | - | Record | Closed after the pilot; locks 17 Feb 2027 |
| `docs/CORE_FREEZE_DECISIONS.md` | The 21 Dec decisions | Claude, author decides | - | Record | Closed after 21 Dec 2026 |
| `docs/decisions/*.md` | Decision sheets | Claude | - | Record | Each closes when decided |
| `docs/PILOT_EXPECTATIONS.md` | Expectations written before the pilot | Author | P `pilot-expectations.md` | Reference | Fixed record of 26 Oct 2026 |
| `docs/EXPLORATORY_MEASURES.md` | Every exploratory measure (X records) in plain words; generated from `config/exploratory.yaml` | Generated | - | Living | Never (generated) |
| `docs/INDEPENDENT_REVIEW.md` | Plan for the adversarial review by a separate clean chat (about 3 Feb 2027) | Claude, author approves | - | Reference | 17 Feb 2027 |

## 4a. Volunteer roles

| Document | Purpose | Keeper | Copies | Kind | Locks |
|---|---|---|---|---|---|
| `docs/reviewer/PILOT_WITNESS.md` | The pilot-witness role | Claude, author approves | Google Doc "Volunteer Roles" (D), Claude page (A), Handshake posting | Reference | When the witness is confirmed (Dec 2026) |
| `docs/reviewer/INVITATION.md` | The independent reviewer's invitation | Claude, author approves | A Invitation | Reference | 17 Feb 2027 |
| `docs/reviewer/SECOND_CODER.md` | The second-checker role | Claude, author approves | Google Doc "Volunteer Roles" | Reference | 17 Feb 2027 |
| README "Volunteer roles" section | Shows the three roles on the landing page | Claude, author approves wording | - | Reference | With the landing page |

## 5. Sources and permissions

| Document | Purpose | Keeper | Copies | Kind | Locks |
|---|---|---|---|---|---|
| `docs/PERMISSIONS.md` | Every data permission asked for and given | Claude | - | Living | Never (permissions change) |
| `docs/TERMS_OF_USE.md` | Each source's terms and request limits | Claude | - | Living | Never (terms change; watched weekly) |
| `docs/CREDITS.md` | Credit line and basis for every source; generated from `config/credits.yaml` | Generated | README, website | Living | Never (generated) |
| `config/sources.yaml` | Source switches (publish on or off) | Claude, author approves | - | Reference | With the core, 29 Dec 2026 |

## 6. Living records (never locked)

| Document | Purpose | Keeper | Copies |
|---|---|---|---|
| Session logs (private `exploratory/sessions/`) | What was asked, decided and done each day | Primary chat | P `session-logs.md` |
| Correspondence index | Every exchange with an outside organisation | Primary chat | P `correspondence.md`, D `correspondence/` |
| `docs/INQUIRIES.md` | News, ideas and how the plan handles them | Claude | - |
| Private `exploratory/docs/RISK_REVIEW.md` | Safeguards and the watch list | Claude | - |
| Private `exploratory/docs/artifacts/README.md` | Map of files to their Claude copies | Claude | - |
| `docs/cases/*.md` | Case notes | Claude | - |
| `docs/BUILD_OUT.md` | Questions put to the author and the answers agreed, by date | Primary chat | - |
| `docs/WEBSITE.md` | How the project website is built and switched on (`PAGES_ON`, 4 Dec) | Claude | - |

## 6a. Historical reviews (closed; kept as dated snapshots)

Accurate as of their dates; not current rules. Later decisions live in the deviations log, the
core-freeze decisions and the schedule.

| Document | What it was | Date |
|---|---|---|
| `docs/STATISTICAL_REVIEW_2026-10-24.md` | Response to an outside statistical evaluation | 24 Oct 2026 (last touched 5 Nov) |
| `docs/INDICATOR_REVIEW_2026-10-29.md` | Review of the eight registered indicators | 29 Oct 2026 |
| `docs/RECONCILIATION_2026-10.md` | Reconciliation with the October "Is AI Cleaning Up the Internet?" assessment | 23 Oct 2026 |

## 7. The manual

"The Snapshot" (`config/manual.yaml`) assembles every study document into one private manual;
Checks fails if a document in the docs folders is left out of it. Since 16 Nov 2026 its private
edition also carries the three handover files of section 3. This register says which documents
are critical; the manual's contents page is the full index.
