# How the quarterly report is built (updated 27 Dec 2026)

Every quarter the study collects public data about software flaws and answers a small set
of questions about them. The work runs on four separate tracks. This page explains each
track in plain terms: what goes in, what is checked by hand, and what the report says.

In the diagrams, **yellow boxes** are checks done by hand by the author, **blue boxes** are
findings that appear in the report, and **dashed grey boxes** are findings that cannot be
reported yet or are still being decided.

**Words used on this page**
- **Flaw:** a security weakness in a piece of software that has been given a public ID
  (a "CVE" number).
- **Serious:** rated 8 or higher out of 10 for severity, or rated "critical" by the vendor.
- **Fix:** the update from the software maker that closes the flaw.
- **Attacked:** there is public evidence that criminals or other attackers have used the flaw.
  The main source is CISA (the US Cybersecurity and Infrastructure Security Agency), which
  keeps a list of flaws known to be attacked.
- **Zero-day:** a flaw attacked before any fix existed.

## Overview: four tracks

```mermaid
flowchart LR
  S["Public data,<br/>collected every quarter"] --> A["Track A<br/>A random sample of<br/>new serious flaws"]
  S --> B["Track B<br/>Every flaw attackers<br/>started using this quarter"]
  S --> C["Track C<br/>Who found the flaws:<br/>was AI involved?"]
  S --> D["Track D<br/>Background trends:<br/>flaw volume and visible harm"]
  A --> R["Quarterly report"]
  B --> R
  C --> R
  D --> R
  classDef track fill:#e3effc,stroke:#2a6bb5,color:#123
  class A,B,C,D track
```

| Track | Question the report answers | Status |
|---|---|---|
| A | Once a fix exists, how fast do exposed systems on the internet get updated? | Waiting for outside exposure data (Shadowserver) |
| B | How soon are flaws attacked, how old are they, and is the fix usually out first? | Reported now (race measure adopted 23 Oct 2026, confirmed at the 22 Dec 2026 session) |
| C | How often are flaws found with the help of AI tools? | Reported now |
| D | Is the number of flaws found rising, and is visible harm rising or falling? | Reported now |

## How the data flows

![Every number follows one path from free sources to publication](diagrams/architecture.svg)

Each quarter an automatic job on GitHub pulls the data from free public sources, freezes an
exact copy (so every number can be recomputed later), checks it, and applies the rules for
picking flaws. The check includes each source's row count against its last four quarters: a
source with no rows, or fewer than half its usual number, holds the release until the author
decides (risk R9). The author's hand checks are added, Claude drafts the analysis, and the
author approves it before anything is published. Every report page carries the credits each
source asks for (`docs/CREDITS.md`). GreyNoise and the SANS honeypot data come in through their
own scheduled runs rather than the quarterly pull, and stay private until reported.

**Every core source has now answered.** Shadowserver, asked on 20 October 2026 and followed up on
10 and 28 November, said yes on 29 November 2026 (download by script for the study,
non-commercial, citing Shadowserver). Its dashboard does not accept connections from GitHub's
servers and will not be opened to them (14 December), so its exposure figures are read by hand, as
Shadowserver allowed, and cited; its honeypot data comes through an API key issued on 14 December,
whose secret is still on its way. A source that says no is dropped and the change is logged publicly; until a
source says yes, nothing derived from it is published.


### The Normalize step: what happens to the data before analysis

Added 4 Dec 2026 at the author's request, as the plain explanation to give when asked how the
collected data is handled. "Normalize" is the stage where the raw data just collected is checked
and tidied before any analysis. It does three things.

1. **Data checks: is what came in usable?** Every source arrives in its own format (CVE records,
   CISA's list of attacked flaws, NVD, the attack-likelihood scores and so on). The first job is
   to put them into one common shape, so a flaw's ID, dates and scores line up across sources.
   An automatic quality report (`snapshot.quality`) then looks for problems: missing fields,
   dates that make no sense, and sudden jumps or drops compared with what that source normally
   looks like. The report is published with every run, so anyone can see what was found.
2. **Row counts against history: did a source come in short?** For each source, the run counts
   the records that arrived and compares them with the average of the same source's last four
   quarters. If a source sends nothing, or fewer than half its usual number, the run does not
   carry on quietly: it opens a "Release hold" issue on GitHub, and nothing from that quarter is
   published until the author has looked at it and decided (for example, re-run the pull, or
   report that measure as not available). A source outage can never look like a real change on
   the internet. This is safeguard R9 in the risk review; what to do when a hold opens is in
   `docs/SOP_MANUAL_RUNS.md`, section 6, step 6.
3. **The cohort rule: which flaws are studied closely?** Thousands of serious flaws are published
   each quarter, too many to follow one by one, so the registered plan fixes how a small sample
   is chosen (Track A below): up to 12 a quarter, one per group per month, in four groups
   (firewalls and VPNs; web and collaboration software; other internet-facing software; flaws
   credited to an AI tool). Within each group the pick is a seeded random draw: each eligible
   flaw gets a scrambled number (a SHA-256 key) calculated from the study name, the month, the
   group and the flaw's ID, and the lowest number wins (`snapshot.cohort`). Nobody chooses, the
   draw never looks at whether a flaw was later attacked, and anyone can repeat it and get the
   same picks. A group with no eligible flaw that month stays empty rather than being filled by
   hand. For the race measure (Track B) there is no sample: every flaw newly added to CISA's
   attacked list that quarter is counted.

In one sentence: before any numbers are worked out, the data is put into one format, checked for
gaps and odd changes, held back if a source came in short, and the study sample is picked by a
fixed random draw that no one can steer. The author's hand checks and the analysis come next.

## Track A: a fair sample of new serious flaws

```mermaid
flowchart TD
  A1["All serious flaws<br/>published this month"] --> A2["Sorted into four groups<br/>firewalls & VPNs · web & collaboration<br/>other internet-facing · credited to an AI tool"]
  A2 --> A3["A fair random pick:<br/>one flaw per group per month"]
  A3 --> A4{"Hand check:<br/>does it qualify?"}
  A4 -- "no: take the next<br/>flaw in the random order" --> A3
  A4 -- "yes" --> A5["Hand check:<br/>when was the fix released?"]
  A5 --> A6["Followed for 90 days"]
  A6 --> A7["Report: how fast exposed<br/>systems get patched<br/><i>(needs outside exposure data)</i>"]
  classDef you fill:#fff4d6,stroke:#b8860b,color:#222
  classDef out fill:#e3effc,stroke:#2a6bb5,color:#123
  class A4,A5 you
  class A7 out
```

**What happens.** Each month, every newly published serious flaw is sorted into one of four
groups: firewalls and VPNs; web and collaboration software; other software reachable from the
internet; and flaws whose finders credit an AI tool. One flaw per group is then picked by a
fixed random draw that anyone can repeat, so nobody chooses which flaws are studied. That
gives up to 12 flaws a quarter.

**What is checked by hand.** Whether the pick really qualifies (for the "other" group: can it
be reached from the internet? for the AI group: did an AI tool really take part? It need not be reachable from the internet,
author, 22 Dec 2026). If not, the
next flaw in the random order is used. Then the date the fix was released is confirmed from
the software maker's own announcement.

**What the report will say.** For each flaw, how quickly the number of vulnerable systems
visible on the internet fell after the fix. This needs internet exposure data over time.
Shadowserver gave permission on 29 Nov 2026, but its dashboard will not accept the study's scripts,
and a reading by hand gives a one-day snapshot rather than the series this measure needs; until a
series route exists, the report lists the sample and its fix dates only.

## Track B: every flaw attackers started using this quarter

```mermaid
flowchart TD
  B1["CISA's list of flaws<br/>known to be attacked"] --> B2["Flaws added to the list<br/>for the first time this quarter"]
  B2 --> B3["Dates for each flaw:<br/>made public · fixed · first attacked"]
  B3 --> B4["Report: how soon after<br/>going public are flaws attacked?"]
  B3 --> B5["Report: how old are<br/>the flaws being attacked?"]
  B3 --> B6["Report: the race:<br/>attacked before or after the fix?<br/><i>(days from fix to attack, scored)</i>"]
  classDef out fill:#e3effc,stroke:#2a6bb5,color:#123
  classDef open fill:#f3f3f3,stroke:#888,stroke-dasharray:5 4,color:#444
  class B4,B5,B6 out
```

**What happens.** No sampling here: every flaw added for the first time to CISA's list of
attacked flaws during the quarter is included, typically 75 to 100. For each, three dates
are recorded: when the flaw was made public, when the fix came out, and when the first attack
was recorded (the earlier of CISA's list and VulnCheck's, since VulnCheck's permission of
11 Nov 2026).

**What the report will say.**
- **How soon after going public are flaws attacked?** The typical number of days, and the
  share attacked on or before the day the flaw was made public.
- **How old are the flaws being attacked?** The share of attacks on flaws more than a year old.
- **The race (scored):** how many days the fix was out before the first attack, across every
  newly attacked flaw (adopted 23 Oct 2026 and confirmed at the 22 Dec 2026 session; reported next
  to the registered version for four quarters). Fix dates come from the first release users can
  install, where a code change or advisory came first (22 Dec 2026).
- **Attacked before any fix existed (exploratory):** the zero-day share, reported every
  quarter but not yet scored, because one quarter's figure moves by about 7 points either way.
  It can be promoted at a March review once a year of data shows it is steady. Because CISA
  lists a flaw only once there is guidance for fixing it, it is a minimum: the true share is
  likely higher.

## Track C: was AI involved in finding the flaw?

```mermaid
flowchart TD
  C1["The 'credits' line of each new flaw<br/>(who found it)"] --> C2{"Does it mention an<br/>AI tool or AI lab?"}
  C2 -- "yes" --> C3["Counted automatically<br/>(1 in 10 re-checked by hand)"]
  C2 -- "name collision or<br/>AI is the flawed product" --> C4["Hand check: Yes / No"]
  C2 -- "no" --> C5["Not AI-credited"]
  C3 --> C6["Report: share of new flaws<br/>involving AI: headline and<br/>narrow (AI tool named)"]
  C4 --> C6
  classDef you fill:#fff4d6,stroke:#b8860b,color:#222
  classDef out fill:#e3effc,stroke:#2a6bb5,color:#123
  class C3,C4 you
  class C6 out
```

**What happens.** Most flaw records include a credits line naming who found the flaw. Any
line that mentions an AI tool or a frontier AI lab is counted automatically (people credited
from an AI company are taken to be using AI); one in ten of those is re-checked by hand to
catch name collisions such as a person named Claude. Edge cases, such as an AI product that
is itself the thing with the flaw, are decided by hand.

**What the report will say.** The share of the quarter's new flaws whose credits involve AI,
as two numbers: the headline (any mention of an AI tool or AI lab) and the low end (an AI
tool named in a clear role, as registered). Q3 2026 test data: 0.81% and 0.43%. Adopted (decision
item 14, 15 to 22 Dec 2026): a trend is called only when both move the same way, and the monthly
shares are seasonally adjusted (19 Dec 2026; deviation entries 29 and 45).

## Track D: background trends

```mermaid
flowchart LR
  D1["Count of all new<br/>flaws published"] --> D3["Report: is the number<br/>of flaws found rising?"]
  D2["Ransomware leak-site posts<br/>and company breach filings (SEC)"] --> D4["Report: is visible<br/>harm rising or falling?"]
  classDef out fill:#e3effc,stroke:#2a6bb5,color:#123
  class D3,D4 out
```

**What happens.** Monthly counts, seasonally adjusted and compared with earlier quarters as the
registered plan sets out (settings fixed 19 Dec 2026): the number of new flaws published, and two
signs of real-world harm: posts on ransomware groups' leak sites (counts only, no victim names;
ransomware.live gave permission on 27 Oct 2026) and the cyber-incident filings US public companies
make with the SEC (Items 1.05, 8.01 and 7.01, read from the filing text; Item 1.05 also shown alone,
as registered; adopted 22 Dec 2026).

**What the report will say.** Whether flaw discovery is rising, and whether visible harm is
rising or falling.

## How the rules can change

The study is built so its results can be trusted from one quarter to the next. Its core (the
seven questions, the rules for picking flaws, the list of AI-tool terms and the root-cause
groups) was registered publicly in advance and is locked at the 29 Dec 2026 freeze: an automatic check
already stops any quiet change, and only the core decides whether a trend is called Improving, Worsening, Rising or
Falling. New ideas can still be explored at any time, but they appear in a separate,
clearly labelled "Exploratory" section and never affect those labels. The core changes only
to fix an error or a measure that has stopped working, and then in the open: the old and new
versions are reported side by side for four quarters, the switch happens only at the March
annual review, and every change is logged with its date, recorded on the public registration
(OSF) and marked with a new version tag. All raw data is kept, so a question added later can
usually be answered for earlier quarters too. Full details: `docs/CHANGE_POLICY.md`.

## Calendar for 2027

```mermaid
gantt
  title Snapshot calendar 2027
  dateFormat YYYY-MM-DD
  axisFormat %b
  tickInterval 1month
  section Q4 2026 (pilot)
    Pull, then provisional report approved :milestone, 2027-01-02, 0d
    Hand-check window            :2027-01-04, 2027-01-28
    Final report                :milestone, 2027-02-01, 0d
  section Q1 2027 (first scored)
    Pull, then provisional report approved :milestone, 2027-04-02, 0d
    Hand-check window            :2027-04-04, 2027-04-28
    Final report                :milestone, 2027-05-01, 0d
  section Q2 2027
    Pull, then provisional report approved :milestone, 2027-07-02, 0d
    Hand-check window            :2027-07-04, 2027-07-28
    Final report                :milestone, 2027-08-01, 0d
  section Q3 2027
    Pull, then provisional report approved :milestone, 2027-10-02, 0d
    Hand-check window            :2027-10-04, 2027-10-28
    Final report                :milestone, 2027-11-01, 0d
  section Project milestones
    Evaluate AI-credit rule on pilot data :2027-02-02, 2027-02-12
    Annual review and change window :milestone, 2027-03-15, 0d
    External reviewer confirmed :milestone, 2027-03-01, 0d
    External review of Q1 2027 :2027-04-03, 2027-04-28
    Race measure, old and new side by side :2027-01-01, 2027-12-31
```

| Date | What happens |
|---|---|
| Fri <!-- date:pull-provisional@1 -->1 Jan<!-- /date --> | Q4 2026 (pilot quarter) data pulled automatically; provisional draft reviewed by the author and published within two days, labelled **pilot** |
| 4–28 Jan | Hand-check window for Q4 2026 (about 1½ hours of work, with every flagged race fix date checked (decided 12 Nov 2026), at any time in the window; answers due by the 28th) |
| Mon <!-- date:pull-final@1 -->1 Feb<!-- /date --> | Q4 2026 final report (data pulled again, hand-check results included) |
| 2–12 Feb | Evaluation of the AI-credit rule on the pilot data: headline (any AI tool or lab mentioned) against the narrow count (AI tool named), a sample of lab-affiliated credits, and spot-check results; outcome goes to the 15 March review |
| Mon 1 Mar | External reviewer confirmed |
| Mon 15 Mar | Annual review and change window: the only time the core rules may change; changes logged on OSF |
| Thu 1 Apr | Q1 2027 provisional report: the **first scored quarter**, the first with Improving / Worsening labels |
| 4–28 Apr | Hand-check window for Q1 2027 |
| 3–28 Apr | External review of the Q1 2027 provisional report (the first scored quarter), before the final report |
| Sat 1 May | Q1 2027 final report, with the external review published beside it |
| Thu 1 Jul | Q2 2027 provisional report |
| 4–28 Jul | Hand-check window for Q2 2027 |
| Sun 1 Aug | Q2 2027 final report |
| Fri 1 Oct | Q3 2027 provisional report |
| 4–28 Oct | Hand-check window for Q3 2027 |
| Mon 1 Nov | Q3 2027 final report |
| All year | The new race measure (days from fix to first attack, all newly attacked flaws) is reported side by side with the registered version for four quarters |
| *Next:* Sat 1 Jan 2028 | Q4 2027 provisional report; first annual check against better reference data follows in March 2028 |

Every dated item, with who is responsible, is in `docs/ANNUAL_PLAN.md` (generated from
`docs/schedule/schedule.yaml`); if this table and the plan ever disagree, the plan is right.

Data is pulled at 06:00 UTC (1 or 2 a.m. US Eastern) on the dates shown; reports are
built from that pull. Each report is a draft until the author has reviewed it (within two days for a provisional report). A provisional report uses the automatic figures; the hand-checked
figures (cohort fix dates, unclear AI credits) appear in the final report a month later.

## For the author: decision on the race measure (adopted 23 Oct 2026; confirmed 22 Dec 2026)

```mermaid
flowchart TD
  Q["Decision item 0, decided 23 Oct 2026<br/>How should T1(a), the race, be measured?"]
  Q --> A1{"Do we need a race number<br/>every quarter?"}
  A1 -- "no, report it as mostly 'no estimate'" --> B["(b) Keep as registered<br/>cohort only · 0.3–0.4 exploited picks a quarter"]
  A1 -- yes --> A2{"Is it acceptable to measure only<br/>flaws that were actually attacked?"}
  A2 -- no --> C["(c) Much larger cohort<br/>~2,000 picks · not practical"]
  A2 -- yes --> A["(a) All flaws first exploited in the quarter<br/>75–100 flaws · zero-day share 16–23% (lower bound)<br/>median at least 8–15 days · flagged fix dates hand-checked"]
  A --> A3{"Also follow attacked flaws end to end<br/>with exposure data (T1b)?"}
  A3 -- "no" --> AFIN["<b>Adopted 23 Oct, confirmed 22 Dec:</b> (a) for days from fix<br/>to first attack · zero-day share stays<br/>exploratory (X10), review March 2027<br/>cohort unchanged"]
  A3 -- "yes, worth breaking the<br/>'no EPSS in selection' rule" --> AD["Adopt (a+d)<br/>EPSS-weighted draw in slots a–c<br/>2–3 attacked flaws a quarter as described cases<br/>other cohort figures re-weighted"]
  AD --> W["Only pays off once<br/>Shadowserver data arrives"]
  AFIN --> LOG["Log as deviation · run alongside the<br/>registered version for four quarters"]
  AD --> LOG
  B --> LOG2["No change to the plan"]

  classDef dec fill:#fff4d6,stroke:#b8860b,color:#222
  classDef out fill:#e3effc,stroke:#2a6bb5,color:#123
  classDef weak fill:#f3f3f3,stroke:#888,stroke-dasharray:5 4,color:#444
  class A1,A2,A3 dec
  classDef chosen fill:#e3f5e1,stroke:#2e7d32,stroke-width:2px,color:#123
  class A out
  class AFIN chosen
  class AD weak
  class B,C weak
```

Figures from `proposals/T1_OPTIONS.md` (Q2 and Q3 2026 back-test, corrected 2026-10-23 to
include older flaws).

## Keeping this page current

The diagrams are drawn by hand. `docs/diagrams/sources.json` lists the files each one depends
on; when one of those changes, the Checks workflow shows a yellow "Diagram may be out of date"
warning until the diagram is reviewed and re-stamped with
`python -m snapshot.diagrams stamp <name>`. Edit only the `.mmd` files: the Diagrams workflow
redraws the PNG copies automatically.
