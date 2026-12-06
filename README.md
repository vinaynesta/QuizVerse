# QuizVerse

QuizVerse is a free exam-preparation web app for Indian competitive exams (IBPS, SBI, RBI, APPSC and the SSB OIR test) and tech interviews. It has timed section quizzes and full mock tests in each exam's real pattern, server-scored leaderboards and live contests, practice sets with instant feedback, spaced-repetition review, and an MCP server so AI assistants can quiz you and read your progress. It works offline as an installable app.

## Features

- **Exams and tech interview prep:** IBPS Clerk, SBI Clerk, IBPS RRB Clerk, IBPS RRB PO (Officer Scale I), IBPS PO, SBI PO, RBI Assistant and RBI Grade A (Paper I) papers (English, Quant, Reasoning, General Awareness, Computer Knowledge), APPSC Group 1 Prelims, the SSB OIR test (verbal and non-verbal), plus a Tech Interview Prep track with DSA, Java, Python, JavaScript, TypeScript, Spring Boot, React, Vue, Node.js, SQL & Databases, Operating Systems, Computer Networks, System Design, Git & DevOps and AI (180 hand-written questions each, 60 per level, Easy/Medium/Hard, with explanations). About 46,400 unique questions in 424 practice topics.
- **Multiple quizzes per subject:** each subject has numbered quizzes, and "New Quiz" loads the next one.
- **Instant feedback:** after each answer you see whether it was correct,
 the right answer and a short explanation.
- **Score summary:** a final screen shows your score and percentage.
- **Accounts:** sign up and log in to keep a history of every quiz you finish, with your past scores on the "My scores" page. The profile page (click your name) edits your name and email, changes your password and deletes your account.
- **Real exam screen:** question palette (answered / not answered / not visited / marked), mark for review, previous/next, keyboard shortcuts (1–4 answer, N next, P previous, M mark, B bookmark, S submit, L English/Hindi). The timer counts down to a fixed end time and a running quiz survives a page refresh.
- **Progress:** best score per quiz on the exam page, score trend chart, accuracy and average time per topic, and your five weakest topics.
- **Full mock tests:** sit a whole Prelims or Mains paper from the exam page (Easy, Medium or Hard: 5 or 10 of each for most papers, 10 for SSB OIR, 30 for RBI Grade A, 35 for IBPS RRB Clerk Prelims). Each section has its own timer and locks when its time is up or you submit it, as in IBPS exams. The result shows a score for each section and overall, and a refresh resumes the test.
- **Cutoffs:** Prelims mock results show the last published General-category cutoff range across states, a few large states, and where your score falls. The figures (in `scripts/build_exams.py`, with sources) come from coaching-site tables, so they're marked approximate.
- **Installable app and offline practice:** add QuizVerse to your phone's home screen from the browser. Pages and every quiz you've opened once work without internet; results finished offline are kept on the device and saved to your account when you're back online.
- **Daily quiz and streaks:** the same 10 mixed questions (4 quant, 3 reasoning, 3 English, 10 minutes) for everyone each day, picked in the browser from the date. "My scores" shows your day streak, best streak and progress towards a daily goal you choose. Days follow India time (IST).
- **Daily tech challenge and question of the day:** a second daily card with 5 tech questions in 5 minutes (one each from 5 of the 15 tech subjects), and one tech question to answer right on the home page. Both are the same for everyone that day.
- **Share and dark mode:** "Share result" on the score screen makes an image of your score for WhatsApp and other apps (or downloads it on desktop). Every page has a light/dark toggle; without a choice it follows the device setting.
- **Challenge a friend:** after an exam quiz or full mock, "Challenge a friend" makes a link (`challenge.html?code=...`). Friends see your score, take the same quiz through the link, and appear on that challenge's scoreboard (each friend's first try counts). Viewing is open to anyone; taking it needs an account. Exam quizzes and mocks are re-scored on the server from the answer key, so scores can't be inflated from the browser.
- **Google sign-in:** "Continue with Google" on the login and sign-up pages creates an account (no password needed) or signs you in. An existing account is never joined to Google automatically: log in with your password and connect Google on the profile page. Google-only accounts can set a password later. The button only appears when `GOOGLE_CLIENT_ID` is set.
- **Forgot password:** "Forgot password?" on the login page emails a reset link (valid 30 minutes, single use). Using it logs out every device. Needs email set up (`RESEND_API_KEY`, `MAIL_FROM`, `QUIZVERSE_PUBLIC_URL`); in local test mode the email is printed to the log instead.
- **Email reminders and weekly summary:** opt-in on the profile page. A reminder after 3 days without a quiz (once per quiet spell, 6:15 p.m. IST) and a Monday 8:10 a.m. IST summary of the week. Every email has a one-click unsubscribe link and `List-Unsubscribe` headers. Runs on one server instance only (a second one would send duplicates).
- **Server scoring and leaderboards:** timed exam quizzes and full mocks are published without answers. The server scores them (`POST /api/quiz/submit`), checks the time limit with a signed start token, and returns the answer key for the review. Results with a valid receipt are ranked on per-quiz and weekly leaderboards (`leaderboard.html`). Practice sets keep their answers on the device, so practice still works offline. Users can appear as "Anonymous".
- **Live contests:** admins schedule a contest on `contests.html` (any exam quiz or full mock, a start time and a duration). Users register, then sit the paper in the window: the server serves it with questions and options shuffled per person, keeps the time, and scores it. Ranks and percentiles are published when it ends. Designed for one server instance; a big contest at one start time needs a larger hosting plan and more database connections.
- **Practice:** revise questions you got wrong or skipped, bookmark questions, build custom quizzes by topic/difficulty/length/time, and report broken questions.
- **Grouped questions:** medium and hard Quant quizzes end with a data interpretation table, Reasoning quizzes with a floor puzzle and English quizzes with a reading comprehension passage, each shared by 5 questions and shown above every one of them. Contests keep a set's questions together.
- **Step-by-step solutions:** generated Quant and Reasoning questions show the working line by line, with shortcuts; English solutions add a method line for the question type.
- **Hindi (draft):** easy Quant questions on percentages, simple interest, profit and speed have a Hindi version; the हिंदी button (or L) on the quiz screen switches. Machine-drafted and marked "Draft" until a fluent reviewer checks it.
- **Computer Knowledge and General/Banking Awareness (draft):** the Mains sections that used to say "coming soon" now have quizzes and are part of the full mocks: Computer Knowledge (IBPS RRB Clerk, IBPS RRB PO, RBI Assistant) and General/Financial/Economy/Banking Awareness (every Mains paper). Static facts only, no current affairs. Every question is marked "Draft" until someone checks it.
- **APPSC Group 1 Prelims (draft):** both screening papers in the real pattern, 1/3 negative marking. Paper I: History & Culture, Polity, Indian & AP Economy, Geography. Paper II: General Mental Ability (from the reasoning generator), Administrative & Psychological Abilities, Science & Technology. Each section is 30 questions in 30 minutes, 5 quizzes per level, and each paper has 5 full mocks per level. Current Events stays "coming soon" because it goes out of date. The per-section split is the usual one; the notification gives only per-paper totals. Every hand-written question is marked "Draft" until checked, and Andhra-specific facts most need a local reviewer.
- **SSB OIR test:** Stage I screening of the Services Selection Board (NDA, CDS, AFCAT, TES and other officer entries): Booklet 1 Verbal Reasoning and Booklet 2 Non-verbal Reasoning, 50 questions in 17 minutes each, no negative marking, 10 quizzes per level and 10 full mocks. Every answer is computed (`scripts/gen_oir.py`). Non-verbal questions (figure series, analogies, mirror and water images, odd figure out, rotation, pattern completion, paper folding, dice) are drawn as figures in the quiz page. PP&DT, psychology tests, GTO tasks and the interview can't be marked and are not included.
- **Spaced-repetition review:** every question you got wrong, skipped or bookmarked gets a next-review date from your answer history; "Due for review" on the practice page serves today's queue (India time).
- **Attempt-strategy report:** after a timed quiz or mock, questions are sorted into correct-quick, correct-slow, wrong and skipped, with the time spent on wrong answers and tips for the next attempt.
- **Retry wrong answers:** from the result screen, retry only the questions you got wrong, with answers hidden until you submit the retry.
- **Rank and percentile:** verified quizzes and mocks show your rank and "better than N% of attempts" next to the leaderboard link.
- **Extra time and accessibility:** an optional extra-time setting on timed quizzes (a third more time; such results are never ranked), time warnings announced to screen readers once per section, and reduced motion for the timer.
- **AI assistants (MCP):** connect Claude or another MCP client to `/mcp`. Without an account it can show exam patterns and quiz you on practice questions; with a personal access token from the profile page it can read your progress and due reviews, save practice sets (unranked) and bookmarks; admins get report and Draft-review tools. Timed papers stay on the site. See [`docs/MCP_INTEGRATION.md`](docs/MCP_INTEGRATION.md).
- **Question editor (admins):** on the reports page, edit a question's text, options, answer or solution, or hide it. Edits are stored by question id and applied on the next data build (see Question data), so history and bookmarks stay attached.

## How it works

1. The home page (`index.html`) lists the exams from `data/index.json`; an exam page (`exam.html?exam=<id>`) shows its stages, sections, levels, quizzes and full mocks.
2. A quiz opens as `quiz.html?exam=…&stage=…&section=…&level=…&quiz=N` (or `&mock=N` for a full mock, or `?practice=…` for practice sets). The browser loads the quiz file from `data/` and runs the exam screen and timer.
3. **Timed exam quizzes and mocks are scored on the server.** Their files have no answers; `POST /api/quiz/start` returns a signed start token and `POST /api/quiz/submit` scores the answers from `answer-keys.json` (on the classpath, never served), returns the key for the review and, if on time, a receipt that makes the result count on leaderboards.
4. **Practice sets** (topics, mistakes, bookmarks, due reviews, daily quizzes, Tech Interview Prep) use the practice pools in `data/topics/`, which include answers, so they give instant feedback and work offline.
5. Logged-in results are saved with every answer (`POST /api/attempts`); stats, reviews and streaks are built from them. Offline results are queued and saved later.

## Accounts and quiz history

The Spring Boot app has a JSON API backed by a database whose tables are created and migrated by Flyway (`src/main/resources/db/migration`). The main endpoints are below; the complete, generated list with access rules is in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md#endpoints-and-who-can-call-them).

| Endpoint | Purpose |
|---|---|
| `POST /api/auth/register` | Create an account (username, email, name, password) and log in |
| `POST /api/auth/login` | Log in with username or email |
| `POST /api/auth/logout` | Log out |
| `POST /api/auth/google` | Sign in or sign up with a Google ID token |
| `POST`/`DELETE /api/me/google` | Connect or disconnect Google on the logged-in account (disconnecting needs a password set) |
| `GET /api/status` | Public: whether storage is temporary (test mode) and the Google client id |
| `POST /api/challenges/from-attempt/{attemptId}` | Make (or get) the challenge link for one of your exam quizzes or mocks |
| `GET /api/challenges/{code}` | Public: the challenge's quiz, the challenger's score and friends' scores |
| `GET /api/me` | The logged-in user, or 401 |
| `PUT /api/me` | Change name and email (page `profile.html`) |
| `POST /api/me/password` | Change password (needs the current one, except for a Google-only account's first password); logs out the user's other sessions |
| `DELETE /api/me` | Delete the account and all its data (needs the password, or the username typed out for a Google-only account) |
| `GET /api/attempts` | The user's finished quizzes, newest first |
| `POST /api/attempts` | Save a finished quiz, with the answer to each question |
| `GET /api/attempts/best` | Best score per quiz (exam page badges) |
| `GET /api/me/topics` | Accuracy and average time per topic |
| `GET /api/me/streak` | Day streak, quizzes finished today, daily goal, and whether today's daily quiz is done |
| `PUT /api/me/goal` | Set the daily goal (1-10 quizzes) |
| `GET /api/me/mistakes` | Questions whose latest answer was wrong or skipped |
| `GET /api/me/bookmarks`, `PUT`/`DELETE /api/me/bookmarks/{questionId}` | Bookmarks |
| `POST /api/reports` | Report a question |
| `GET /api/admin/reports`, `POST /api/admin/reports/{id}/resolve` | Review reports (admins only, page `reports.html`) |
| `GET /api/me/review` | Questions due for spaced-repetition review today |
| `POST /api/quiz/start`, `POST /api/quiz/submit` | Server scoring of timed quizzes and mocks (start token, score, answer key, receipt) |
| `GET /api/leaderboards/weekly`, `/quiz`, `/standing`; `PUT /api/me/leaderboard` | Leaderboards, your rank and percentile; show yourself as "Anonymous" |
| `GET /api/contests`, `/{id}`, `/{id}/results`; `POST /{id}/register`, `GET /{id}/paper`, `POST /{id}/submit` | Live contests |
| `POST /api/admin/contests`, `DELETE /api/admin/contests/{id}` | Schedule or remove contests (admins) |
| `GET`/`PUT`/`DELETE /api/admin/question-edits…`, `GET …/export` | Admin question editor and the `question_edits.json` export |
| `POST /api/auth/password-reset`, `…/confirm` | Forgot-password email and setting a new password |
| `PUT /api/me/email-preferences`, `POST /api/email/unsubscribe` | Email reminders and one-click unsubscribe |
| `GET`/`POST /api/me/mcp-tokens`, `DELETE /api/me/mcp-tokens/{id}` | Personal access tokens for AI assistants |
| `POST /mcp` | MCP server (JSON-RPC 2.0) for AI assistants; see [`docs/MCP_INTEGRATION.md`](docs/MCP_INTEGRATION.md) |

Login uses a session cookie (30 days). Passwords are stored as BCrypt hashes. Requests that change data need the CSRF token from the `XSRF-TOKEN` cookie in an `X-XSRF-TOKEN` header, which `static/js/api.js` adds. When you finish a quiz while logged out, the result is kept for that browser tab and saved once you log in or sign up.

## Architecture

```mermaid
flowchart LR
    user(["Browser / installed app"]) --> sw["Service worker<br/>offline cache"]
    sw -->|pages, JS, quiz JSON| boot
    sw -->|JSON /api/*| boot
    ai(["AI assistants<br/>(MCP clients)"]) -->|"POST /mcp"| boot
    subgraph host["Docker container"]
        boot["Spring Boot 3<br/>static site + REST API + MCP server<br/>Spring Security sessions"]
        keys[("answer-keys.json<br/>classpath only")]
        boot --- keys
    end
    boot -->|JPA + Flyway| pg[("PostgreSQL (Aiven)<br/>H2 locally")]
    boot -.->|verify ID token| google(["Google sign-in"])
    boot -.->|email| resend(["Resend"])
```

Quizzes run in the browser from static JSON; the server scores timed papers, and stores accounts, results and per-question answers. The schema below and everything in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) (components, endpoints with access rules, entities, frontend modules, configuration, CI/CD pipeline) is **generated from the code** by `scripts/build_architecture.py`:

- **On every commit:** turn on the repo's hook once per clone with `git config core.hooksPath .githooks`. A commit that touches the code, migrations, pages, config or workflows then regenerates the diagrams and adds them to the same commit.
- **In CI:** the build fails if the docs don't match the code, so a commit made without the hook can't merge stale diagrams.
- **By hand:** `python3 -I scripts/build_architecture.py`.

**AI assistants (MCP):** the app runs a Model Context Protocol server at `/mcp`. Without an account an assistant can browse exams and quiz you on practice questions; with a personal access token from the profile page it can also read your progress and, with write access, save practice sets and bookmarks; admins get report and Draft-review tools. Connect Claude Code with `claude mcp add --transport http quizverse https://<host>/mcp` (add `--header "Authorization: Bearer <token>"` for your own data). Tools, security rules and the OAuth plan are in [`docs/MCP_INTEGRATION.md`](docs/MCP_INTEGRATION.md); the request pipeline, sequence diagrams for every MCP workflow, the token lifecycle and a generated UML class diagram are in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md#mcp-server-ai-assistants).

### Database schema

<!-- BEGIN GENERATED: schema -->
```mermaid
erDiagram
    app_user ||--o{ quiz_attempt : "user_id, on delete cascade"
    challenge |o--o{ quiz_attempt : "challenge_id, on delete set null"
    quiz_attempt ||--o{ attempt_answer : "attempt_id, on delete cascade"
    app_user ||--o{ bookmark : "user_id, on delete cascade"
    app_user ||--o{ question_report : "user_id, on delete cascade"
    quiz_attempt ||--o| challenge : "attempt_id, on delete cascade"
    app_user ||--o{ password_reset_token : "user_id, on delete cascade"
    contest ||--o{ contest_entry : "contest_id, on delete cascade"
    app_user ||--o{ contest_entry : "user_id, on delete cascade"
    app_user ||--o{ mcp_token : "user_id, on delete cascade"
    app_user {
        bigint id PK "not null"
        varchar username UK "30, not null"
        varchar email UK "254, not null"
        varchar display_name "60, not null"
        varchar password_hash "100, nullable"
        timestamptz created_at "not null"
        int daily_goal "not null"
        varchar google_subject UK "255, nullable"
        boolean email_reminders "not null"
        boolean email_weekly "not null"
        varchar email_token UK "43, nullable"
        timestamptz last_reminder_at "nullable"
        timestamptz last_weekly_at "nullable"
        boolean leaderboard_hidden "not null"
    }
    quiz_attempt {
        bigint id PK "not null"
        bigint user_id FK "not null"
        varchar exam_id "64, not null"
        varchar stage_id "64, not null"
        varchar section_id "64, not null"
        varchar level_id "64, not null"
        int quiz_index "not null"
        varchar quiz_title "200, not null"
        double score "not null"
        double max_marks "not null"
        int correct "not null"
        int wrong "not null"
        int skipped "not null"
        boolean timed "not null"
        int time_used_seconds "not null"
        timestamptz completed_at "not null"
        varchar kind "16, not null"
        bigint challenge_id FK "nullable"
        boolean verified "not null"
        varchar receipt_hash UK "64, nullable"
    }
    attempt_answer {
        bigint id PK "not null"
        bigint attempt_id FK "not null"
        varchar question_id "16, not null"
        varchar subject "32, not null"
        varchar topic "64, not null"
        int chosen "nullable"
        boolean correct "not null"
        int seconds "not null"
    }
    bookmark {
        bigint id PK "not null"
        bigint user_id FK "not null"
        varchar question_id "16, not null"
        timestamptz created_at "not null"
    }
    question_report {
        bigint id PK "not null"
        bigint user_id FK "not null"
        varchar question_id "16, not null"
        varchar reason "32, not null"
        varchar note "500, nullable"
        boolean resolved "not null"
        timestamptz created_at "not null"
    }
    challenge {
        bigint id PK "not null"
        varchar code UK "10, not null"
        bigint attempt_id FK,UK "not null"
        timestamptz created_at "not null"
    }
    password_reset_token {
        bigint id PK "not null"
        bigint user_id FK "not null"
        varchar token_hash UK "64, not null"
        timestamptz expires_at "not null"
        boolean used "not null"
        timestamptz created_at "not null"
    }
    contest {
        bigint id PK "not null"
        varchar title "120, not null"
        varchar quiz_key "200, not null"
        timestamptz starts_at "not null"
        int minutes "not null"
        timestamptz created_at "not null"
    }
    contest_entry {
        bigint id PK "not null"
        bigint contest_id FK "not null"
        bigint user_id FK "not null"
        timestamptz registered_at "not null"
        timestamptz started_at "nullable"
        timestamptz submitted_at "nullable"
        varchar chosen "1500, nullable"
        double score "nullable"
        int correct "nullable"
        int wrong "nullable"
        int skipped "nullable"
        int seconds_used "nullable"
    }
    question_edit {
        bigint id PK "not null"
        varchar question_id UK "16, not null"
        varchar question "4000, nullable"
        varchar options "2000, nullable"
        int answer "nullable"
        varchar explanation "4000, nullable"
        boolean hidden "not null"
        varchar note "500, nullable"
        varchar edited_by "50, not null"
        timestamptz updated_at "not null"
    }
    mcp_token {
        bigint id PK "not null"
        bigint user_id FK "not null"
        varchar name "60, not null"
        varchar token_hash UK "64, not null"
        varchar scopes "40, not null"
        timestamptz created_at "not null"
        timestamptz expires_at "not null"
        timestamptz last_used_at "nullable"
    }
```
<!-- END GENERATED: schema -->

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | Plain HTML, CSS and vanilla JavaScript |
| Question store | Static JSON files in `src/main/resources/static/data/` |
| Server | Spring Boot 3.2 (Java 21, Maven): serves the static files, the JSON API and server scoring (Spring Security, Spring Data JPA, Flyway) |
| AI integration | MCP server at `/mcp` (Model Context Protocol, Streamable HTTP, implemented in a Spring controller; no extra dependencies) |
| Content generation | Python 3 scripts in `scripts/` (computed Quant, Reasoning, DI, puzzles and SSB OIR figures; hand-written GA, English and tech banks) |
| Database | H2 file database locally (`./data/`), PostgreSQL in production (Aiven) |
| Hosting | Any Docker host, built from the `Dockerfile` with the variables under Configuration. It ran on Railway; the move to a free host is planned in [`docs/ZERO-BUDGET.md`](docs/ZERO-BUDGET.md) (roadmap N28). CI (`.github/workflows/maven.yml`) rebuilds the question data, checks the docs, builds and tests every push and pull request; GitHub code scanning (CodeQL) checks pull requests. |

## Exams

Most exams have a **Prelims** and a **Mains** stage (APPSC Group 1 has two Prelims papers, RBI Grade A one objective paper, SSB OIR one screening stage). Every section has Easy, Medium and Hard levels; the number of quizzes per level depends on the exam and section (5 to 35, see Full mock tests above and the generated table in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md#question-content)). A quiz has the real section's question count, marks and time limit, auto-submits at zero, and applies the exam's negative marking per wrong answer, scaled to the question's marks: 0.25 for the bank exams, 1/3 for RBI Grade A and APPSC Group 1, none for SSB OIR.

| Exam | Prelims | Mains |
|---|---|---|
| IBPS Clerk | English 30q/20m, Numerical 35q/20m, Reasoning 35q/20m | Reasoning 40q/60 marks/35m, English 40q/35m, Quant 40q/50 marks/35m |
| SBI Clerk | English 30q/20m, Quant 35q/20m, Reasoning 35q/20m | English 40q/35m, Quant 50q/45m, Reasoning 50q/60 marks/45m |
| IBPS RRB Clerk | Reasoning 40q/25m, Numerical 40q/20m | Reasoning 40q/50 marks/30m, English 40q/30m, Numerical 40q/50 marks/30m |
| IBPS RRB PO | Reasoning 40q/25m, Quant 40q/20m | Reasoning 40q/50 marks/30m, English 40q/30m, Quant 40q/50 marks/30m, Computer 40q/20 marks/15m, General Awareness 40q/15m |
| IBPS PO | English 30q/20m, Quant 35q/20m, Reasoning 35q/20m | Reasoning & Computer 45q/60 marks/60m, English 35q/40 marks/40m, Data Analysis 35q/60 marks/45m |
| SBI PO | English 40q/20m, Quant 30q/20m, Reasoning 30q/20m | Reasoning & Computer 40q/60 marks/50m, Data Analysis 30q/60 marks/45m, English 35q/40 marks/40m |
| RBI Assistant | English 30q/20m, Numerical 35q/20m, Reasoning 35q/20m | Reasoning 40q/30m, English 40q/30m, Numerical 40q/30m |
| APPSC Group 1 | Paper I: History and Culture, Polity, Economy, Geography (30q/30m each); Paper II: Mental Ability, Administrative and Psychological Abilities, Science and Technology (30q/30m each); 1/3 negative marking | Not included (Mains is descriptive). Current Events stays "coming soon". |
| SSB OIR | Stage I screening: Verbal 50q/17m, Non-verbal 50q/17m; no negative marking | None: PP&DT, psychology tests, GTO and the interview can't be marked |
| RBI Grade A | Paper I (the only online stage): Reasoning 50q/45m, Quant incl. DI 50q/45m, English 20q/15m, General Awareness 50q/30m; 1/3 negative marking | None: Paper II (descriptive English) can't be marked as a quiz, so it's left out |

General/Financial Awareness and Computer Knowledge sections use the hand-written draft banks in `scripts/ga_bank/` (static facts, no current affairs). Reasoning & Computer Aptitude sections cover the reasoning part only. PO Mains also has a descriptive paper (letter and essay) that can't be marked as a quiz, so it's left out. APPSC Group 1 has its own 1/3 negative marking (`negativeMarking` on the exam in `index.json`, used by the browser and the server). The PO and RBI Assistant patterns are from the last notifications; check each new one. A Java practice set and the Tech Interview Prep track (both untimed, instant feedback) are also included.

The patterns come from a published summary of the 2026 patterns plus IBPS pages seen in search results. IBPS's own handout PDFs could not be opened, so check the notification for your cycle.

## Question data

Everything lives in `src/main/resources/static/data/`. `index.json` lists exams, sections, levels and quiz files. Each quiz file is an array of:

```json
{ "id": "...", "topic": "...", "question": "...", "options": ["A", "B", "C", "D"], "answer": 1, "explanation": "..." }
```

`answer` is the zero-based index into `options`. **Timed exam quiz files have no `answer` or `explanation`:** `build_exams.py` writes those to `src/main/resources/answer-keys.json` (on the classpath, never served), and the server scores exam quizzes and mocks from it. The practice topic pools (`data/topics/`) keep the answers so practice works offline. `id` is a hash of the subject, question text and options, so it stays the same when the data is rebuilt; saved answers, bookmarks and reports point at it. Each question also has `subject` and `level`. The data is generated by scripts, in this order:

```bash
python3 -I scripts/gen_banks.py scripts/banks                      # numerical + reasoning banks (answers computed)
python3 -I scripts/gen_oir.py scripts/banks                        # SSB OIR verbal + non-verbal banks (answers computed)
python3 -I scripts/gen_groups.py scripts/banks                     # DI tables and puzzles: 5 questions per set-up
python3 -I scripts/build_questions.py scripts/legacy/java_questions.sql src/main/resources/static/data   # Java quizzes
python3 -I scripts/build_exams.py scripts/banks scripts/english_bank src/main/resources/static/data src/main/resources/answer-keys.json
python3 -I scripts/build_tech.py scripts/tech_bank src/main/resources/static/data   # Tech Interview Prep
python3 -I scripts/build_topics.py src/main/resources/static/data src/main/resources/answer-keys.json scripts/ga_bank  # topic pools for practice sets
```

CI rebuilds the data and fails if the committed files differ, so always commit the regenerated output. Changing a question's text or options in a bank changes its id; any bookmarks or history on the old id stop finding it (history totals are kept). To fix a question without that, use the admin editor: download `question_edits.json` from the reports page into `scripts/`, rerun the scripts and commit. Edits keep the original id.

Other inputs: `scripts/banks/groups_*.json` (DI and puzzle sets, `gen_groups.py`), `scripts/english_bank/rc_*.json` (reading passages), `scripts/ga_bank/{computer,banking}/*.json` (Computer Knowledge and General/Banking Awareness; each question carries its own `level`, every file in a folder is read). A subject's `more/` folder is a second bank: it adds quizzes after the existing ones when it holds a full set (APPSC quizzes 4-5), otherwise it joins practice only (Computer and Banking extras), so published quizzes never change. Items with `"needsReview": true` show a "Draft" badge; remove the flag once a person has checked the facts. IBPS Clerk, IBPS RRB Clerk, IBPS RRB PO and IBPS PO have 10 quizzes per section and 10 full mocks per level in Prelims and Mains. IBPS RRB Clerk's Prelims Reasoning and Numerical Ability have 35 quizzes per level (quizzes 16-20 come from a fifth generated bank, `*_5.json`, and quizzes 21-35 from a sixth, `*_6.json`, both Prelims only), and its Mains Reasoning, Numerical Ability and English have 15 per level (English from a third English block, `scripts/english_bank/more2/`, `englishThirdQuizzes` in `EXAMS`) (the Quant and Reasoning come from a fourth generated bank, `*_4.json`, with `generatedBlocks` in `EXAMS`), so its Prelims has 35 full mocks per level. IBPS PO's extra quizzes and all of IBPS RRB PO come from a third generated bank (`*_<level>_3.json`, `THIRD_POOLS`; a slice is written as `("_3", n)` in `EXAMS`). The clerk exams (and APPSC Mental Ability) also take a slice of a second generated bank, `scripts/banks/{quant,reasoning}_<level>_2.json` (`MORE_POOLS` in `gen_banks.py`, `extraPool`/`moreQuizzes` in `build_exams.py`): it adds quizzes 6-10 (APPSC: 4-5) after the existing ones, which never change, so saved scores and leaderboards stay valid. Each exam takes its own 250-question slice of the generated Quant and Reasoning banks (`EXAM_POOLS` in `gen_banks.py`, one per exam in `EXAMS`; raise it when adding an exam). RBI Grade A takes slices of three generated banks (two of `*_7.json`, three of `*_8.json`, one of `*_9.json`; `SEVENTH_POOLS`, `EIGHTH_POOLS`, `NINTH_POOLS`; `pool`, `extraPool` and four `generatedBlocks` in `EXAMS`), so Reasoning and Quant have 30 quizzes per level. Their medium and hard quizzes 16-30 take DI tables and puzzles from a second set bank, `scripts/banks/groups_<level>_2.json` (`gen_groups.py`; `"groups": "_2"` on those blocks), which no other exam reads. English has 30 too: 10 from the first two English banks, 5 from the third English block and 15 from questions those blocks left unused (`leftoverBlocks`). Its General Awareness is one all-India mix of the banking, economy, polity, geography, history and science-tech banks, without the Andhra-only files (`GK_MIX` in `build_exams.py`): 30 quizzes per level, quizzes 11-20 from questions the first two blocks left unused, 21-25 from the rest plus an RBI-only hand-written block, `scripts/ga_bank/banking/rbi-extra/` (about 110 questions per level), and 26-30 from what remains plus a second one, `rbi-extra-2/` (about 250 per level, including computed banking and economics calculations). Both are Draft; leftover blocks name them as `"ga:banking/<folder>"`, and no other exam reads those folders. All four sections have 30, so it has 30 full mocks per level. SSB OIR reads `scripts/banks/oir_{verbal,nonverbal}_<level>.json` (`gen_oir.py`, 550 questions per level, `quizzesPerLevel` 10; the 50 spare per level go to practice). Its figures are text: an option such as `fig:3x3:#..o.x..^` or a `[[fig:...]]` token in the question text, drawn by `static/js/figures.js`.

Prelims cutoffs live in `CUTOFFS` in `scripts/build_exams.py`, each with its source URLs. Update them after each result (only with a source), rebuild, and commit `index.json`.

The service worker (`static/sw.js`) caches pages, scripts and quiz data for offline use. It fetches pages, CSS and JS from the network first, so deploys show up straight away; bump its `VERSION` only to force-clear old caches. It never caches `/api/` responses.

Quiz pages show a random background from `static/images/` (every image except `feels like we just met yesterday.jpeg`, which is the home and exam page backdrop). After adding or removing images, run:

```bash
python3 -I scripts/build_backgrounds.py src/main/resources/static
```

English questions are hand-written in `scripts/english_bank/` (a first bank, `more/` and `more2/`, 200 questions per level each); reading passages are in `rc_*.json`. Each exam takes 250-question slices of the generated Quant and Reasoning banks per block of 5 quizzes. Questions do not repeat within a section and level.

Tech questions are hand-written in `scripts/tech_bank/<subject>/{easy,medium,hard}.json` (60 per level, made into 6 quizzes of 10). `build_tech.py` checks each question (4 distinct options, an answer, an explanation, no duplicates). To add a subject, create its folder and add it to `SUBJECTS` in `build_tech.py`, `SUBJECTS` in `build_topics.py` and `TECH_SUBJECTS` in `static/js/questions.js`.

## Running locally

Requirements: JDK 21.

```bash
bash ./mvnw spring-boot:run
```

Then open http://localhost:8080. Accounts are stored in an H2 database file under `./data/` (git-ignored); delete that folder to start fresh. Run the tests with `bash ./mvnw test` (`mvnw` may not be executable in a fresh clone, hence `bash`). Behind a TLS-intercepting proxy, point Maven at a truststore that includes the proxy's CA (`MAVEN_OPTS="-Djavax.net.ssl.trustStore=… -Djavax.net.ssl.trustStorePassword=…"`).

To try the MCP server locally: `claude mcp add --transport http quizverse-local http://localhost:8080/mcp`, or connect [MCP Inspector](https://github.com/modelcontextprotocol/inspector) to that URL with the Streamable HTTP transport.

While the app uses H2, every page shows a small "Test mode" strip above the account bar, because H2 data is only meant to be temporary. On Railway (detected by its `RAILWAY_ENVIRONMENT_NAME` variable) the app refuses to start with H2 at all, since every deploy wipes the container's disk: set the prod profile and the `PG*` variables (see Configuration).

The database schema is managed by Flyway (`src/main/resources/db/migration`). To change it, add a new `V<n>__description.sql` file; never edit a migration that has already run.

## Configuration

**Local secrets.** Copy `.env.example` to `.env` and fill in values; Spring Boot loads `./.env` automatically. `.env` is gitignored and never committed. In production, set the same names as Railway service variables. The `application*.properties` files only reference these as `${VAR}` and must never hold real values.

**Leak guard.** Enable the pre-commit hook once per clone with `git config core.hooksPath .githooks`. It blocks commits that stage `.env`, key files or `application-local.properties`, or that add lines that look like API keys, passwords, database URLs with credentials or MCP access tokens (`qvm_…`).

| Variable | Purpose |
|---|---|
| `PORT` | HTTP port. Defaults to 8080 and is set automatically on Railway. |
| `QUIZVERSE_ADMIN_USERNAMES` | Comma-separated usernames with admin rights: question reports and the question editor, contests, and admin MCP tools (re-checked on every MCP call). |
| `GOOGLE_CLIENT_ID` | OAuth 2.0 web client id from Google Cloud Console (ends in `.apps.googleusercontent.com`). Turns on Google sign-in; leave unset to hide it. It's public (the page sends it to Google), so it isn't a secret. |
| `RESEND_API_KEY` | API key from [Resend](https://resend.com) for sending email (forgot password, reminders). **Secret**: set it only as a Railway variable. Leave unset to turn email off. |
| `MAIL_FROM` | Sender, e.g. `QuizVerse <no-reply@yourdomain>`. The domain must be verified in Resend (SPF and DKIM DNS records). |
| `QUIZVERSE_PUBLIC_URL` | The site's address for links in emails, e.g. `https://thequizverse.up.railway.app`. Required for reset emails in production. |
| `QUIZVERSE_SIGNING_KEY` | **Secret.** Signs quiz start tokens and receipts for leaderboards. A long random string (e.g. `openssl rand -base64 48`). Unset, a new key is made at each start, so quizzes running during a redeploy aren't ranked. |
| `QUIZVERSE_MCP_ALLOWED_ORIGINS` | Optional. Comma-separated browser origins allowed to call `/mcp` (web-based MCP clients). Desktop and CLI clients send no Origin, and loopback origins are always allowed. |
| `SPRING_PROFILES_ACTIVE` | Set to `prod` in production to use PostgreSQL and Secure cookies. |
| `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD` | PostgreSQL connection (prod profile). Use Railway's Postgres plugin (reference its variables from the app service, e.g. `${{Postgres.PGHOST}}`) or the values from an external host such as Neon or Supabase. |
| `PGSSLMODE` | SSL mode for PostgreSQL. Defaults to `require`, which hosted databases need; set `disable` only for a server without SSL. |

## Deployment

**Status (Dec 2026):** the Railway trial has ended and the deploy step in `.github/workflows/maven.yml` is commented out, so `main` is not deployed automatically. The free hosting plan and the move are in [`docs/ZERO-BUDGET.md`](docs/ZERO-BUDGET.md) (roadmap N28). The notes below describe the Railway setup, which carries over to any Docker host.

Railway builds the `Dockerfile` and deployed every push to `main`; the GitHub workflow builds and tests. `.github/workflows/review-app-deploy.yml` is a manual deploy of any branch and needs a Railway **project** token in the `RAILWAY_TOKEN` secret and the service name in the `RAILWAY_SERVICE` variable.

On the Railway app service, set `SPRING_PROFILES_ACTIVE=prod` and the `PG*` variables for the PostgreSQL database (currently a free Aiven service; Aiven's ports aren't 5432, so copy `PGPORT` too). Flyway creates or updates the tables on start.

### Google sign-in setup

1. In [Google Cloud Console](https://console.cloud.google.com/), create a project, then **Google Auth Platform** (APIs & Services → OAuth consent screen): app name QuizVerse, your support email, audience **External**. Scopes: the default `openid`, `email` and `profile` are all it uses.
2. **Clients → Create client → Web application.** Under **Authorized JavaScript origins** add `https://thequizverse.up.railway.app` (and `http://localhost:8080` for local testing). No redirect URI is needed: the button uses a popup and posts the ID token to `/api/auth/google`.
3. Copy the client id into `GOOGLE_CLIENT_ID` on the Railway service (and as `GOOGLE_CLIENT_ID=...` in `.env` for local runs).
4. While the consent screen is in **Testing**, only test users you add can sign in. **Publish** it for everyone; for the basic scopes this doesn't need Google's verification.

### Email setup

1. Sign up at [Resend](https://resend.com), add your domain under **Domains** and create the DNS records it shows (SPF, DKIM, and ideally a DMARC record). Wait for it to show **Verified**.
2. Create an API key with **Sending access** only, and set `RESEND_API_KEY`, `MAIL_FROM` and `QUIZVERSE_PUBLIC_URL` on the Railway service.
3. Try "Forgot password?" with your own account. Without a verified domain, Resend only delivers to your own address.

### Backups

Aiven's free plan lists backups as included but doesn't say how long they're kept or offer point-in-time recovery, and it powers off a service that has no activity for a while (it emails first; power it back on in the console). Free and Developer plans are capped at 20 connections. So keep your own copies with `pg_dump`, which needs the PostgreSQL client tools (`brew install libpq`, then use `$(brew --prefix libpq)/bin/pg_dump`, or `brew install postgresql@17`). Use a client version at least as new as the server's:

```bash
# The Service URI is on the service's Overview page in the Aiven console. Keep it out of shell history and the repo.
read -rs AIVEN_URI    # paste postgres://avnadmin:...@...aivencloud.com:PORT/defaultdb?sslmode=require
pg_dump "$AIVEN_URI" --format=custom --no-owner --file "quizverse-$(date +%F).dump"
```

Store the dump outside the repo (`*.dump` is git-ignored as well). To restore into an empty database, for example a new Aiven service:

```bash
pg_restore --dbname "$NEW_URI" --no-owner --clean --if-exists quizverse-2026-10-23.dump
```

`flyway_schema_history` is in the dump, so the app starts against a restored database without re-running migrations. Take a dump before any migration you add and every week or so; it's small (accounts, attempts and answers).

## License

See [LICENSE](LICENSE).
