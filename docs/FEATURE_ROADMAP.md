# QuizVerse Feature Roadmap

What to build next, with an estimate, dependencies, risks and the evidence for each feature. First written 22 Nov 2026 from research into Indian exam-prep platforms, aspirant reviews, exam candidate numbers and learning science (sources at the end). **Updated 6 Dec 2026:** status of every item checked against the code, and new items N28-N44 added for platform health, content depth, new exams and AI integration.

**Status (6 Dec 2026).** The first roadmap (phases 0-6) is complete and archived in [`docs/archive/ROADMAP-2026-10-phases-0-6.md`](archive/ROADMAP-2026-10-phases-0-6.md). From this roadmap, **N1, N3, N4 and N7 are built**, and **N24 and N41 (MCP) are partly built**. Content has also grown well beyond the plan:

- **10 exams:** IBPS Clerk, SBI Clerk, IBPS RRB Clerk, **IBPS RRB PO** (added 22 Nov 2026), IBPS PO, SBI PO, RBI Assistant, **RBI Grade A** (Paper I only, added 6 Dec 2026; 30 quizzes and 30 mocks per level, with about 1,100 new Draft GA questions), **APPSC Group 1 Prelims** (two papers, 1/3 negative marking) and the **SSB OIR test** (added 6 Dec 2026: verbal and non-verbal booklets, no negative marking, 10 quizzes and 10 mocks per level; the first exam with figure questions, drawn by `figures.js` from computed banks).
- **No "coming soon" bank-exam sections left:** Computer Knowledge and General/Financial/Banking Awareness have full quizzes and are in the mocks. APPSC Current Events stays "coming soon" on purpose: it goes out of date (see N16).
- **Deeper banks:** second and third generated Quant/Reasoning banks give the clerk exams 10 quizzes per level (IBPS RRB Clerk Prelims 35), every exam has 10 English quizzes, and APPSC Group 1 has 5 per level in every section.
- **Tech Interview Prep has 15 subjects**, 180 questions each.
- **About 46,400 unique questions in 424 practice topics.** All 6,565 hand-written GA, Computer and APPSC questions are still marked **Draft** until a person checks them.
- **Security:** a CodeQL alert (client-side XSS through restored quiz progress) was fixed in December 2026, along with quote-safe escaping on every page; see [`SECURITY.md`](../SECURITY.md).
- **AI assistants:** an MCP server at `/mcp` lets assistants such as Claude browse exams, run practice, read progress (with a personal token) and help admins review drafts ([`MCP_INTEGRATION.md`](MCP_INTEGRATION.md), N41).

## How to read the estimates

- **Unit:** developer-days for one developer who knows this codebase, including tests and a browser check. Add about 25% for review, fixes and deployment.
- **Size:** S = 3 days or less, M = 1-2 weeks, L = more.
- **[C]** needs ongoing content work (writing or checking questions). **[$]** costs money to run.
- Content estimates count drafting with AI help **plus** a person's review; the review is the slow part.
- **Status:** ✅ done · 🟡 partly done · ⬜ not started · ⏸ deferred.

## What the current code means for these features

| Fact | Why it matters |
|---|---|
| Every answer is stored in `attempt_answer` (question, topic, chosen option, correct, seconds). The review schedule (`ReviewSchedule`), strategy report (`strategy.js`) and percentile standing (`/api/leaderboards/standing`) are built on it. | Adaptive practice (N5) and study plans (N6) need no new data collection. |
| Timed exam quizzes and mocks are scored on the server from `answer-keys.json`; verified results carry a receipt; extra time is signed into the start token and never ranked. | A weekly all-India mock (N8) reuses `QuizCatalog`, `QuizTimer` and the contest code. Any AI or MCP access (N41) must keep keys on the server. |
| Exams are declared in `scripts/build_exams.py` (`EXAMS`). Banks grow in separate blocks (`extraPool`, `generatedBlocks`, `leftoverBlocks`), so published quizzes never change. | A new exam (N9-N13, N38, N39) is mostly configuration plus the content its syllabus adds. Generated Quant is close to its limit, so new exams need new Quant templates (geometry, mensuration, algebra, trigonometry). |
| Grouped sets are thin. There are 15 DI tables and 15 puzzles per level (plus a second bank used only by RBI Grade A) and only a handful of reading passages per level. | In most exams, quizzes after the 5th (English) or 15th (Quant and Reasoning) have no DI, puzzle or passage (N36). |
| Hand-written banks live in `scripts/ga_bank/<subject>/`; `needsReview` drives the Draft badge; the admin editor stores edits by question id. **All 6,565 hand-written questions are Draft.** | The review workflow (N22) is now the biggest credibility gap, and every new exam adds to it. |
| Static data is about 63 MB plus a 15 MB `answer-keys.json`, rebuilt and committed on every content change. | Jar size, memory at start-up, repo growth and first-load time all grow with content (N35). |
| The app runs **Spring Boot 3.2.3**, whose open-source support has ended. GitHub code scanning (CodeQL) runs on pull requests (it caught a client-side XSS, fixed in Dec 2026), but Dependabot and secret scanning aren't confirmed, there are no explicit security headers such as a Content Security Policy, and sign-in has no rate limit. | Security patches stop arriving, and passwords could be guessed repeatedly. The Spring AI MCP starters also need a newer Boot (N29, N30, N31). |
| The Railway deploy step in `maven.yml` is commented out, and [`ZERO-BUDGET.md`](ZERO-BUDGET.md) calls the move off Railway urgent. | There are no automatic deploys until hosting is settled (N28). |
| Sessions and the rate limiter are in server memory, and scheduled jobs (email) assume one instance. Production uses Aiven's free PostgreSQL (1 GB, 20 connections). Backups are manual `pg_dump`, and there is no monitoring. | Stay on one instance (N43 when that changes). Automate backups and alerts before growth (N32, N33). |
| There are 66 Java tests but **no frontend tests**. Pages have no meta descriptions or sitemap, and only 4 pages use `aria-` attributes. | UI regressions go unnoticed (N34). SEO (N23) and accessibility (N24) are real gaps. |
| No analytics are installed. | Nobody can tell which features or exams are used; add privacy-friendly analytics (N25) early. |

---

## Summary table

| # | Feature | Area | Value | Size (days) | Depends on | Risk | Status |
|---|---|---|---|---|---|---|---|
| N1 | Spaced-repetition review queue | Learning | ★★★ | M (5-7) | none | Low | ✅ |
| N2 | Interleaved "mixed" practice mode | Learning | ★★ | S (1-2) | none | Low | ⬜ |
| N3 | Attempt-strategy report after mocks | Analytics | ★★★ | S (2-3) | none | Low | ✅ |
| N4 | Re-attempt wrong answers before the key | Learning | ★★ | S (1-2) | none | Low | ✅ |
| N5 | Adaptive topic mastery (difficulty rating) | Learning | ★★ | M (6-9) | N1 | Medium | ⬜ |
| N6 | Study plan to an exam date | Learning | ★★ | M (5-8) | N1, N17 | Medium | ⬜ |
| N7 | Percentile and rank on every verified mock | Benchmarking | ★★★ | S (2-3) | none | Low | ✅ |
| N8 | Weekly free all-India mock | Benchmarking | ★★ | S (2-3) | N7, N28 | Medium (DB load) | ⬜ |
| N9 | SSC CGL Tier 1 | New exam | ★★★ | M (8-12) [C] | Quant templates | Medium | ⬜ |
| N10 | SSC CHSL | New exam | ★★ | S (2-3) [C] | N9 | Low | ⬜ |
| N11 | RRB NTPC CBT 1 | New exam | ★★★ | M (6-10) [C] | N9 templates | Medium | ⬜ |
| N12 | LIC AAO, IBPS SO, NABARD Grade A | New exam | ★★ | M (4-6 each) [C] | none | Medium | ⬜ |
| N13 | TGPSC Group 2 and APPSC Group 2 | New exam | ★★ | M (8-12) [C] | Telangana reviewer | High (accuracy) | ⏸ |
| N14 | UPSC CSE Prelims | New exam | ★★ | L (25+) [C] | N16, N22 | High | ⏸ |
| N15 | Official previous-year papers as mocks | Content | ★★★ | M (2-3 per paper) [C] | none | Medium (copyright, transcription) | ⬜ |
| N16 | Weekly current-affairs quiz | Content | ★★ | M (4-5) + weekly [C] | N22 | High (needs an owner) | ⏸ |
| N17 | Exam calendar and alerts | Engagement | ★★ | S-M (3-5) [C] | none | Low | ⬜ |
| N18 | Placement-aptitude track (TCS NQT, Infosys) | Tech | ★★ | S (2-3) | none | Low | ⬜ |
| N19 | Curated tech study paths | Tech | ★ | S (1-2) | none | Low | ⬜ |
| N20 | Code-reading / output-prediction MCQs | Tech | ★ | S (2-3) [C] | none | Low | ⬜ |
| N21 | Hindi review and expansion; Telugu for AP/TS | Language | ★★ | L (20-30) [C][$] | N22 | High (reviewers) | ⏸ |
| N22 | Content review workflow | Quality | ★★★ | M (5-7) | none | Low | ⬜ |
| N23 | SEO: indexable topic pages, meta, sitemap | Growth | ★★★ | M (5-8) | none | Medium | ⬜ |
| N24 | Accessibility (WCAG 2.2) incl. extra-time option | Quality | ★★★ | S-M (3-6), about 2-3 left | none | Low | 🟡 |
| N25 | Privacy-friendly analytics (Umami) | Growth | ★★ | S (1) | N28 | Low | ⬜ |
| N26 | DPDP Act compliance | Legal | ★★★ | S-M (3-5) | none | Medium (**deadline 13 May 2027**) | ⬜ |
| N27 | Keep-it-free pledge, donations, optional AI explainer | Sustainability | ★ | S (1-2), AI M [$] | N25 | Medium | ⬜ |
| **N28** | **Finish the hosting move and restore automatic deploys** | Platform | ★★★ | S (1-2) | none | Medium (downtime) | ⬜ |
| **N29** | **Upgrade Spring Boot to a supported line** | Platform | ★★★ | M (4-7) | N34 helps | Medium | ⬜ |
| **N30** | **Dependency, secret and code scanning** | Security | ★★★ | S (1), under 1 left | none | Low | 🟡 |
| **N31** | **Security headers and sign-in rate limiting** | Security | ★★★ | S (2-3) | none | Low | ⬜ |
| **N32** | **Automated nightly backups and a restore drill** | Operations | ★★★ | S (1-2) | N28 | Low | ⬜ |
| **N33** | **Monitoring, uptime checks and error alerts** | Operations | ★★ | S (1-2) | N28 | Low | ⬜ |
| **N34** | **Frontend test suite and browser smoke tests in CI** | Quality | ★★★ | M (3-5) | none | Low | ⬜ |
| **N35** | **Static data and repository size** | Performance | ★★ | M (3-5) | none | Medium | ⬜ |
| **N36** | **More reading passages, DI tables and puzzles** | Content | ★★★ | M (5-8) [C] | none | Low | ⬜ |
| **N37** | **SSB OIR depth and SSB Stage II self-practice** | Content | ★★ | M (5-8) | none | Low | ⬜ |
| **N38** | **Defence written exams: NDA, CDS, AFCAT** | New exam | ★★★ | M (8-12) [C] | Quant templates | Medium | ⬜ |
| **N39** | **RBI Grade B (Phase I and II) and SEBI Grade A** | New exam | ★★ | M (8-12) [C] | N22 | Medium | ⬜ |
| **N40** | **Descriptive writing practice (essay, précis, letter)** | Content | ★★ | S-M (3-5) [C] | none | Low | ⬜ |
| **N41** | **MCP server for AI assistants** | AI integration | ★★ | M (11-16), OAuth 5-7 left | N29 optional, N22 for phase 3 | Medium | 🟡 |
| **N42** | **In-app question authoring and import** | Quality | ★★ | M (5-8) | N22 | Low | ⬜ |
| **N43** | **Scale-out readiness (shared sessions, pooling)** | Platform | ★ | M (3-5) | growth | Low | ⏸ |
| **N44** | **Web push notifications** | Engagement | ★★ | S-M (3-4) | N17 | Low | ⬜ |

**Value key:** ★★★ = clearly helps users pass, brings them back, or keeps the app safe and online; ★★ = useful; ★ = nice to have.

---

## Detailed analysis

### A. Learning engine (uses data already stored, no new content)

#### N1. Spaced-repetition review queue ✅ (built Nov 2026)
Wrong, skipped and bookmarked questions get a next-review date from the answer history (`service/ReviewSchedule`), served by `/api/me/review` and a "Due for review" practice set.
- **Next:** swap the simple schedule for FSRS once enough review history exists; show "N due today" on the home page if it isn't prominent enough (check with N25 data).

#### N2. Interleaved "mixed" practice mode (1-2 days) ⬜
An option in the custom quiz builder that mixes similar topics (simple interest, compound interest, profit and loss) question by question instead of in blocks.
- **Evidence:** Brunmair & Richter (2019) meta-analysis: g = 0.42 overall, 0.34 for maths, strongest when categories look alike; no benefit for word lists, so keep vocabulary blocked.
- **Build:** a shuffle mode in the builder; group "similar" topics with a small mapping.

#### N3. Attempt-strategy report after mocks ✅ (built Nov 2026)
The result screen sorts questions into quick, slow, wrong and skipped, shows time sunk into wrong answers, and gives tips (`strategy.js`).
- **Next:** "questions you skipped that most others got right" needs a cached per-question aggregate; add it with N5's statistics.

#### N4. Re-attempt wrong answers before the key ✅ (built Nov 2026)
"Retry wrong answers" with answers hidden until the retry is submitted.

#### N5. Adaptive topic mastery (6-9 days) ⬜
Give each question an Elo-style difficulty from everyone's answers and each user a per-topic rating; "Practise this topic" serves questions near the user's level and shows a mastery bar.
- **Evidence:** Embibe's adaptive practice is its headline feature.
- **Risk:** medium: ratings are noisy until each question has enough answers; fall back to the authored level.

#### N6. Study plan to an exam date (5-8 days) ⬜
Pick an exam and its date (from N17); get a daily plan: topics to cover, the day's due reviews (N1) and a mock every few days, adjusting to weak topics.
- **Evidence:** LeetCode study plans; IBPS publishes an annual exam calendar that fixes the dates.

### B. Benchmarking

#### N7. Percentile and rank on every verified mock ✅ (built Nov 2026)
`/api/leaderboards/standing` gives rank and percentile on verified quizzes and mocks.
- **Next:** topper and average comparisons per section; keep saying "among N attempts" while numbers are small.

#### N8. Weekly free all-India mock (2-3 days) ⬜
A recurring Sunday contest on a rotating exam's full mock, created automatically, with results the same evening.
- **Evidence:** Testbook runs daily live tests with rank; it's the strongest habit-forming feature competitors have.
- **Risk:** medium: a single start time is a load spike on a 20-connection free database; measure with N33 first and add pooling (N43) if needed.

### C. New exams (ranked by candidates)

All reuse the existing mock engine. "Coverage" is how much of the paper existing banks can fill.

#### N9. SSC CGL Tier 1 (8-12 days) [C] ⬜
About 28 lakh applicants. Four sections of 25 questions (Reasoning, GA, Quant, English), 0.5 negative marking, and 15-minute section timers from 2026, which the engine already supports.
- **Coverage:** about 70% (reasoning, arithmetic, English, static GK). **Missing:** geometry, trigonometry, algebra and mensuration templates in `gen_banks.py`, and SSC-style English (cloze, spotting).
- **Non-verbal reasoning is now possible:** SSB OIR's figure generator (`gen_oir.py`, `figures.js`) already makes series, analogies, mirror and water images and odd-figure questions. Reuse it for CGL's non-verbal share.

#### N10. SSC CHSL (2-3 days once N9 exists) [C] ⬜
Same sections as CGL at an easier level.

#### N11. RRB NTPC CBT 1 (6-10 days) [C] ⬜
1.21 crore applied in 2025. 100 questions: 40 GA, 30 Maths, 30 Reasoning, no English.
- **Coverage:** about 65%. Maths and Reasoning reuse the generators (with N9's new templates); GA can draw on the GA mix built for RBI Grade A (`GK_MIX`). Needs Class 10 science and railways-style GK.

#### N12. LIC AAO, IBPS SO, NABARD Grade A (4-6 days each) [C] ⬜
Bank-PO-like sections, about 80% reuse. Add insurance awareness (LIC), professional-knowledge sections (SO, start with IT Officer) and agriculture/rural development (NABARD). The RBI Grade A GA blocks (`rbi-extra`, `rbi-extra-2`) cover much of the financial awareness.

#### N13. TGPSC Group 2 and APPSC Group 2 (8-12 days) [C] ⏸
About 5.5 lakh TGPSC applicants. About 60% reuse of the APPSC Group 1 banks; Telangana history, movement and economy are new. **Needs a Telangana reviewer** before release.

#### N14. UPSC CSE Prelims (25+ days) [C] ⏸
9.4 lakh applicants. Existing GS banks cover perhaps 40%; the quality bar is very high and current affairs is a large share. Only after N16 and N22 exist.

#### N38. Defence written exams: NDA, CDS, AFCAT (8-12 days for the first; less for the others) [C] ⬜
SSB OIR serves candidates *after* they clear these written exams, so the defence audience currently has a gap before SSB.
- **NDA:** Mathematics plus a General Ability Test (English and GK). **CDS:** English, GK and Elementary Mathematics. **AFCAT:** GA, verbal ability, numerical ability, and reasoning and military aptitude. Check each current notification for counts, marks and negative marking before building.
- **Coverage:** English, GK and arithmetic reuse existing banks; reasoning and spatial questions reuse `gen_oir.py`. **Missing:** NDA-level maths (algebra, trigonometry, calculus, matrices, statistics), which needs new generator templates (shared with N9), and defence-specific GK.
- **Link to N37:** one "Defence" track from written exam to SSB.

#### N39. RBI Grade B (Phase I and II) and SEBI Grade A (8-12 days) [C] ⬜
RBI Grade B Phase I matches Grade A's objective paper (already built). Phase II adds Economic and Social Issues and Finance and Management, both objective and descriptive. SEBI Grade A overlaps heavily.
- **Coverage:** Phase I about 90% (reuse RBI Grade A); Phase II needs new hand-written banks with a subject-expert reviewer (N22).

### D. Authentic papers, current affairs and content depth

#### N15. Official previous-year papers as mocks (2-3 days per paper) [C] ⬜
UPSC, APPSC and SSC publish papers **and official answer keys**, so answers are verified, not AI-written. Load them as timed mocks labelled with the year.
- **Start with APPSC Group 1** (2026 notification is out) and SSC CGL.
- IBPS and SBI papers are only memory-based: leave them out or label them clearly.
- **Risk:** check reuse terms per commission; transcription needs a careful second read.

#### N16. Weekly current-affairs quiz (4-5 days of code, then about 2 hours a week) [C] ⏸
About 25 questions a week from PIB and RBI releases, plus a monthly revision test. It fills APPSC's "coming soon" Current Events section, NTPC/CGL GA and the current-affairs share of RBI Grade A GA.
- **Evidence:** CA is 5-7 questions in CGL GA and 9-11 in NTPC; Testbook, Adda247, PracticeMock and ixamBee all give it away free.
- **Risk:** high unless someone owns the weekly writing and review. Questions must carry their date and expire from mocks after about 12 months.

#### N17. Exam calendar and alerts (3-5 days) [C] ⬜
A calendar page of upcoming notifications, admit cards and exam dates; users follow exams and get an email (existing `Mailer`) or web-push (N44) alert.
- **Example timing:** IBPS RRB Clerk Prelims 6-13 Dec 2026; IBPS Clerk Mains 27 Dec 2026; RBI Grade A online exam 18 Jan 2027.
- Small curation each month; only list dates from official notices.

#### N36. More reading passages, DI tables and puzzles (5-8 days) [C] ⬜
Most exams' later quizzes have no grouped set, unlike the real papers:
- English quizzes after the 5th have no reading passage. Passages are hand-written in `english_bank/rc_*.json`.
- Medium and hard Quant and Reasoning quizzes after the 15th have no DI table or puzzle. RBI Grade A is the exception, through a second set bank, `groups_<level>_2.json`.
- **Build:** extend the second set bank to every exam's later blocks, as RBI Grade A does (generated, so free), and add new DI kinds (bar and pie data as tables, caselets). Write about 60 more reading passages, Draft until reviewed.
- **Rule:** new sets only feed new blocks, so published quizzes don't change.

#### N37. SSB OIR depth and SSB Stage II self-practice (5-8 days) ⬜
- **OIR:** add figure types that need richer drawing than the grid: embedded figures, counting figures and figure matrices. Add verbal types it lacks: blood relations and sentence completion.
- **Stage II self-practice:**
  - Timed PPDT and TAT picture practice: show a picture for 30 seconds, then a writing timer.
  - WAT word flashes and SRT situations on timers.
  - These can't be scored automatically, so they're self-assessment with guidance notes, never ranked.
- **Risk:** low. Pictures must be original or openly licensed.

#### N40. Descriptive writing practice (3-5 days) [C] ⬜
PO Mains (letter and essay) and RBI Grade A Paper II (essays and précis) are left out of the mocks because a quiz can't mark them. Add timed writing prompts with a word counter, model answers and a self-check rubric. AI marking would cost money per use, so leave it out unless funded (see N27).

### E. Tech track

#### N18. Placement-aptitude track (2-3 days) ⬜
TCS NQT, Infosys, Wipro-style aptitude sets built from the existing Quant, Reasoning and English banks, as a section of Tech Interview Prep.
- **Evidence:** the r/developersIndia wiki and placement guides point freshers to IndiaBix and PrepInsta for aptitude alongside DSA.

#### N19. Curated tech study paths (1-2 days) ⬜
"Backend in 4 weeks", "Frontend essentials", "Top 100 DSA" ordered sets across the 15 subjects, like LeetCode's study plans.

#### N20. Code-reading and output-prediction MCQs (2-3 days) [C] ⬜
"What does this print?" questions verified by actually running the code at build time. A full coding judge is **not** recommended: it needs a sandbox (cost, security) and LeetCode/GfG already own that space.

### F. Language

#### N21. Hindi review and expansion; Telugu for AP/TS exams (20-30 days) [C][$] ⏸
Get the existing Hindi drafts reviewed, extend Hindi to Reasoning and GA, and add Telugu for APPSC/TGPSC. UI strings would need an i18n layer first.
- **Evidence:** Adda247 markets itself as India's largest vernacular platform (12+ languages).
- **Risk:** high: needs paid or volunteer fluent reviewers; don't ship unreviewed translations.

### G. Content quality and growth

#### N22. Content review workflow (5-7 days) ⬜
- **Reviewer role and queue:** a reviewer role, with a queue of Draft questions sorted by report count and usage.
- **Marking reviewed:** "mark reviewed" records who and when, and removes the Draft badge at the next build.
- **Automated checks:** duplicate answers, option-length giveaways, and dated wording such as "is being built" or "current Governor".
- **Why now:** all 6,565 hand-written questions are Draft, including about 1,100 added for RBI Grade A in December, and every new exam adds more. Credibility is what a free app competes on; ixamBee advertises its review of reported questions.
- **Suggested target:** review the questions that appear in published mocks first. Those are the ones people are actually scored on.

#### N42. In-app question authoring and import (5-8 days) ⬜
Today, adding or fixing questions means editing JSON files in `scripts/ga_bank/` or using the per-question editor. Give reviewers a form to draft new questions, with the same validation as `load_ga_bank`, and a CSV import, saved as edits that go into a new bank folder on the next build (never into an existing folder, which would reshuffle published quizzes).

#### N23. SEO: indexable topic and question pages (5-8 days) ⬜
Server-rendered topic pages with a few sample questions and full explanations, meta descriptions, canonical URLs and a sitemap. Google retired Practice Problem rich results in January 2026, so plain crawlable explanations are what ranks; don't rely on structured data.
- **Risk:** medium: keep exam-quiz answers private; only practice-pool questions get public pages.

#### N24. Accessibility, WCAG 2.2 🟡 (about 2-3 days left)
- **Done (Nov 2026):**
  - Extra time on timed quizzes, signed into the start token and never ranked.
  - Time warnings announced once per section.
  - Pressed state on options, and reduced motion for the timer.
- **Left:**
  - A keyboard and screen-reader audit of the question palette, mock section switching and the result screen.
  - Contrast fixes in both themes.
  - `aria-` labelling on the remaining pages: only 4 of about 20 have any.
  - A large or high-contrast view for SSB figure questions, which already have text descriptions.

#### N25. Privacy-friendly analytics (1 day) ⬜
Umami (MIT, runs on PostgreSQL, free self-hosted or a free cloud tier) or GoatCounter. Track sign-ups, quizzes finished, 7-day return rate and which exams are used. No cookies banner needed for these tools.

#### N26. DPDP Act compliance (3-5 days) ⬜, deadline 13 May 2027
Privacy notice, recorded consent at sign-up, a parental-consent path for under-18 users, data export and deletion (deletion exists), and a breach-response note. Full obligations apply from **13 May 2027**, so this moves up the order (phase B below).

#### N27. Keep-it-free pledge, donations, optional AI explainer (1-2 days; AI explainer M [$]) ⬜
A public promise of no sales calls, no auto-pay and no ads; an optional donation/sponsor page. An "explain this differently" AI button would cost money per use, so only add it rate-limited and funded. N41 (MCP) is the free alternative: users bring their own assistant.
- **Evidence:** the top complaints about Testbook and Adda247 are UPI auto-pay debits, repeated sales calls and ads to paying users; Khan Academy runs mostly on donations.

### H. Platform health, security and operations

#### N28. Finish the hosting move and restore automatic deploys (1-2 days) ⬜
The Railway deploy step in `.github/workflows/maven.yml` is commented out, and [`ZERO-BUDGET.md`](ZERO-BUDGET.md) recommends moving to Render plus Neon now, with the free VM as the step after.
- **Build:** finish the move, put the deploy step back for the new host (deploy only after the build and data check pass), and update `ZERO-BUDGET.md`, the README's deployment section and the generated pipeline diagram.
- **Risk:** medium: plan the database copy (`pg_dump` and restore) so no accounts or history are lost.

#### N29. Upgrade Spring Boot to a supported line (4-7 days) ⬜
The app runs Spring Boot 3.2.3. Open-source support for 3.2 ended in 2024, so security fixes no longer arrive. Check the current support table at spring.io before choosing the target.
- **Build:** move to the newest supported line, in steps if going to 4.x (Spring Security 7 and Jakarta changes). Then fix deprecations, rerun the Java tests (66 today) and N34's browser tests, and check Flyway on H2 and PostgreSQL.
- **Also unlocks:** the simpler Spring AI route for the MCP server (N41, option B).

#### N30. Dependency, secret and code scanning 🟡 (under 1 day left)
- **Done:** GitHub code scanning (CodeQL default setup) runs on pull requests. In December 2026 it flagged a client-side XSS: quiz progress restored from `localStorage` reached the result page unchecked. It's fixed (restored state is validated, and every page escapes quotes for attributes), and the same review fixed quote-unsafe escaping in the admin question editor.
- **Left:**
  - Confirm CodeQL covers JavaScript as well as Java. The alert noted a missing `java-kotlin` configuration on `main`.
  - Turn on Dependabot (Maven and GitHub Actions) and GitHub secret scanning.
- **Stays as is:** the pre-commit leak guard (which now also catches `qvm_` MCP tokens) and the `.gitignore` rules.

#### N31. Security headers and sign-in rate limiting (2-3 days) ⬜
- **Sign-in rate limiting:** `POST /api/auth/login` has no rate limit or lockout, unlike password reset, quiz submission and MCP. Add per-IP and per-account limits with the existing `RateLimiter`, a short delay after repeated failures, and a test. Apply the same to registration.
- **Security headers:** `SecurityConfig` sets no explicit headers beyond Spring's defaults.
- **Add:**
  - A Content Security Policy: self plus the CDNs actually used, with Google sign-in allowed.
  - HSTS, `Referrer-Policy` and `Permissions-Policy`.
  - `frame-ancestors 'none'`.
- **Before enforcing:** check every page in report-only mode first, because inline scripts or styles may need moving into files.

#### N32. Automated nightly backups and a restore drill (1-2 days) ⬜
Backups are a manual `pg_dump` (see the README). Schedule a nightly dump to free off-site storage (a private bucket or repo with encryption), keep about 30 days, and restore into a scratch database once a month to prove it works.

#### N33. Monitoring, uptime checks and error alerts (1-2 days) ⬜
`/api/status` exists, but nothing watches it.
- **Add:**
  - A free uptime monitor on `/api/status`.
  - Spring Boot Actuator health (not exposed publicly).
  - Structured logs.
  - An email alert on repeated 5xx errors or failed scheduled jobs (email digests).
- **Note:** the free host sleeps, so the uptime check should allow for cold starts.

#### N34. Frontend test suite and browser smoke tests in CI (3-5 days) ⬜
There are 66 Java tests and no frontend tests.
- **Add:**
  - Unit tests for pure modules, such as `figures.js` (grammar, escaping) and `strategy.js`.
  - A headless-browser smoke test in CI: open an exam page, start a quiz and a mock, answer, submit, and check the score and review render with no console errors.
- **Prior art:** a manual version of this smoke test was run with headless Chrome on 6 Dec 2026, for the SSB OIR figures.

#### N35. Static data and repository size (3-5 days) ⬜
Static data is about 63 MB plus a 15 MB answer-key file, rebuilt and committed on every content change.
- **Build:**
  - Make sure JSON is served compressed (gzip or Brotli).
  - Load `answer-keys.json` per exam on demand, or index it, rather than whole at start-up.
  - Stop committing generated output whose inputs are committed and which CI already rebuilds (keep the `git diff` check), or move it to release artifacts.
  - Cap what the service worker precaches.
- **Risk:** medium: the CI data check and the deploy have to keep working.

#### N43. Scale-out readiness (3-5 days, when needed) ⏸
Sessions, the rate limiter and scheduled jobs assume one instance. When traffic needs a second instance: Spring Session JDBC, a shared rate limiter, a scheduler lock, connection pooling and a paid database tier. Deferred until N25 and N33 show the need.

#### N44. Web push notifications (3-4 days) ⬜
Opt-in browser push for exam alerts (N17), "questions due for review" (N1) and contest reminders, using the existing service worker. It's free (VAPID keys) and works without an app store.

### I. AI integration

#### N41. MCP server for AI assistants 🟡 (built Dec 2026; OAuth left, 5-7 days)
`/mcp` is live in the app ([`MCP_INTEGRATION.md`](MCP_INTEGRATION.md)):
- **Public tools:** 11 tools (exams, practice questions and answer checks, search, leaderboards, contests, challenges), plus resources and prompts.
- **Personal tools:** 13 tools by personal access token from the profile page (`read`/`write`). They cover history, due reviews, mistakes, topic strengths, bookmarks, unranked practice saving and reports.
- **Admin tools:** 7 tools for reports, Draft review and question edits. Admin rights are re-checked on every call, so this pairs with N22.
- **Rules kept:** answer keys never go through MCP; nothing saved through MCP is ranked; answers to questions in a live contest are withheld.
- **How it's built:** the protocol is implemented in a Spring controller rather than the MCP Java SDK, whose 2.x line conflicts with Spring Boot 3.2's dependencies.
- **Left:** OAuth 2.1 sign-in (protected-resource metadata plus an authorization server reusing the existing login) so hosted assistants can connect without a pasted token. After N29, consider switching to the official SDK.

---

## Suggested order

| Phase | Features | Days (low-high) | Outcome |
|---|---|---|---|
| ✅ 7. Learn smarter | N1, N3, N4 (done); N2 still open | done; N2 1-2 | Daily review queue, retry flow, strategy report |
| **A. Keep it online and safe** (now) | N28, N30, N31, N32, N33 | 5-10 | Automatic deploys again, vulnerability alerts, safe headers, throttled sign-in, tested backups, alerts when it breaks |
| **B. Trust and legal** | N22, N26, rest of N24, N34 | 13-20 | Draft badges start coming off; DPDP-ready well before 13 May 2027; accessible; UI regressions caught |
| **C. Modernise and measure** | N29, N25, N35, N2 | 9-15 | Supported framework, real usage data, smaller and faster data, mixed practice |
| **D. Biggest new audiences** | Quant templates (inside N9), N9, N10, N11, N38 | 24-37 | SSC CGL and CHSL, RRB NTPC, NDA/CDS/AFCAT, reusing the figure generator for non-verbal reasoning |
| **E. Depth and habit** | N36, N15, N8, N17, N44, N37, N40 | 25-39 | Real-paper grouped sets, official past papers, weekly mock, calendar and push alerts, SSB Stage II practice, writing practice |
| **F. Reach and breadth** | N23, N41 OAuth, N12, N18, N19, N20, N5, N6, N42 | 40-62 | Search traffic, AI-assistant access, more exams, placement prep, adaptive practice, easier authoring |
| **G. Needs an owner or funding** | N16, N21, N13, N14, N39, N27, N43 | 80+ | Current affairs, Hindi/Telugu, state Group 2, UPSC, RBI Grade B, scale-out |

**Why this order:**
- **Phase A first:** automatic deploys are off and the framework gets no security fixes. Each item is small, and together they protect user accounts and data.
- **Phase B next:** every exam added so far is Draft content, and DPDP has a fixed date.
- **Phases C-D:** C gives the data to choose between new exams, and D is the biggest growth step. D adds a lot of new Draft content, so keep N22 running alongside it.
- **Phase E and later:** these make existing exams feel like the real papers, then widen the reach.

### Deferred, and why

- **Weekly current affairs (N16):** a permanent weekly commitment; only start when someone owns it.
- **Hindi/Telugu (N21):** blocked on fluent reviewers (and an i18n layer for the UI).
- **State Group 2 (N13) and UPSC (N14):** need specialist reviewers and a high quality bar.
- **RBI Grade B Phase II (N39):** new subject banks need a subject-expert reviewer.
- **Scale-out (N43):** not needed on one instance; revisit when analytics and monitoring show it.
- **Coding judge:** expensive to run safely, and the space is crowded; N20 gives most of the value.
- **AI explainer (N27):** costs money per use; MCP (N41) lets users bring their own assistant for free.

---

## Sources

**Competitor features:** [Oliveboard mock analysis](https://www.oliveboard.in/blog/ai-based-mock-test-analysis/) · [Oliveboard live-test analysis help](https://oliveboard7078.zendesk.com/hc/en-us/articles/12771997194513-How-to-Analyse-My-Live-Test-Performance) · [Testbook Pass](https://testbook.com/pass) · [Testbook free live tests](https://testbook.com/free-live-tests-and-quizzes) · [PracticeMock](https://www.practicemock.com/ibps-po-test-series/) · [ixamBee free mocks](https://www.ixambee.com/free-mock-tests) · [Embibe adaptive practice](https://www.embibe.com/in-en/best-education-content/dynamic-and-adaptive-practice-to-increase-competency-levels/) · [Adda247](https://www.adda247.com/) · [LeetCode study plans](https://leetcode.com/studyplan/) · [GfG problem of the day](https://www.geeksforgeeks.org/problem-of-the-day)

**Aspirant feedback:** [Quora: Oliveboard vs Testbook](https://www.quora.com/Which-is-the-best-mock-test-series-for-banking-Oliveboard-or-Testbook) · [Adda247 Play Store](https://play.google.com/store/apps/details?id=com.adda247.app&hl=en_IN) · [Adda247 reviews](https://adda247.pissedconsumer.com/review.html) · [Testbook reviews](https://testbook.pissedconsumer.com/review.html) · [Testbook Trustpilot](https://www.trustpilot.com/review/testbook.com) · [Mock test strategy](https://prepmatic.in/exams/banking/mock-test-strategy/) · [r/developersIndia wiki](https://wiki.developersindia.in/faqs/tech-interviews) · [Placement prep sites 2026](https://placd.in/blog/best-placement-preparation-websites-india-2026)

**Exam numbers and patterns:** [SSC CGL 28 lakh applications](https://www.adda247.com/exams/ssc/ssc-received-28-lakh-applications-for-cgl-posts-against-14582-vacancies/) · [PIB release](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2261451&reg=48&lang=2) · [SSC CGL 2026 pattern](https://www.adda247.com/jobs/ssc-cgl-syllabus-and-exam-pattern-2026/) · [RRB NTPC applicants](https://www.careerpower.in/blog/12167679-candidates-applied-for-rrb-ntpc-2025-exam) · [RRB NTPC syllabus](https://www.careerpower.in/rrb-ntpc-syllabus.html) · [UPSC applicants](https://bharatnama.substack.com/p/146-how-does-upsc-pick-958-from-nine) · [TGPSC Group 2](https://www.deccanchronicle.com/southern-states/telangana/telangana-group-ii-results-released-tgpsc-publishes-general-rankings-and-scores-1866230) · [LIC AAO applicants](https://www.bankersadda.com/516000-candidates-applied-for-lic-aao-and-ae-posts/) · [IBPS calendar 2026-27](https://www.ibps.in/wp-content/uploads/IBPS_CALENDAR_2026-27_final.pdf) · [RBI Grade A 2026 pattern](https://www.oliveboard.in/blog/rbi-grade-a-exam-pattern/) · [SSB OIR test guide](https://ncaacademy.com/ssb-oir-test-complete-guide/) · [SSB screening (OIR and PP&DT)](https://www.cavalier.in/screening-test)

**Official papers and keys:** [UPSC previous papers](https://www.upsc.gov.in/examinations/previous-question-papers) · [APPSC question papers](https://portal-psc.ap.gov.in/HomePages/QuestionPapersofVariousNotifications) · [APPSC keys](https://portal-psc.ap.gov.in/HomePages/KeysToPapers) · [SSC answer keys](https://ssc.gov.in/home/answer-key)

**Learning science:** [Dunlosky et al. 2013](https://pubmed.ncbi.nlm.nih.gov/26173288/) · [Cepeda et al. 2006](https://pubmed.ncbi.nlm.nih.gov/16719566/) · [Brunmair & Richter 2019](https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf) · [FSRS](https://github.com/open-spaced-repetition/free-spaced-repetition-scheduler)

**Platform, privacy, sustainability:** [Google practice-problem rich results](https://developers.google.com/search/docs/appearance/structured-data/practice-problems) · [WCAG timing adjustable](https://www.getstark.co/wcag-explained/operable/enough-time/timing-adjustable/) · [Umami and alternatives](https://umami.is/blog/best-self-hosted-web-analytics-tools) · [Plausible vs Umami vs GoatCounter](https://inimino.org/plausible-vs-umami-vs-goatcounter-privacy-first-analytics-compared-for-2026/) · [DPDP Rules timeline](https://legismith.com/dpdp-rules-2025-timeline/) · [Khan Academy funding](https://fourweekmba.com/how-does-khan-academy-make-money/) · [Spring Boot support timeline](https://spring.io/projects/spring-boot#support) · [MCP authorization spec](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2025-11-25/basic/authorization.mdx)

Some figures come from coaching sites that also sell prep; only their factual claims (candidate counts, published patterns) are used here. Check each exam's official notification before building it.
