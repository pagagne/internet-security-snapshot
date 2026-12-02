# Refining the core before the lock: evidence and proposals (2 Dec 2026) (updated 1 Dec 2026)

Asked (author, 1 Dec 2026): "refine and look for improvements" in the four core rule sets
before the 21 Dec decision session. Evidence: research task `core_refine` on the 1 Dec dry run's
CVE table, CVEs published 1 Apr to 30 Sep 2026 (Q2-Q3; 57,003 published, 18,010 eligible for the
cohort). Details, including the credit texts, are kept privately
(`runs/research/2026-12-02T0310Z-core_refine` in the private repository). Nothing here is in
force: the locked files change only by the session's decision, a dated deviation and the
29 Dec lock.

## 1. Root-cause map (decision item 1)

| Map | Other/unknown, all CVEs | Other/unknown, eligible CVEs |
|---|---|---|
| v1.0 (locked) | 38.4% | 28.5% |
| v1.1 (proposed 23 Oct) | 19.9% | 13.7% |
| v1.2 (proposed today) | about 16% | about 10% |

v1.2 (`proposals/root_cause_map_v1.2.yaml`) is v1.1 plus the 22 CWEs most often left unmapped,
each placed in an existing class: file inclusion, untrusted inclusion, query injection, unsafe
reflection and dynamic code (injection); unnecessary privileges, wrong permissions, mass
assignment, weak authentication algorithm, session fixation and trusted client data (access
control); untrusted or unquoted search paths (path and file); hard-coded keys and insecure
default permissions (credentials and defaults); incomplete deny lists, case handling and
unusual conditions (input validation); decompression bombs (resource exhaustion); integrity
checks (cryptography); confused deputy (request forgery). Three vague CWEs stay unmapped on
purpose (693 protection mechanism failure, 506 embedded malicious code, 436 interpretation
conflict). The v1.2 figures are estimates from each CVE's first CWE; the exact figure comes from
the 15 Dec full dry run.

**Recommendation:** adopt v1.2 (or at least v1.1). With v1.0, more than a quarter of the
cohort's flaws have no root cause, too many to say whether AI changes which kinds of bugs are
found or exploited.

## 2. AI-credit term list and the watchlist (decision item 9)

In Q2-Q3 2026 the term list matched 370 CVEs. The watchlist scan found 248 more CVEs with an
AI-looking credit that matched no term:

- **129 CVEs** credit tools that have been on the watchlist since 20-22 Oct (among them Fluid
  Attacks' AI SAST Scanner, ZAST.AI, aisafe-bot, CodeAnt AI, WatchGuard AI Security Research,
  bugbunny.ai, MopMonk AI, Kolega, Pwn.ai, neo-ai-engineer, Microsoft's Autonomous Code Security).
- **25 CVEs** credit AI tools or agents not yet watched: Hacktron AI, Tencent Xuanwu's Atuin
  automated discovery engine, GitHub Security Lab's Taskflow Agent, Cantina's Apex AppSec agent,
  Orbis Security AI, striga.ai. Added to the watchlist today.
- **21 CVEs** name AI-named companies or job titles that may be people working without AI
  (Horizon3.ai and others). Watched, not proposed for promotion.
- **73 CVEs** were noise: names with numbers ("Ikram-4") and "Ai" as a first name. The scan was
  refined today (`snapshot.classify`) so these no longer count.

So the locked list misses about a third of the disclosed AI credits it could see. Because
every match is hand-checked and T7 is reported under both the registered list and the current
one, promoting the watched tools does not rewrite history.

**Recommendation:** promote the watchlist tools that name a tool or an automated engine
(tool names and qualified phrases, following the ordinary-word rule), as term list v1.3; keep the
"human team?" entries on the watchlist. Expected effect: roughly 35-40% more candidates for the
hand check each quarter, nearly all genuine.

## 3. Credits matched only on an AI lab's name (decision items 12 and 13)

120 of the 370 candidates matched only because a lab name appears (OpenAI 79, Anthropic 37,
Z.ai 3), in 39 distinct credit sets. Most are people credited with the lab ("X of OpenAI",
"Y (Anthropic)", "Trail of Bits in collaboration with OpenAI"); a few name a programme
("Anthropic OSS program"). These labs run AI vulnerability-finding programmes, so many are
probably AI-assisted, but the credit rarely says so.

**Recommendation:** keep counting them, but as their own band: the T7 floor counts only credits
that name a tool or say AI was used; lab-name-only credits sit between the floor and the
ceiling, and the report shows how many there are. This fits the floor-and-ceiling rule of item
14 and avoids both overcounting people and missing programmes. The conflict of interest
(Anthropic) is stated wherever the band is reported.

## 4. Monthly sample rules

No change proposed. Pools in the dry run were healthy (54-83 edge flaws, 73-88 web and
collaboration flaws and 62-112 AI-credit candidates a month). Promoting the watchlist (section 2)
would also widen slot (d)'s pool.
