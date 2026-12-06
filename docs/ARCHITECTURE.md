# QuizVerse Architecture

How the app is put together, from the browser to the database. The diagrams render on GitHub (Mermaid).

**Keeping this up to date:** everything between `BEGIN GENERATED` and `END GENERATED` markers is built from the code by `scripts/build_architecture.py`:

| Section | Built from |
|---|---|
| Backend components | controllers' and helpers' constructor parameters, repositories' entity types |
| Endpoints | `@*Mapping` annotations and their javadoc, access from the rules in `SecurityConfig` |
| Database schema | the Flyway migrations, replayed in order |
| JPA entities | `model/*.java` fields and `@ManyToOne` / `@OneToOne` relations |
| Frontend | each page's `<script>` tags and each module's imports and `fetch` calls |
| Configuration | `${ENV_VAR}` references in `application*.properties` |
| Build and deploy | `.github/workflows/*.yml` |
| Question content | `static/data/index.json` and the quiz files |

It updates three ways:

1. **Every commit (automatic).** Run `git config core.hooksPath .githooks` once per clone. The pre-commit hook regenerates the docs from the staged files whenever a commit touches anything above, and adds them to the commit.
2. **CI (safety net).** `build_architecture.py --check` fails the build if the docs don't match the code, so a commit made without the hook can't merge.
3. **By hand:** `python3 -I scripts/build_architecture.py`.

Edit only the text outside the markers; it explains what the code can't show. The README's schema diagram is generated the same way.

## The big picture

```mermaid
flowchart LR
    user(["Phone or desktop browser"])
    sw["Service worker (sw.js)<br/>offline cache"]
    subgraph railway["Railway (Docker container)"]
        boot["Spring Boot 3 app<br/>static files + JSON API"]
        keys[("answer-keys.json<br/>on the classpath, never served")]
        boot --- keys
    end
    pg[("PostgreSQL<br/>Aiven")]
    google(["Google Identity Services"])
    resend(["Resend<br/>email API"])
    ai(["AI assistants<br/>(MCP clients)"])
    user --> sw --> boot
    ai -->|"POST /mcp, optional<br/>Bearer personal token"| boot
    boot -->|JDBC, Flyway on start| pg
    user -.->|sign-in popup| google
    boot -.->|ID token check| google
    boot -.->|password reset, reminders| resend
```

- **One deployable.** The Spring Boot jar serves the static site (`src/main/resources/static`) and the `/api` JSON endpoints. It's built from the `Dockerfile`. Railway deployed it from `main`; that deploy step is currently off while hosting moves to a free plan (see [`ZERO-BUDGET.md`](ZERO-BUDGET.md), roadmap N28).
- **Questions are static JSON; timed papers are scored by the server.** `quiz.js` loads quiz files and runs the timer in the browser. Practice sets carry their answers, so they are scored in the browser and work offline. Timed exam quizzes and full mocks are published **without** answers: the server hands out a signed start token, scores the submission from `answer-keys.json`, returns the key and explanations for the review, and signs a receipt if it came in on time. An attempt saved with a receipt is *verified*, and only verified attempts are ranked (leaderboards, percentile standing, contests).
- **AI assistants (MCP).** `/mcp` is a stateless Model Context Protocol server (JSON-RPC over HTTP) in the same app. Public tools read the exam index and practice pools; personal and admin tools call the existing controllers as the owner of a personal access token (`mcp_token`, created on the profile page, scoped `read`/`write`/`admin`). It never reads `answer-keys.json` and nothing saved through it is ranked. Details: [`MCP_INTEGRATION.md`](MCP_INTEGRATION.md).
- **Live contests and challenges** are server-side too: a contest paper is served with questions and options shuffled per person, and a challenge link replays one attempt's quiz for friends.
- **Accounts and history live in the database.** Spring Security keeps the login in a server-side session (30-day cookie); CSRF uses the `XSRF-TOKEN` cookie echoed in a header by `api.js`.
- **Offline.** The service worker caches pages and every quiz file opened once. A result finished offline is queued in the browser (`pending.js`) and saved when the device is back online.
- **One instance.** Sessions are in memory, so the app must run as a single instance (see the roadmap before scaling out).

## Backend components

Controllers handle HTTP and validation, repositories (Spring Data JPA) talk to the database, and a few helpers sit in `security/` and `service/`. There is no separate service layer: controllers call repositories directly, each request in one transaction.

<!-- BEGIN GENERATED: components -->
```mermaid
flowchart LR
    browser(["Browser: static pages + JS modules"])
    filter["Spring Security filter chain<br/>(session cookie, CSRF, access rules)"]
    browser -->|JSON /api/*| filter
    subgraph controllers["Controllers"]
        AttemptController
        AuthController
        BookmarkController
        ChallengeController
        ContestController
        EmailPreferencesController
        GoogleAuthController
        LeaderboardController
        PasswordResetController
        ProfileController
        QuestionEditController
        QuizController
        ReportController
        StatsController
        StatusController
        StreakController
        McpController
        McpTokenController
    end
    subgraph services["Security and services"]
        AppUserDetailsService
        GoogleTokenVerifier
        McpPrompts
        McpResources
        McpTokenService
        McpTools
        QuizCatalog
        QuizTimer
        RateLimiter
        SessionSignIn
        SessionTracker
        StorageMode
        Streaks
    end
    subgraph repositories["Spring Data repositories"]
        AttemptAnswerRepository
        BookmarkRepository
        ChallengeRepository
        ContestEntryRepository
        ContestRepository
        McpTokenRepository
        PasswordResetTokenRepository
        QuestionEditRepository
        QuestionReportRepository
        QuizAttemptRepository
        UserRepository
    end
    db[("Database<br/>H2 locally, PostgreSQL in prod")]
    filter --> controllers
    AttemptController --> QuizAttemptRepository
    AttemptController --> AttemptAnswerRepository
    AttemptController --> UserRepository
    AttemptController --> ChallengeRepository
    AttemptController --> QuizCatalog
    AttemptController --> QuizTimer
    AuthController --> UserRepository
    AuthController --> AppUserDetailsService
    AuthController --> SessionSignIn
    BookmarkController --> BookmarkRepository
    BookmarkController --> UserRepository
    ChallengeController --> ChallengeRepository
    ChallengeController --> QuizAttemptRepository
    ChallengeController --> UserRepository
    ContestController --> ContestRepository
    ContestController --> ContestEntryRepository
    ContestController --> UserRepository
    ContestController --> QuizCatalog
    EmailPreferencesController --> UserRepository
    EmailPreferencesController --> AppUserDetailsService
    GoogleAuthController --> GoogleTokenVerifier
    GoogleAuthController --> UserRepository
    GoogleAuthController --> AppUserDetailsService
    GoogleAuthController --> SessionSignIn
    LeaderboardController --> QuizAttemptRepository
    LeaderboardController --> UserRepository
    LeaderboardController --> QuizCatalog
    LeaderboardController --> AppUserDetailsService
    LeaderboardController --> Streaks
    PasswordResetController --> UserRepository
    PasswordResetController --> PasswordResetTokenRepository
    PasswordResetController --> SessionTracker
    PasswordResetController --> RateLimiter
    PasswordResetController --> StorageMode
    ProfileController --> UserRepository
    ProfileController --> AppUserDetailsService
    ProfileController --> SessionTracker
    QuestionEditController --> QuestionEditRepository
    QuizController --> QuizCatalog
    QuizController --> QuizTimer
    QuizController --> RateLimiter
    ReportController --> QuestionReportRepository
    ReportController --> UserRepository
    StatsController --> AttemptAnswerRepository
    StatsController --> UserRepository
    StatsController --> Streaks
    StatusController --> StorageMode
    StatusController --> GoogleTokenVerifier
    StreakController --> QuizAttemptRepository
    StreakController --> UserRepository
    StreakController --> Streaks
    McpController --> McpTools
    McpController --> McpResources
    McpController --> McpPrompts
    McpController --> McpTokenService
    McpController --> RateLimiter
    McpTokenController --> McpTokenRepository
    McpTokenController --> McpTokenService
    McpTokenController --> UserRepository
    McpTokenController --> AppUserDetailsService
    McpTokenController --> RateLimiter
    AppUserDetailsService --> UserRepository
    SessionSignIn --> SessionTracker
    AttemptAnswerRepository -->|attempt_answer| db
    BookmarkRepository -->|bookmark| db
    ChallengeRepository -->|challenge| db
    ContestEntryRepository -->|contest_entry| db
    ContestRepository -->|contest| db
    McpTokenRepository -->|mcp_token| db
    PasswordResetTokenRepository -->|password_reset_token| db
    QuestionEditRepository -->|question_edit| db
    QuestionReportRepository -->|question_report| db
    QuizAttemptRepository -->|quiz_attempt| db
    UserRepository -->|app_user| db
    google(["Google JWKS keys"])
    GoogleTokenVerifier -.->|verify ID token| google
```
<!-- END GENERATED: components -->

### Endpoints and who can call them

"Access" comes from the rules in `SecurityConfig`: *public* needs nothing, *login* needs a session, *role ADMIN* needs a username listed in `QUIZVERSE_ADMIN_USERNAMES`. Every request that changes data also needs the CSRF header.

<!-- BEGIN GENERATED: endpoints -->
| Method | Path | Access | Controller | What it does |
|---|---|---|---|---|
| POST | `/api/admin/contests` | role ADMIN | ContestController |  |
| GET | `/api/admin/contests/quizzes` | role ADMIN | ContestController |  |
| DELETE | `/api/admin/contests/{id}` | role ADMIN | ContestController |  |
| GET | `/api/admin/question-edits` | role ADMIN | QuestionEditController |  |
| GET | `/api/admin/question-edits/export` | role ADMIN | QuestionEditController | All edits as scripts/question_edits.json: {"&lt;question id&gt;": {field: value, ...}}, sorted by id. |
| PUT | `/api/admin/question-edits/{questionId}` | role ADMIN | QuestionEditController |  |
| DELETE | `/api/admin/question-edits/{questionId}` | role ADMIN | QuestionEditController |  |
| GET | `/api/admin/reports` | role ADMIN | ReportController |  |
| POST | `/api/admin/reports/{id}/resolve` | role ADMIN | ReportController |  |
| GET | `/api/attempts` | login | AttemptController | Newest first. |
| POST | `/api/attempts` | login | AttemptController |  |
| GET | `/api/attempts/best` | login | AttemptController |  |
| GET | `/api/auth/csrf` | public | AuthController | Hands out the CSRF token; also sets the XSRF-TOKEN cookie if the page has none yet. |
| POST | `/api/auth/google` | public | GoogleAuthController |  |
| POST | `/api/auth/login` | public | AuthController |  |
| POST | `/api/auth/logout` | public | AuthController |  |
| POST | `/api/auth/password-reset` | public | PasswordResetController |  |
| POST | `/api/auth/password-reset/confirm` | public | PasswordResetController |  |
| POST | `/api/auth/register` | public | AuthController |  |
| POST | `/api/challenges/from-attempt/{attemptId}` | login | ChallengeController | Creates the challenge for one of your attempts, or returns the existing one (one code per attempt). |
| GET | `/api/challenges/{code}` | public | ChallengeController | Public, so a link opened by someone logged out still shows what they're being challenged to. |
| GET | `/api/contests` | public | ContestController | Live first, then upcoming, then those finished in the last 30 days. |
| GET | `/api/contests/{id}` | public | ContestController |  |
| GET | `/api/contests/{id}/paper` | login | ContestController |  |
| POST | `/api/contests/{id}/register` | login | ContestController | Open until the contest ends: joining late still means the deadline is the contest's end. |
| GET | `/api/contests/{id}/results` | public | ContestController | After the contest (plus grace): ranks, percentiles, and the answer key per question. |
| POST | `/api/contests/{id}/submit` | login | ContestController | Answers in the order the paper showed them (shuffled questions and options). |
| POST | `/api/email/unsubscribe` | public | EmailPreferencesController | Turns off every QuizVerse email. |
| GET | `/api/leaderboards/quiz` | public | LeaderboardController |  |
| GET | `/api/leaderboards/standing` | public | LeaderboardController |  |
| GET | `/api/leaderboards/weekly` | public | LeaderboardController |  |
| GET | `/api/me` | login | AuthController | The logged-in user, or 401 (the frontend uses this to decide what to show). |
| PUT | `/api/me` | login | ProfileController |  |
| DELETE | `/api/me` | login | ProfileController | Removes the user and, through ON DELETE CASCADE, their attempts, answers, bookmarks, reports and challenges. |
| GET | `/api/me/bookmarks` | login | BookmarkController | Newest first. |
| PUT | `/api/me/bookmarks/{questionId}` | login | BookmarkController |  |
| DELETE | `/api/me/bookmarks/{questionId}` | login | BookmarkController |  |
| PUT | `/api/me/email-preferences` | login | EmailPreferencesController |  |
| PUT | `/api/me/goal` | login | StreakController |  |
| POST | `/api/me/google` | login | GoogleAuthController | Connects a Google account to the logged-in user, so they can sign in with either. |
| DELETE | `/api/me/google` | login | GoogleAuthController | Disconnects Google. |
| PUT | `/api/me/leaderboard` | login | LeaderboardController |  |
| GET | `/api/me/mcp-tokens` | login | McpTokenController | Newest first; secrets are never returned. |
| POST | `/api/me/mcp-tokens` | login | McpTokenController | "admin" is refused unless the user is an admin; "write" and "admin" include "read". |
| DELETE | `/api/me/mcp-tokens/{id}` | login | McpTokenController | Revoking deletes the token; assistants using it stop working at once. |
| GET | `/api/me/mistakes` | login | StatsController | Questions last answered wrong or skipped, newest first. |
| POST | `/api/me/password` | login | ProfileController | Keeps this session logged in and logs out every other one, e.g. a phone someone else has. |
| GET | `/api/me/review` | login | StatsController | Questions due for review today (IST), most overdue first (roadmap N1). |
| GET | `/api/me/streak` | login | StreakController |  |
| GET | `/api/me/topics` | login | StatsController |  |
| POST | `/api/quiz/start` | public | QuizController |  |
| POST | `/api/quiz/submit` | public | QuizController |  |
| POST | `/api/reports` | login | ReportController | A second report of the same question by the same user, while the first is open, is a no-op. |
| GET | `/api/status` | public | StatusController |  |
| GET | `/mcp` | public | McpController | No server-to-client stream is offered; clients fall back to POST only. |
| POST | `/mcp` | public | McpController | One JSON-RPC message: a request gets a JSON response; a notification or a client response gets 202. |
| DELETE | `/mcp` | public | McpController | There are no sessions to end. |
<!-- END GENERATED: endpoints -->

## Database schema

Flyway owns the schema (`src/main/resources/db/migration`) and Hibernate only validates it. Migrations must run on both H2 (local and tests) and PostgreSQL. Never edit one that has run; add `V<n>__name.sql`.

Questions are not in the database. `question_id` columns hold the question's content hash (`q` + 11 hex), which points into the static JSON. `attempt_answer` copies the subject and topic so stats keep working after a question is removed.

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

<!-- BEGIN GENERATED: schema-notes -->
Built from 12 migrations (V1__accounts_and_attempts.sql … V12__mcp_tokens.sql).

| Table | Unique together | Indexes |
|---|---|---|
| `app_user` | - | - |
| `quiz_attempt` | - | `idx_attempt_user` (user_id, completed_at); `idx_attempt_challenge` (challenge_id); `idx_attempt_board` (verified, exam_id, stage_id, section_id, level_id, quiz_index); `idx_attempt_verified_time` (verified, completed_at) |
| `attempt_answer` | - | `idx_answer_attempt` (attempt_id); `idx_answer_question` (question_id) |
| `bookmark` | (user_id, question_id) | - |
| `question_report` | - | `idx_report_open` (resolved, created_at) |
| `challenge` | - | - |
| `password_reset_token` | - | `idx_reset_token_user` (user_id) |
| `contest` | - | `idx_contest_start` (starts_at) |
| `contest_entry` | (contest_id, user_id) | `idx_contest_entry_rank` (contest_id, score) |
| `question_edit` | - | - |
| `mcp_token` | - | `idx_mcp_token_user` (user_id) |
<!-- END GENERATED: schema-notes -->

### JPA entities

The same tables as Hibernate sees them. Relations are navigable only in the direction drawn (there are no collection fields), and deletes cascade in the database, not through JPA.

<!-- BEGIN GENERATED: entities -->
```mermaid
classDiagram
    direction LR
    class AttemptAnswer {
        <<table attempt_answer>>
        Long id
        String questionId
        String subject
        String topic
        Integer chosen
        boolean correct
        int seconds
    }
    class Bookmark {
        <<table bookmark>>
        Long id
        String questionId
        Instant createdAt
    }
    class Challenge {
        <<table challenge>>
        Long id
        String code
        Instant createdAt
    }
    class Contest {
        <<table contest>>
        Long id
        String title
        String quizKey
        Instant startsAt
        int minutes
        Instant createdAt
    }
    class ContestEntry {
        <<table contest_entry>>
        Long id
        Instant registeredAt
        Instant startedAt
        Instant submittedAt
        String chosen
        Double score
        Integer correct
        Integer wrong
        Integer skipped
        Integer secondsUsed
    }
    class McpToken {
        <<table mcp_token>>
        Long id
        String name
        String tokenHash
        String scopes
        Instant createdAt
        Instant expiresAt
        Instant lastUsedAt
    }
    class PasswordResetToken {
        <<table password_reset_token>>
        Long id
        String tokenHash
        Instant expiresAt
        boolean used
        Instant createdAt
    }
    class QuestionEdit {
        <<table question_edit>>
        Long id
        String questionId
        String question
        String options
        Integer answer
        String explanation
        boolean hidden
        String note
        String editedBy
        Instant updatedAt
    }
    class QuestionReport {
        <<table question_report>>
        Long id
        String questionId
        String reason
        String note
        boolean resolved
        Instant createdAt
    }
    class QuizAttempt {
        <<table quiz_attempt>>
        Long id
        String kind
        String examId
        String stageId
        String sectionId
        String levelId
        int quizIndex
        String quizTitle
        double score
        double maxMarks
        int correct
        int wrong
        int skipped
        boolean timed
        int timeUsedSeconds
        Instant completedAt
        boolean verified
        String receiptHash
    }
    class User {
        <<table app_user>>
        Long id
        String username
        String email
        String displayName
        String passwordHash
        String googleSubject
        Instant createdAt
        int dailyGoal
        boolean emailReminders
        boolean emailWeekly
        String emailToken
        Instant lastReminderAt
        Instant lastWeeklyAt
        boolean leaderboardHidden
    }
    AttemptAnswer "*" --> "1" QuizAttempt : attempt
    Bookmark "*" --> "1" User : user
    Challenge "1" --> "1" QuizAttempt : attempt
    ContestEntry "*" --> "1" Contest : contest
    ContestEntry "*" --> "1" User : user
    McpToken "*" --> "1" User : user
    PasswordResetToken "*" --> "1" User : user
    QuestionReport "*" --> "1" User : user
    QuizAttempt "*" --> "1" User : user
    QuizAttempt "*" --> "0..1" Challenge : challenge
```
<!-- END GENERATED: entities -->

### What a quiz attempt row means

`quiz_attempt.kind` says what was taken, and decides how the other key columns are used:

| kind | exam_id | stage_id | section_id | level_id / quiz_index |
|---|---|---|---|---|
| `exam` | exam (e.g. `ibps-clerk`, `tech`) | stage | section (`java`, `dsa`, …) | level and quiz number |
| `mock` | exam | stage | `mock` | level and mock number |
| `daily` | `daily` | `practice` | the IST date `yyyy-mm-dd` | `practice` / 0 |
| `tech-daily` | `tech-daily` | `practice` | the IST date `yyyy-mm-dd` | `practice` / 0 |
| `revise`, `bookmarks`, `custom` | the kind | `practice` | `practice` | `practice` / 0 |

Practice saved by an AI assistant through MCP (`save_practice_attempt`) is a `custom` attempt titled "AI assistant practice…", never verified, so it never appears on leaderboards.

## Frontend

Plain HTML pages, each loading one or two ES modules. `api.js` wraps `fetch` for the JSON API (CSRF header, 401 handling); `questions.js` reads the static question data and picks the daily sets; `figures.js` draws the grid figures of non-verbal questions (SSB OIR) from their text form; `strategy.js` builds the attempt-strategy report after a timed quiz. `theme.js` (light/dark) is on every page and left out of the chart. **Escaping:** every module that builds HTML strings escapes dynamic text with its `escapeHtml`/`escapeText` helper, which escapes `& < > " '` so it's safe in element text and attribute values; figures go through `figures.js`'s fixed grammar. **Stored state is untrusted:** quiz progress restored from `localStorage` (`cleanProgress` in `quiz.js`) and the retry list in `sessionStorage` are validated and coerced before use.

<!-- BEGIN GENERATED: frontend -->
```mermaid
flowchart LR
    subgraph pages["Pages"]
        page_challenge["challenge.html"]
        page_contests["contests.html"]
        page_exam["exam.html"]
        page_forgot-password["forgot-password.html"]
        page_history["history.html"]
        page_index["index.html"]
        page_leaderboard["leaderboard.html"]
        page_login["login.html"]
        page_practice["practice.html"]
        page_profile["profile.html"]
        page_quiz["quiz.html"]
        page_register["register.html"]
        page_reports["reports.html"]
        page_reset-password["reset-password.html"]
        page_unsubscribe["unsubscribe.html"]
    end
    subgraph modules["JS modules"]
        js_account["account.js"]
        js_api["api.js"]
        js_auth["auth.js"]
        js_challenge["challenge.js"]
        js_contests["contests.js"]
        js_exam["exam.js"]
        js_figures["figures.js"]
        js_google["google.js"]
        js_history["history.js"]
        js_home["home.js"]
        js_leaderboard["leaderboard.js"]
        js_password-reset["password-reset.js"]
        js_pending["pending.js"]
        js_practice["practice.js"]
        js_profile["profile.js"]
        js_questions["questions.js"]
        js_quiz["quiz.js"]
        js_reports["reports.js"]
        js_share["share.js"]
        js_strategy["strategy.js"]
        js_unsubscribe["unsubscribe.js"]
    end
    data[("static/data/*.json<br/>question bank")]
    apiserver(["/api/* (Spring Boot)"])
    page_challenge --> js_account
    page_challenge --> js_challenge
    page_contests --> js_account
    page_contests --> js_contests
    page_exam --> js_exam
    page_exam --> js_account
    page_forgot-password --> js_account
    page_history --> js_account
    page_history --> js_history
    page_index --> js_home
    page_index --> js_account
    page_leaderboard --> js_account
    page_leaderboard --> js_leaderboard
    page_login --> js_account
    page_login --> js_auth
    page_practice --> js_account
    page_practice --> js_practice
    page_profile --> js_account
    page_profile --> js_profile
    page_quiz --> js_account
    page_quiz --> js_quiz
    page_register --> js_account
    page_register --> js_auth
    page_reports --> js_account
    page_reports --> js_reports
    page_reset-password --> js_account
    page_unsubscribe --> js_account
    page_unsubscribe --> js_unsubscribe
    js_account --> js_api
    js_account --> js_pending
    js_api -.-> apiserver
    js_auth --> js_api
    js_auth --> js_google
    js_auth --> js_pending
    js_challenge --> js_api
    js_contests --> js_api
    js_contests --> js_figures
    js_contests --> js_questions
    js_exam --> js_api
    js_exam -.-> data
    js_google --> js_api
    js_history --> js_api
    js_history --> js_pending
    js_history --> js_questions
    js_home --> js_api
    js_home --> js_questions
    js_home -.-> data
    js_leaderboard --> js_api
    js_password-reset --> js_api
    js_practice --> js_questions
    js_profile --> js_api
    js_profile --> js_google
    js_questions -.-> data
    js_quiz --> js_api
    js_quiz --> js_figures
    js_quiz --> js_pending
    js_quiz --> js_questions
    js_quiz --> js_share
    js_quiz --> js_strategy
    js_quiz -.-> data
    js_reports --> js_api
    js_reports --> js_figures
    js_reports --> js_questions
    js_unsubscribe --> js_api
```
<!-- END GENERATED: frontend -->

## Request flows

Two flows that touch most of the stack.

**Finishing a timed exam quiz or mock** (the server scores it; practice sets skip the first two steps and are scored in the browser):

```mermaid
sequenceDiagram
    participant P as quiz.js
    participant Q as QuizController
    participant L as localStorage / pending.js
    participant S as Spring Security
    participant A as AttemptController
    participant DB as Database
    P->>Q: POST /api/quiz/start {quiz, extraTime}
    Q-->>P: signed start token (server clock)
    P->>Q: POST /api/quiz/submit {quiz, startToken, chosen}
    Q->>Q: score from answer-keys.json, apply the exam's negative marking
    Q-->>P: score, answer key, explanations, receipt if on time (none with extra time)
    alt logged in and online
        P->>S: POST /api/attempts + X-XSRF-TOKEN
        S->>S: check session cookie and CSRF token
        S->>A: AttemptRequest (validated)
        A->>A: rescore from the key, a valid, unused receipt marks it verified
        A->>DB: insert quiz_attempt, attempt_answer rows
        A-->>P: 201 AttemptResponse (id for "Challenge a friend")
    else offline
        P->>L: queue result, account.js saves it when back online
    else logged out
        P->>L: keep result for this tab, saved after log in or sign up
    end
```

**Signing in with Google:**

```mermaid
sequenceDiagram
    participant B as login.html (google.js)
    participant G as Google Identity Services
    participant C as GoogleAuthController
    participant V as GoogleTokenVerifier
    participant DB as Database
    B->>G: popup, user picks account
    G-->>B: ID token (JWT)
    B->>C: POST /api/auth/google {credential}
    C->>V: verify signature (Google JWKS), iss, aud, exp
    C->>DB: find app_user by google_subject
    alt not found and email unused
        C->>DB: create user (no password)
    else email belongs to another account
        C-->>B: 409, log in with password and connect Google on the profile page
    end
    C-->>B: session cookie (SessionSignIn), user JSON
```

## MCP server (AI assistants)

`/mcp` is a [Model Context Protocol](https://modelcontextprotocol.io) server in the same Spring Boot app. AI assistants such as Claude Code, Claude Desktop and MCP Inspector call it with JSON-RPC 2.0 over HTTP (the Streamable HTTP transport, protocol versions 2025-11-25, 2025-06-18 and 2025-03-26).

- **Callers and access:** anonymous callers get the public tools. A **personal access token** created on the profile page adds the caller's own tools by scope (`read`, `write`, `admin`).
- **Answer keys:** it never reads `answer-keys.json`.
- **Ranking:** nothing saved through it is ranked.

For users, the tools and how to connect are in [`MCP_INTEGRATION.md`](MCP_INTEGRATION.md). This section shows how it works.

### Where it sits

```mermaid
flowchart LR
    subgraph clients["MCP clients (user's machine or hosted)"]
        cc(["Claude Code / Desktop"])
        insp(["MCP Inspector"])
    end
    browser(["Browser: profile page"])
    subgraph app["Spring Boot app (one instance)"]
        direction TB
        sec["Security filter chain<br/>/mcp: CSRF exempt, cookies ignored"]
        mcpc["McpController<br/>JSON-RPC dispatch"]
        auth["McpTokenService<br/>token → user + scopes"]
        tools["McpTools (31 tools)<br/>McpResources · McpPrompts"]
        pd["PracticeData<br/>index, topics, pools,<br/>search index, live contests"]
        ctrls["Existing controllers<br/>Attempt · Stats · Streak · Bookmark · Leaderboard<br/>Contest · Challenge · Report · QuestionEdit · Auth"]
        tokc["McpTokenController<br/>/api/me/mcp-tokens"]
        rl["RateLimiter (in memory)"]
    end
    db[("PostgreSQL / H2<br/>mcp_token, attempts, …")]
    files[("Classpath: static/data/*.json")]
    keys[("answer-keys.json")]
    cc -->|"POST /mcp + Bearer qvm_… (optional)"| sec
    insp -->|"POST /mcp (Origin: localhost)"| sec
    browser -->|"session cookie + CSRF"| tokc
    sec --> mcpc
    mcpc --> auth
    mcpc --> rl
    mcpc --> tools
    tools --> pd --> files
    tools -->|"as the token's owner"| ctrls --> db
    auth --> db
    tokc --> db
    keys -. "never read by MCP" .- tools
```

### Handling one request

Every `POST /mcp` goes through the same steps in `McpController.post`. The HTTP status and JSON-RPC codes on the right are what clients see.

```mermaid
flowchart TD
    start(["POST /mcp"]) --> origin{"Browser Origin header?"}
    origin -->|"none, loopback or allowed"| ver{"MCP-Protocol-Version<br/>header supported?"}
    origin -->|"other site"| e403["403 · -32600 Origin not allowed"]
    ver -->|"absent or supported"| authz{"Authorization header?"}
    ver -->|"unsupported"| e400v["400 · -32600"]
    authz -->|"none"| anon["Caller = anonymous"]
    authz -->|"Bearer qvm_…"| check{"Token known<br/>and not expired?"}
    check -->|"no"| e401["401 · WWW-Authenticate: Bearer error=invalid_token"]
    check -->|"yes"| user["Caller = token owner + scopes<br/>(admin re-checked against<br/>QUIZVERSE_ADMIN_USERNAMES)"]
    anon --> rate{"Under 120 requests/min<br/>(per token or IP)?"}
    user --> rate
    rate -->|"no"| e429["429 · Retry-After: 60"]
    rate -->|"yes"| parse{"One valid JSON-RPC 2.0 object?"}
    parse -->|"bad JSON"| e400p["400 · -32700 Parse error"]
    parse -->|"batch array or not 2.0"| e400r["400 · -32600"]
    parse -->|"notification or client response"| a202["202 Accepted, no body"]
    parse -->|"request with id"| method{"method"}
    method -->|"initialize, ping"| ok["200 · result"]
    method -->|"tools/list, resources/*, prompts/*"| ok
    method -->|"tools/call"| tool{"Tool exists?"}
    method -->|"unknown"| e601["200 · -32601 Method not found"]
    tool -->|"no"| e602["200 · -32602 Unknown tool"]
    tool -->|"yes"| scope{"Caller has the tool's scope?"}
    scope -->|"no"| isErr1["200 · isError: needs a token with … access"]
    scope -->|"yes"| write{"Write tool and over<br/>30 writes/min?"}
    write -->|"yes"| isErr2["200 · isError: too many changes"]
    write -->|"no"| run["Run the handler"]
    run -->|"success"| okc["200 · content (JSON text)<br/>+ structuredContent"]
    run -->|"ToolError, refusal, not found"| isErr3["200 · isError with the reason"]
    run -->|"unexpected exception"| isErr4["200 · isError: the tool failed (logged)"]
```

Protocol errors use JSON-RPC `error`. Tool failures use a normal result with `isError: true`, as the spec asks, so the assistant can read the reason and recover.

### Workflow 1: connect and discover

The server is **stateless**: `initialize` returns capabilities but no `Mcp-Session-Id`, and later requests don't need it. `GET` (server-sent events) and `DELETE` (end session) answer `405`.

```mermaid
sequenceDiagram
    autonumber
    participant C as MCP client
    participant M as McpController
    participant T as McpTools
    participant R as McpResources
    participant P as McpPrompts
    C->>M: POST initialize {protocolVersion: "2025-11-25", clientInfo}
    M-->>C: 200 {protocolVersion, capabilities: tools/resources/prompts, serverInfo: quizverse 1.0.0, instructions}
    Note over C,M: No Mcp-Session-Id. An unknown version gets the newest supported one.
    C->>M: POST notifications/initialized (no id)
    M-->>C: 202 Accepted
    C->>M: POST tools/list (MCP-Protocol-Version header)
    M->>T: visibleTo(caller)
    T-->>M: tools the caller's scopes allow (11 anonymous, up to 31 with an admin token)
    M-->>C: 200 {tools: [name, title, description, inputSchema, annotations]}
    C->>M: POST resources/list · resources/templates/list · prompts/list
    M->>R: list(caller) · templates()
    M->>P: list(caller)
    M-->>C: 200 lists (personal and admin entries only for matching scopes)
    opt Client tries a server-to-client stream
        C->>M: GET /mcp
        M-->>C: 405 Allow: POST
    end
```

### Workflow 2: create, use and revoke a personal access token

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant B as Profile page (profile.js)
    participant TC as McpTokenController
    participant TS as McpTokenService
    participant DB as mcp_token table
    participant C as MCP client
    participant M as McpController
    U->>B: Name, "allow saving", (admin), expiry → Create token
    B->>TC: POST /api/me/mcp-tokens {name, scopes, days} + session cookie + X-XSRF-TOKEN
    TC->>TC: rate limit 10/hour, admin scope only for admins, at most 10 tokens, "read" always added
    TC->>TS: create(user, name, scopes, days)
    TS->>TS: secret = "qvm_" + 32 random bytes (base64url)
    TS->>DB: insert {user_id, name, sha256(secret), scopes, expires_at}
    TC-->>B: 201 {details, token: secret}
    B-->>U: Token and a ready "claude mcp add … --header Authorization: Bearer …" command (shown once)
    U->>C: Run the command
    C->>M: POST tools/list + Authorization: Bearer qvm_…
    M->>TS: authenticate(secret)
    TS->>DB: find by sha256(secret) (join user)
    TS->>TS: not expired? admin still listed? touch last_used_at (at most every 5 min)
    TS-->>M: McpPrincipal(tokenId, username, scopes, admin)
    M-->>C: 200 tools for those scopes
    U->>B: Revoke
    B->>TC: DELETE /api/me/mcp-tokens/{id}
    TC->>DB: delete (only the owner's token)
    C->>M: POST tools/call + same token
    M->>TS: authenticate(secret)
    TS-->>M: empty
    M-->>C: 401 WWW-Authenticate: Bearer error="invalid_token"
```

### Workflow 3: a personal tool reuses the existing API

Personal and admin tools don't reimplement anything. They validate their input, then call the same controller method the website uses, with the token's owner as the `Principal`.

```mermaid
sequenceDiagram
    autonumber
    participant C as MCP client
    participant M as McpController
    participant T as McpTools (get_due_reviews)
    participant S as StatsController
    participant RS as ReviewSchedule
    participant DB as attempt_answer
    participant PD as PracticeData
    C->>M: tools/call get_due_reviews {limit: 10} + Bearer (read)
    M->>M: caller.has("read")? yes
    M->>T: handler(args, caller)
    T->>S: review(caller.principal())
    S->>DB: answer history of this user
    S->>RS: next review dates
    S-->>T: [Review(questionId, subject, topic, dueOn, streak)]
    loop each due question
        T->>PD: question(id) via question-topics.json → topic pool (cached)
        PD-->>T: question text and options (answer dropped)
    end
    T-->>M: {total, items: [review + question]}
    M-->>C: 200 {content: [{type: text, text: JSON}], structuredContent, isError: false}
```

### Workflow 4: a practice session in chat

The assistant asks questions without seeing the answers, checks each reply on the server, and can save the set as **unranked practice**. During a live contest, that contest's questions are left out and their answers are withheld.

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant C as Assistant (MCP client)
    participant T as McpTools
    participant PD as PracticeData
    participant CR as ContestRepository + QuizCatalog
    participant AC as AttemptController
    U->>C: "Quiz me on 5 medium syllogisms"
    C->>T: get_practice_questions {subject: reasoning, topic: syllogism, level: medium, count: 5}
    T->>CR: liveContestQuestions() (contests running now → their question ids)
    T->>PD: pool(reasoning, syllogism)
    T-->>C: 5 questions (id, text, lettered options, needsReview) without answers, plus figure notes for SSB grids
    loop one question at a time
        C->>U: Question and options
        U->>C: "B"
        C->>T: check_practice_answer {questionId, choice: 1}
        T->>CR: in a live contest?
        alt question is in a live contest
            T-->>C: isError "answer shown after the contest ends"
        else
            T->>PD: question(id)
            T-->>C: {correct, yourChoice, correctChoice, explanation, needsReview}
            C->>U: Right or wrong, and why (says if it's a Draft)
        end
    end
    opt token has "write"
        C->>T: save_practice_attempt {title, answers: [{questionId, choice, seconds}]}
        T->>PD: mark each answer from the bank (the client's view of correctness isn't trusted)
        T->>T: validate AttemptRequest (Bean Validation)
        T->>AC: save(kind "custom", stage/section/level "practice", no receipt)
        AC-->>T: attempt (verified = false, so never ranked)
        T-->>C: {attempt, results}
        Note over AC: History, topic stats and the review queue now include these answers.
    end
```

### Workflow 5: admin review of a Draft question

The admin tools close the content-review loop with an assistant's help. Corrections are saved as **edits**, so the question keeps its id, and they reach the banks only through the normal build and git review.

```mermaid
sequenceDiagram
    autonumber
    actor A as Admin
    participant C as Assistant
    participant T as McpTools
    participant PD as PracticeData
    participant QE as QuestionEditController
    participant RC as ReportController
    participant DB as question_edit / question_report
    participant B as Build (build_exams.py)
    A->>C: "Check 5 draft banking questions"
    C->>T: list_draft_questions {subject: banking, limit: 5} (admin token)
    T->>T: caller.admin? (admin scope and still in QUIZVERSE_ADMIN_USERNAMES)
    T->>PD: searchIndex() filtered to needsReview
    T-->>C: 5 drafts
    C->>T: get_question_full {questionId}
    T-->>C: question, options, answer, explanation
    C->>A: "The answer says 2019, the event was 2020. Fix?"
    A->>C: "Yes"
    C->>T: propose_question_edit {questionId, explanation, note}
    T->>T: validate EditRequest
    T->>QE: save(questionId, edit, admin principal)
    QE->>DB: upsert question_edit (edited_by = admin)
    T-->>C: saved edit (logged: tool, admin, question id)
    opt a user had reported it
        C->>T: list_open_reports, then resolve_report {reportId}
        T->>RC: resolve(id)
        RC->>DB: mark resolved
    end
    Note over QE,B: Later, the admin exports question_edits.json and runs the build. The edit is applied under the same id, and git review shows the change.
```

### Workflow 6: resources and prompts

```mermaid
sequenceDiagram
    autonumber
    participant C as MCP client
    participant M as McpController
    participant R as McpResources
    participant P as McpPrompts
    participant PD as PracticeData
    C->>M: resources/read {uri: "quizverse://exams/rbi-grade-a"}
    M->>R: read(uri, caller)
    R->>PD: exam("rbi-grade-a")
    R-->>M: {uri, mimeType: application/json, text} (quiz file lists replaced by counts)
    M-->>C: 200 {contents: [...]}
    C->>M: resources/read {uri: "quizverse://topics/quant/time-work"}
    R->>PD: pool(quant, time-work)
    R-->>C: up to 100 questions without answers
    C->>M: resources/read {uri: "quizverse://nope"}
    M-->>C: 200 error -32002 Resource not found
    C->>M: prompts/get {name: "revision-plan", arguments: {exam, examDate}}
    M->>P: get(name, args, caller) (read scope needed)
    P-->>C: {messages: [{role: user, text: "1. get_exam_pattern 2. get_topic_strengths … "}]}
    Note over C: The assistant follows the prompt by calling the tools it names.
```

### Token lifecycle

```mermaid
stateDiagram-v2
    [*] --> Active : created on the profile page (hash stored, secret shown once)
    Active --> Active : used (last_used_at updated at most every 5 min)
    Active --> Expired : expires_at reached (30 days, 90 days or 1 year)
    Active --> Revoked : owner revokes it (row deleted)
    Active --> Deleted : account deleted (ON DELETE CASCADE)
    Expired --> [*] : requests get 401
    Revoked --> [*] : requests get 401
    Deleted --> [*]
    state Active {
        [*] --> Scoped
        Scoped : read always, write optional
        Scoped --> AdminEffective : admin scope and user listed as admin
        AdminEffective --> Scoped : user removed from QUIZVERSE_ADMIN_USERNAMES (next call)
    }
```

### Classes

Generated from `src/main/java/com/quizverse/mcp/` and the token entity and repository: public operations, `McpController`'s private request steps, nested types and dependencies. The controllers on the right are the existing API, which tools call instead of duplicating it.

<!-- BEGIN GENERATED: mcp-classes -->
```mermaid
classDiagram
    direction LR
    class McpController {
        <<controller>>
        +post(String, HttpServletRequest) ResponseEntity~?~
        +stream() ResponseEntity~Void~
        +endSession() ResponseEntity~Void~
        -initialize(JsonNode) JsonNode
        -listTools(McpPrincipal) JsonNode
        -callTool(JsonNode, McpPrincipal) JsonNode
        -toolResult(Object, String) JsonNode
        -readResource(JsonNode, McpPrincipal) JsonNode
        -wrap(String, Object) ObjectNode
        -error(JsonNode, int, String) ObjectNode
        -originAllowed(HttpServletRequest) boolean
    }
    class McpPrincipal {
        <<record>>
        +Long tokenId
        +String username
        +Set~String~ scopes
        +boolean admin
        +anonymous() McpPrincipal
        +signedIn() boolean
        +has(String) boolean
        +principal() Principal
    }
    class McpPrompts {
        <<component>>
        +list(McpPrincipal) List~ObjectNode~
        +get(String, JsonNode, McpPrincipal) ObjectNode
    }
    class BadPrompt {
        <<exception>>
    }
    class McpResources {
        <<component>>
        +list(McpPrincipal) List~ObjectNode~
        +templates() List~ObjectNode~
        +read(String, McpPrincipal) ObjectNode
    }
    class NotFound {
        <<exception>>
    }
    class McpTokenController {
        <<controller>>
        +list(Principal) List~TokenView~
        +create(CreateRequest, Principal) ResponseEntity~?~
        +revoke(Long, Principal) ResponseEntity~Void~
    }
    class CreateRequest {
        <<record>>
        +String name
        +List~String~ scopes
        +Integer days
    }
    class TokenView {
        <<record>>
        +Long id
        +String name
        +List~String~ scopes
        +Instant createdAt
        +Instant expiresAt
        +Instant lastUsedAt
    }
    class CreatedView {
        <<record>>
        +TokenView details
        +String token
    }
    class McpTokenService {
        <<service>>
        +create(User, String, Set~String~, int) Created
        +authenticate(String) Optional~McpPrincipal~
    }
    class Created {
        <<record>>
        +McpToken token
        +String secret
    }
    class McpTools {
        <<component>>
        +visibleTo(McpPrincipal) List~Tool~
        +find(String) Tool
    }
    class Tool {
        <<record>>
        +String name
        +String title
        +String description
        +ObjectNode inputSchema
        +boolean readOnly
        +boolean destructive
        +boolean idempotent
        +String scope
        +Handler handler
    }
    class Handler {
        <<interface>>
        +call(JsonNode, McpPrincipal) Object
    }
    class ToolError {
        <<exception>>
    }
    class PracticeData {
        <<component>>
        +index() JsonNode
        +topics() JsonNode
        +exam(String) JsonNode
        +subject(String) JsonNode
        +pool(String, String) List~JsonNode~
        +question(String) JsonNode
        +searchIndex() List~Entry~
        +liveContestQuestions() Set~String~
    }
    class Entry {
        <<record>>
        +String id
        +String subject
        +String topic
        +String level
        +String text
        +boolean draft
    }
    class McpToken {
        <<entity>>
        -Long id
        -String name
        -String tokenHash
        -String scopes
        -Instant createdAt
        -Instant expiresAt
        -Instant lastUsedAt
        +scopeSet() Set~String~
    }
    class McpTokenRepository {
        <<repository>>
        +findByTokenHash(String) Optional~McpToken~
        +findByUserIdOrderByCreatedAtDesc(Long) List~McpToken~
        +countByUserId(Long) long
    }
    McpController --> McpTools
    McpController --> McpResources
    McpController --> McpPrompts
    McpController --> McpTokenService
    McpController --> RateLimiter
    McpPrompts *-- BadPrompt
    McpResources *-- NotFound
    McpResources --> PracticeData
    McpResources --> AuthController
    McpResources --> StreakController
    McpTokenController *-- CreateRequest
    McpTokenController *-- TokenView
    McpTokenController *-- CreatedView
    McpTokenController --> McpTokenRepository
    McpTokenController --> McpTokenService
    McpTokenController --> UserRepository
    McpTokenController --> AppUserDetailsService
    McpTokenController --> RateLimiter
    McpTokenService *-- Created
    McpTokenService --> McpTokenRepository
    McpTokenService --> AppUserDetailsService
    McpTools *-- Tool
    McpTools *-- Handler
    McpTools *-- ToolError
    McpTools --> PracticeData
    McpTools --> AttemptController
    McpTools --> StatsController
    McpTools --> StreakController
    McpTools --> BookmarkController
    McpTools --> LeaderboardController
    McpTools --> ContestController
    McpTools --> ChallengeController
    McpTools --> ReportController
    McpTools --> QuestionEditController
    McpTools --> AuthController
    PracticeData *-- Entry
    PracticeData --> QuizCatalog
    PracticeData --> ContestRepository
    McpToken "*" --> "1" User : user
    McpTokenRepository ..> McpToken : stores
```
<!-- END GENERATED: mcp-classes -->

### Tools, resources and prompts

Generated from `McpTools`, `McpResources` and `McpPrompts`.

<!-- BEGIN GENERATED: mcp-surface -->
**31 tools.** *public* works with no token; *token: read* / *token: write* need a personal access token with that scope; *admin* needs a token with the admin scope **and** a user listed in `QUIZVERSE_ADMIN_USERNAMES` (checked on every call). `tools/list` shows only what the caller may use.

| Tool | Title | Access | Kind | What it does |
|---|---|---|---|---|
| `list_exams` | List exams | public | read-only | Exams on QuizVerse (bank, RBI, APPSC, SSB OIR, practice tracks) with their stages, sections, question counts, marks, timers and negative marking. |
| `get_exam_pattern` | Get an exam's pattern | public | read-only | One exam's full pattern: sections, counts, marks, minutes, negative marking, quizzes and full mocks per level, what isn't covered, and the quiz-key format used by get_leaderboard. |
| `list_practice_topics` | List practice topics | public | read-only | Practice subjects and their topics with question counts per level. |
| `get_practice_questions` | Get practice questions | public | read-only | Practice questions WITHOUT answers, for quizzing the user one at a time. |
| `check_practice_answer` | Check a practice answer | public | read-only | Whether an option is right for a practice question, with the correct option and the explanation. |
| `search_questions` | Search practice questions | public | read-only | Find practice questions whose text contains all the given words (no answers). |
| `get_leaderboard` | Get a leaderboard | public | read-only | The weekly leaderboard, one quiz's leaderboard, or (signed in) the caller's rank and percentile on a quiz. |
| `list_contests` | List contests | public | read-only | Live contests first, then upcoming ones, then those finished in the last 30 days. |
| `get_contest` | Get a contest | public | read-only | One contest's details and timing. |
| `get_contest_results` | Get contest results | public | read-only | Ranks, percentiles and the answer key of a contest, available only after it has ended. |
| `get_challenge` | Get a challenge | public | read-only | What a friend's challenge link is about, and its scoreboard. |
| `get_my_profile` | Get my profile | token: read | read-only | Your QuizVerse account (name, username) and today's streak and goal. |
| `get_my_history` | Get my quiz history | token: read | read-only | Your finished quizzes and mocks, newest first. |
| `get_my_best_scores` | Get my best scores | token: read | read-only | Your best score per exam quiz and mock (key: exam/stage/section/level/number). |
| `get_due_reviews` | Get questions due for review | token: read | read-only | Questions due for spaced-repetition review today (IST), most overdue first, with question text but no answers. |
| `get_my_mistakes` | Get my recent mistakes | token: read | read-only | Questions you last answered wrong or skipped, newest first, with question text but no answers. |
| `get_topic_strengths` | Get my topic strengths | token: read | read-only | Your accuracy by subject and topic, weakest first (topics with at least 3 answers). |
| `get_streak` | Get my streak | token: read | read-only | Your day streak, best streak, today's count and daily goal. |
| `list_bookmarks` | List my bookmarks | token: read | read-only | Your saved questions, newest first, with question text. |
| `add_bookmark` | Bookmark a question | token: write | write | Save a question to your bookmarks. |
| `remove_bookmark` | Remove a bookmark | token: write | write | Remove a question from your bookmarks. |
| `set_daily_goal` | Set my daily goal | token: write | write | Set how many quizzes a day count as meeting your goal (1-10). |
| `save_practice_attempt` | Save a practice set | token: write | write | Record practice questions the user answered in this chat, so their history, topic stats and review queue include them. |
| `report_question` | Report a question | token: write | write | Flag a question that is wrong, has a typo, or is unclear. |
| `list_open_reports` | List open question reports | admin | read-only | Open reports from users, with the question. |
| `resolve_report` | Resolve a report | admin | write | Mark a question report as resolved. |
| `list_draft_questions` | List draft questions | admin | read-only | Questions still marked Draft (needsReview), for review. |
| `get_question_full` | Get a question with its answer | admin | read-only | A practice question with its answer, explanation and Draft flag, for review. |
| `list_question_edits` | List saved question edits | admin | read-only | Corrections saved so far; they are applied to the banks on the next build. |
| `propose_question_edit` | Save a question correction | admin | write | Save a correction to a question (text, options, answer, explanation, or hidden). |
| `discard_question_edit` | Discard a question edit | admin | write, destructive | Delete a saved correction. |

**Resources**

| URI | Title | Access | What it holds |
|---|---|---|---|
| `quizverse://exams` | Exams | public | Every exam with its stages and sections (no answers). |
| `quizverse://topics` | Practice topics | public | Practice subjects and topics with question counts. |
| `quizverse://me/profile` | My profile | token: read | Your account, streak and daily goal. |
| `quizverse://exams/{examId}` | One exam | public | One exam's stages, sections and quiz counts. |
| `quizverse://topics/{subject}/{topic}` | Practice topic | public | Up to . |

**Prompts** (`?` marks an optional argument)

| Prompt | Title | Access | Arguments | What it does |
|---|---|---|---|---|
| `daily-practice` | Daily practice | public | exam? | A short practice session for an exam, asked one question at a time and checked as you go. |
| `explain-question` | Explain a question | public |  | Why the right option is right and the others are wrong. |
| `revision-plan` | Revision plan | token: read | exam | A day-by-day plan to an exam date from your due reviews, mistakes and weak topics (needs a token). |
| `review-draft-question` | Review a draft question | admin |  | Fact-check a Draft question and propose a correction if needed (admins). |
<!-- END GENERATED: mcp-surface -->

### Error reference

| Where | Code | When |
|---|---|---|
| HTTP | `202` | Notification or client response (no body) |
| HTTP | `400` | Parse error (`-32700`), batch or non-2.0 message (`-32600`), unsupported `MCP-Protocol-Version` |
| HTTP | `401` + `WWW-Authenticate: Bearer error="invalid_token"` | Unknown, malformed or expired token (`-32001`) |
| HTTP | `403` | `Origin` from another site (DNS-rebinding guard) |
| HTTP | `405` | `GET` or `DELETE /mcp` (no stream, no sessions) |
| HTTP | `429` + `Retry-After` | Over 120 requests a minute (`-32000`) |
| JSON-RPC | `-32601` | Unknown method |
| JSON-RPC | `-32602` | Unknown tool, unknown prompt, missing prompt argument, bad resource URI |
| JSON-RPC | `-32002` | Resource not found |
| JSON-RPC | `-32603` | Unexpected server error (logged) |
| Tool result | `isError: true` | Missing scope, invalid argument, not found, refused by the API, live-contest answer, over 30 writes a minute |

## Configuration

Environment variables the app reads. Real values live in Railway (or your shell), never in the repo.

<!-- BEGIN GENERATED: config -->
| Variable | Default | Used by | Profile |
|---|---|---|---|
| `PORT` | `8080` | `server.port` | all, prod |
| `QUIZVERSE_ADMIN_USERNAMES` | (none) | `quizverse.admin-usernames` | all |
| `GOOGLE_CLIENT_ID` | (none) | `quizverse.google-client-id` | all |
| `RESEND_API_KEY` | (none) | `quizverse.mail.resend-api-key` | all |
| `MAIL_FROM` | (none) | `quizverse.mail.from` | all |
| `QUIZVERSE_PUBLIC_URL` | (none) | `quizverse.public-url` | all |
| `QUIZVERSE_SIGNING_KEY` | (none) | `quizverse.signing-key` | all |
| `QUIZVERSE_MCP_ALLOWED_ORIGINS` | (none) | `quizverse.mcp.allowed-origins` | all |
| `PGHOST` | (none) | `spring.datasource.url` | prod |
| `PGPORT` | `5432` | `spring.datasource.url` | prod |
| `PGDATABASE` | (none) | `spring.datasource.url` | prod |
| `PGSSLMODE` | `require` | `spring.datasource.url` | prod |
| `PGUSER` | (none) | `spring.datasource.username` | prod |
| `PGPASSWORD` | (none) | `spring.datasource.password` | prod |
<!-- END GENERATED: config -->

## Build, test and deploy

<!-- BEGIN GENERATED: pipeline -->
```mermaid
flowchart LR
    dev(["git push / pull request"])
    subgraph maven["Java CI with Maven (maven.yml)"]
        maven_build["<b>build</b><br/>• Set up JDK 21<br/>• Set up Python<br/>• Check question data is up to date<br/>• Cache the Maven distribution<br/>• Download Maven<br/>• Build and test"]
    dev -->|push / pull request to main| maven_build
        maven_deploy["<b>deploy</b><br/>• Install Railway CLI"]
        maven_build -->|main only| maven_deploy
    end
    maven_deploy --> railway
    subgraph review_app_deploy["Deploy Review App (review-app-deploy.yml)"]
        review_app_deploy_deploy["<b>deploy</b><br/>• Install Railway CLI<br/>• Deploy to Railway"]
    dev -->|manual run| review_app_deploy_deploy
    end
    review_app_deploy_deploy --> railway
    railway[("Railway<br/>Dockerfile build → container")]
```
<!-- END GENERATED: pipeline -->

The Docker build compiles the jar in a JDK stage and runs it on a JRE image. Flyway migrates the database when the app starts. The `deploy` job only installs the Railway CLI for now; its deploy step is commented out until hosting is settled (roadmap N28). Separately, GitHub code scanning (CodeQL) checks pull requests.

## Question content

Question data is generated, never edited by hand. The scripts run in this order (CI regenerates everything and fails if the committed output differs):

```mermaid
flowchart LR
    gen["gen_banks.py<br/>quant + reasoning<br/>(computed answers)"] --> banks[("scripts/banks")]
    oir["gen_oir.py<br/>SSB OIR verbal + non-verbal<br/>(computed answers)"] --> banks
    grp["gen_groups.py<br/>DI tables + puzzles"] --> banks
    sql[("legacy/java_questions.sql")] --> bq["build_questions.py"]
    eng[("scripts/english_bank<br/>English + RC passages")] --> be
    ga[("scripts/ga_bank<br/>hand-written GA, Computer,<br/>APPSC subjects (Draft)")] --> be
    edits[("question_edits.json<br/>admin corrections")] --> be
    banks --> be["build_exams.py<br/>exam quizzes + index.json"]
    bq --> be
    be --> akeys[("answer-keys.json<br/>(classpath)")]
    tech[("scripts/tech_bank<br/>15 subjects")] --> bt["build_tech.py<br/>Tech Interview Prep"]
    be --> bt --> bto["build_topics.py<br/>practice topic pools"]
    ga --> bto
    bto --> data[("static/data/*.json")]
    bg["build_backgrounds.py"] --> data
```

- **Answers never ship with timed papers.** `build_exams.py` writes the public quiz files without `answer` and `explanation` and puts those in `answer-keys.json`; `build_topics.py` joins them back for the practice pools, which work offline.
- **Growing a bank never moves a published quiz.** Each exam takes its own slice of the generated banks, and extra quizzes come from later blocks with their own seeds (`extraPool`/`moreQuizzes`, `generatedBlocks`, `englishThirdQuizzes`, `leftoverBlocks` in `EXAMS`). Saved scores, bookmarks and leaderboards keep pointing at the same questions. RBI Grade A's General Awareness is an all-India mix of the hand-written subject banks (`GK_MIX`), topped up by RBI-only blocks (`ga_bank/banking/rbi-extra/` and `rbi-extra-2/`) and a second DI/puzzle set bank (`groups_<level>_2.json`) that no other exam reads.
- **Non-verbal figures are text.** SSB OIR figures are strings such as `fig:3x3:#..o.x..^` (options) or `[[fig:...]]` tokens in the question text, so the answer keys, practice pools, contests and question ids need no new field; `figures.js` draws them as SVG from that fixed grammar and shows anything else as plain text.

<!-- BEGIN GENERATED: content -->
| Exam / track | Stage | Sections | Quizzes | Questions |
|---|---|---|---|---|
| IBPS Clerk | Prelims | English Language, Numerical Ability, Reasoning Ability | 90 | 3000 |
| IBPS Clerk | Mains | Reasoning Ability, English Language, Quantitative Aptitude, General/Financial Awareness | 120 | 4800 |
| SBI Clerk | Prelims | English Language, Quantitative Aptitude, Reasoning Ability | 90 | 3000 |
| SBI Clerk | Mains | General English, Quantitative Aptitude, Reasoning Ability, General/Financial Awareness | 105 | 4950 |
| IBPS RRB Clerk | Prelims | Reasoning Ability, Numerical Ability | 210 | 8400 |
| IBPS RRB Clerk | Mains | Reasoning Ability, English Language, Numerical Ability, Computer Knowledge, General Awareness | 195 | 7800 |
| IBPS RRB PO | Prelims | Reasoning, Quantitative Aptitude | 60 | 2400 |
| IBPS RRB PO | Mains | Reasoning, English Language, Quantitative Aptitude, Computer Knowledge, General Awareness | 150 | 6000 |
| IBPS PO | Prelims | English Language, Quantitative Aptitude, Reasoning Ability | 90 | 3000 |
| IBPS PO | Mains | Reasoning & Computer Aptitude, English Language, Data Analysis & Interpretation, General/Economy/Banking Awareness | 120 | 4650 |
| SBI PO | Prelims | English Language, Quantitative Aptitude, Reasoning Ability | 60 | 2100 |
| SBI PO | Mains | Reasoning & Computer Aptitude, Data Analysis & Interpretation, English Language, General/Economy/Banking Awareness | 75 | 2850 |
| RBI Assistant | Prelims | English Language, Numerical Ability, Reasoning Ability | 60 | 1950 |
| RBI Assistant | Mains | Reasoning, English Language, Numerical Ability, General Awareness, Computer Knowledge | 120 | 4800 |
| RBI Grade A | Paper I (Objective) | Reasoning, Quantitative Aptitude incl. Data Interpretation, English Language, General Awareness | 360 | 15300 |
| APPSC Group 1 | Prelims Paper I | History and Culture, Constitution, Polity, Social Justice & International Relations, Indian and Andhra Pradesh Economy and Planning, Geography | 60 | 1800 |
| APPSC Group 1 | Prelims Paper II | General Mental Ability, Administrative and Psychological Abilities, Science and Technology | 45 | 1350 |
| SSB OIR Test | Stage I Screening (OIR) | OIR Booklet 1: Verbal Reasoning, OIR Booklet 2: Non-verbal Reasoning | 60 | 3000 |
| Java Practice | Practice | Java | 9 | 142 |
| Tech Interview Prep | Practice | Data Structures & Algorithms, Java, Python, Spring Boot, React, Vue.js, Artificial Intelligence, SQL & Databases, Node.js, Git & DevOps, System Design, JavaScript, TypeScript, Operating Systems, Computer Networks | 270 | 2700 |

Quiz slots can reuse a question (the same bank feeds several exams): 46419 unique questions in 28 subjects.
<!-- END GENERATED: content -->

### Daily features

All three are picked in the browser from the IST date with a seeded random generator (`questions.js`), so everyone gets the same questions without any server work:

- **Daily quiz:** 10 bank-exam questions (4 quant, 3 reasoning, 3 English), 10 minutes. Saved as kind `daily`.
- **Daily tech challenge:** 5 questions from 5 of the 15 tech subjects, 5 minutes. Saved as kind `tech-daily`.
- **Question of the day:** one tech question answered on the home page, never one from today's tech challenge. The answer is kept in the browser for that day only; it isn't saved to the account.

`GET /api/me/streak` reports `dailyDone` and `techDailyDone`, and both count towards the day streak like any finished quiz.
