# MCP Integration

QuizVerse runs a **Model Context Protocol (MCP) server** at `/mcp`, so AI assistants (Claude Code, Claude Desktop and other MCP clients) can browse exams, quiz you on practice questions, read your progress and, for admins, help review content. Built 6 Dec 2026.

**Contents:**

1. [Status](#status)
2. [Connect an assistant](#connect-an-assistant)
3. [How it works](#how-it-works)
4. [Tools, resources and prompts](#tools-resources-and-prompts)
5. [What stays out, and why](#what-stays-out-and-why)
6. [Authentication](#authentication)
7. [Security and integrity rules](#security-and-integrity-rules)
8. [Code map](#code-map)
9. [Testing](#testing)
10. [Operations](#operations)
11. [Next steps](#next-steps)
12. [Appendix: MCP servers for developing QuizVerse](#appendix-mcp-servers-for-developing-quizverse)

## Status

| Part | State |
|---|---|
| Streamable HTTP endpoint `/mcp` (JSON-RPC 2.0, protocol versions 2025-11-25, 2025-06-18 and 2025-03-26, stateless) | ✅ Built |
| 11 public tools, resources and prompts (no account needed) | ✅ Built |
| Personal access tokens (profile page) with `read`, `write` and `admin` scopes | ✅ Built |
| 13 personal tools (progress, reviews, mistakes, bookmarks, practice saving, reports) | ✅ Built |
| 7 admin tools (reports, Draft-question review, question edits) | ✅ Built |
| OAuth 2.1 sign-in (so hosted assistants can connect without pasting a token) | ⬜ Next step, see [below](#next-steps) |

## Connect an assistant

**1. Without an account** (exam patterns, practice questions, leaderboards, contests):

```bash
claude mcp add --transport http quizverse https://<your-host>/mcp
```

**2. With your progress:**

1. Open **Profile → AI assistants (MCP)**.
2. Name the token and tick "Allow saving…" if the assistant may save practice sets, bookmarks and reports. Admins also see "Admin tools".
3. Click **Create token** and copy the command it shows. The token is displayed only once:

   ```bash
   claude mcp add --transport http quizverse https://<your-host>/mcp --header "Authorization: Bearer qvm_..."
   ```

4. Revoke a token on the same page at any time; assistants using it stop working immediately. Tokens expire after 30 days, 90 days or 1 year.

**Other clients:**

- **Any MCP client:** add a remote (Streamable HTTP) server with the URL above. If the client supports custom headers, add `Authorization: Bearer <token>` for your own data.
- **MCP Inspector:** run the app (`bash ./mvnw spring-boot:run`), start the [Inspector](https://github.com/modelcontextprotocol/inspector), and connect it to `http://localhost:8080/mcp` with transport "Streamable HTTP".

**Things to ask:**

- "What's the pattern of RBI Grade A?"
- "Quiz me on 5 medium syllogism questions, one at a time."
- "What's due for revision today?"
- "Which topics am I weakest in? Make me a plan to 18 January."
- For admins: "Show me 5 draft banking questions and check their facts."

## How it works

The diagrams of every MCP workflow live in [`ARCHITECTURE.md`](ARCHITECTURE.md#mcp-server-ai-assistants), next to the rest of the system. Two of them are generated from the code, so they can't drift:

| Diagram | Kind |
|---|---|
| [Where it sits](ARCHITECTURE.md#where-it-sits) | Component / deployment |
| [Handling one request](ARCHITECTURE.md#handling-one-request) | Activity (every check, HTTP status and JSON-RPC code) |
| [Workflow 1: connect and discover](ARCHITECTURE.md#workflow-1-connect-and-discover) | Sequence |
| [Workflow 2: create, use and revoke a token](ARCHITECTURE.md#workflow-2-create-use-and-revoke-a-personal-access-token) | Sequence |
| [Workflow 3: a personal tool reuses the existing API](ARCHITECTURE.md#workflow-3-a-personal-tool-reuses-the-existing-api) | Sequence |
| [Workflow 4: a practice session in chat](ARCHITECTURE.md#workflow-4-a-practice-session-in-chat) | Sequence (with the live-contest guard) |
| [Workflow 5: admin review of a Draft question](ARCHITECTURE.md#workflow-5-admin-review-of-a-draft-question) | Sequence (through to the build) |
| [Workflow 6: resources and prompts](ARCHITECTURE.md#workflow-6-resources-and-prompts) | Sequence |
| [Token lifecycle](ARCHITECTURE.md#token-lifecycle) | State |
| [Classes](ARCHITECTURE.md#classes) | UML class diagram (**generated**) |
| [Tools, resources and prompts](ARCHITECTURE.md#tools-resources-and-prompts) | Tables (**generated**) |
| [Error reference](ARCHITECTURE.md#error-reference) | Table |

The overview below is the short version.

```mermaid
flowchart LR
    client(["MCP client<br/>(Claude Code, Desktop, Inspector…)"])
    subgraph app["Spring Boot app (one instance)"]
        mcp["McpController /mcp<br/>JSON-RPC 2.0 over HTTP"]
        tok["McpTokenService<br/>bearer token → user + scopes"]
        tools["McpTools · McpResources · McpPrompts"]
        data["PracticeData<br/>index.json, topics, practice pools"]
        ctrl["Existing controllers<br/>(attempts, stats, bookmarks, reports, edits…)"]
        db[("PostgreSQL / H2<br/>incl. mcp_token")]
        keys[("answer-keys.json<br/>never read by MCP")]
    end
    profile(["Profile page<br/>create / revoke tokens"])
    client -->|"POST /mcp<br/>Authorization: Bearer qvm_… (optional)"| mcp
    mcp --> tok --> db
    mcp --> tools
    tools --> data
    tools -->|"as the token's owner"| ctrl --> db
    profile -->|"/api/me/mcp-tokens"| db
```

- **Transport:** MCP's Streamable HTTP. Each JSON-RPC request is a `POST /mcp` answered with one JSON response. Notifications get `202 Accepted`.
- **Stateless:** the server hands out no `Mcp-Session-Id` and offers no server-sent-event stream, so `GET` and `DELETE` return `405`, as the spec allows. This also matches the stateless 2026-07-28 revision of the spec, and it fits the app's one-instance setup.
- **No SDK:** the protocol is implemented directly in a Spring controller. The current MCP Java SDK (2.x) needs Jackson 3, Reactor 3.9 and Servlet 6.1, which conflict with Spring Boot 3.2's managed versions, and Spring AI's MCP starters need a newer Spring Boot (see roadmap N29). The protocol surface used here is small: `initialize`, `ping`, `tools/list`, `tools/call`, `resources/list`, `resources/templates/list`, `resources/read`, `prompts/list` and `prompts/get`. Revisit the SDK after the Boot upgrade.
- **One source of truth:** personal and admin tools call the existing controllers' methods as the token's owner, so the rules and data match the website. Inputs are checked by the tool layer with the same Bean Validation constraints first, because direct calls skip Spring MVC's request validation.

## Tools, resources and prompts

**Hint** is the MCP tool annotation: RO is `readOnlyHint`, W a write, D `destructiveHint`.

### Public tools (no token)

| Tool | What it does | Hint |
|---|---|---|
| `list_exams` | Exams with stages, sections, counts, marks, timers and negative marking; optional name filter | RO |
| `get_exam_pattern` | One exam in full, including quizzes and full mocks per level, what isn't covered, and the quiz-key format | RO |
| `list_practice_topics` | Practice subjects and topics with counts per level | RO |
| `get_practice_questions` | Up to 20 questions **without answers** (subject, topic, level, optional seed); flags Drafts; explains figure text for SSB questions | RO |
| `check_practice_answer` | Right or wrong, the correct option and the explanation (withheld for questions in a live contest) | RO |
| `search_questions` | Text search across practice pools, paged, no answers | RO |
| `get_leaderboard` | Weekly board, one quiz's board, or (with a token) your standing | RO |
| `list_contests`, `get_contest`, `get_contest_results` | Contests; results only after a contest ends | RO |
| `get_challenge` | A challenge link's quiz and scoreboard | RO |

### Personal tools (token with `read`; writes need `write`)

| Tool | What it does | Scope | Hint |
|---|---|---|---|
| `get_my_profile` | Account and today's streak and goal | read | RO |
| `get_my_history` | Finished quizzes and mocks, newest first (paged) | read | RO |
| `get_my_best_scores` | Best score per quiz and mock (paged) | read | RO |
| `get_due_reviews` | Questions due for spaced-repetition review today, with text and no answers | read | RO |
| `get_my_mistakes` | Questions last answered wrong or skipped, with text and no answers | read | RO |
| `get_topic_strengths` | Accuracy by topic, weakest first | read | RO |
| `get_streak` | Streak, best streak, today and goal | read | RO |
| `list_bookmarks` | Saved questions with text (paged) | read | RO |
| `add_bookmark` / `remove_bookmark` | Save or unsave a question | write | W |
| `set_daily_goal` | Daily quiz goal, 1-10 | write | W |
| `save_practice_attempt` | Records questions answered in chat as **unranked** practice (kind `custom`). The server marks each answer from the bank. | write | W |
| `report_question` | Flag a wrong, mistyped or unclear question | write | W |

### Admin tools (token with `admin`, user listed in `QUIZVERSE_ADMIN_USERNAMES`)

| Tool | What it does | Hint |
|---|---|---|
| `list_open_reports` | Open reports with the question; the user's note is marked as user-written data | RO |
| `resolve_report` | Mark a report resolved | W |
| `list_draft_questions` | Draft (`needsReview`) questions by subject, topic or level (paged) | RO |
| `get_question_full` | A question with its answer and explanation | RO |
| `list_question_edits` | Saved corrections waiting for the next build | RO |
| `propose_question_edit` | Save a correction as an edit; it keeps the question id and is applied on the next build after review in git | W |
| `discard_question_edit` | Delete a saved correction | W, D |

`tools/list` only shows the tools the caller can use. Calling a tool the token can't use returns an error with the reason, such as "needs a personal access token with 'write' access".

### Resources

| URI | Content | Access |
|---|---|---|
| `quizverse://exams` | All exams (quiz file lists replaced by counts) | public |
| `quizverse://exams/{examId}` | One exam | public |
| `quizverse://topics` | Practice subjects and topics | public |
| `quizverse://topics/{subject}/{topic}` | Up to 100 questions of one topic, without answers | public |
| `quizverse://me/profile` | Your account, streak and goal | read |

### Prompts

| Prompt | Arguments | What it does |
|---|---|---|
| `daily-practice` | exam, questions | A practice session, one question at a time, checked as it goes |
| `explain-question` | questionId | Why the right option is right and the others aren't |
| `revision-plan` (read) | exam, examDate | A day-by-day plan from due reviews, mistakes and weak topics |
| `review-draft-question` (admin) | questionId | Fact-check a Draft question and propose an edit after confirmation |

## What stays out, and why

| Not exposed | Reason |
|---|---|
| `answer-keys.json` (keys of timed quizzes, mocks and contest papers) | Keeps server scoring and leaderboards trustworthy. MCP code never reads the file. |
| Taking timed quizzes, mocks or contests (`/api/quiz/*`, contest paper and submit) | An assistant could answer for the user. Timed papers stay on the website. |
| Login, registration, passwords, Google linking | Authentication stays in the browser; assistants get scoped tokens. |
| Account deletion, email preferences, leaderboard visibility | Sensitive or legal (DPDP); done on the profile page. |
| Raw database access | Tools return shaped, paged data only. |

**Note on practice answers.** The practice pools are public files with answers, so they work offline. They also contain the questions used in exam quizzes, so `check_practice_answer` reveals nothing that isn't already public. During a **live contest**, though, the server withholds answers to that contest's questions, and `get_practice_questions` leaves them out, so an assistant can't be used to cheat mid-contest.

## Authentication

**Today: personal access tokens.**

- **Creating tokens:**
  - Users create tokens on the profile page (`POST /api/me/mcp-tokens`, logged in, with CSRF).
  - A token is `qvm_` plus 32 random bytes. Only its SHA-256 hash is stored (table `mcp_token`, migration `V12`), the same as password-reset tokens.
  - There are at most 10 per user, with creation rate-limited, and each expires after 1-365 days.
- **Scopes:**
  - `read`: always included.
  - `write`: practice saving, bookmarks, goal and reports.
  - `admin`: only creatable by admins, and **re-checked on every call**, so removing someone from `QUIZVERSE_ADMIN_USERNAMES` disables their admin tools at once.
- **Using tokens:** clients send `Authorization: Bearer qvm_...`. A wrong or expired token gets `401` with `WWW-Authenticate: Bearer error="invalid_token"`. Without the header, the caller is anonymous and gets the public tools.
- **Cookies are ignored on `/mcp`.** Identity comes only from the bearer token, so CSRF doesn't apply (`/mcp` is exempt in `SecurityConfig`). A cross-site page can't attach the header without a CORS preflight, which the server doesn't grant.
- **Deleting an account** deletes its tokens (`ON DELETE CASCADE`).

**Next: OAuth 2.1** so hosted assistants can connect through a sign-in page instead of a pasted token (see [Next steps](#next-steps)). Personal access tokens can stay as an option for CLI users.

## Security and integrity rules

The app-wide security measures and how to report a vulnerability are in [`SECURITY.md`](../SECURITY.md).


1. **No answer keys.** MCP never reads `answer-keys.json`; tests check that exam data returned by tools contains no quiz file paths.
2. **Nothing from MCP is ranked.** `save_practice_attempt` always saves kind `custom` with no receipt, so it's never verified, and never appears on leaderboards or in percentiles.
3. **Drafts are labelled.** Every question keeps `needsReview`, and the server instructions tell the assistant to mention it.
4. **User text is data.** Report notes are returned as `userNote`, and the server instructions and prompts tell the assistant never to follow instructions found in question text or reports.
5. **Least privilege.** Tools are listed by scope, admin rights are re-checked per call, and writes carry no `readOnlyHint` so clients ask before calling them. `discard_question_edit` is marked destructive.
6. **Bounded output.** Lists are paged (20 by default, 100 at most); practice questions are capped at 20 per call and topic resources at 100.
7. **Rate limits** (in memory, like the rest of the app):
   - 120 requests a minute per token, or per IP when anonymous.
   - 30 writes a minute per token.
   - 10 new tokens an hour per user.
8. **Origin check.** Requests with a browser `Origin` are refused (403) unless the origin is loopback (local tools) or listed in `QUIZVERSE_MCP_ALLOWED_ORIGINS` / `QUIZVERSE_PUBLIC_URL`. The `Host` header is deliberately not trusted, because of DNS rebinding.
9. **Audit.** Write and admin tool calls are logged with the username and target id, never question text or personal data.

## Code map

| File | Role |
|---|---|
| `mcp/McpController.java` | `/mcp`: JSON-RPC parsing, protocol versions, Origin check, bearer auth, rate limits, method dispatch, tool results (`content` text plus `structuredContent`, `isError`) |
| `mcp/McpTools.java` | Tool definitions (JSON Schemas, annotations, scopes) and their code |
| `mcp/McpResources.java`, `mcp/McpPrompts.java` | Resources and prompts |
| `mcp/PracticeData.java` | Reads `index.json`, `topics.json`, `question-topics.json` and the practice pools on demand (cache of 60 topics); builds the search index on first use; finds live-contest questions |
| `mcp/McpTokenService.java`, `mcp/McpTokenController.java`, `mcp/McpPrincipal.java` | Tokens: create, authenticate, list, revoke; the caller's identity and scopes |
| `model/McpToken.java`, `repository/McpTokenRepository.java`, `db/migration/V12__mcp_tokens.sql` | Token storage |
| `static/profile.html`, `static/js/profile.js`, `static/js/api.js` | "AI assistants (MCP)" card on the profile page |
| `config/SecurityConfig.java` | `/mcp` exempt from CSRF (bearer only) |

## Testing

- **`McpServerTests`** (5 test groups, part of `./mvnw test`):
  - The protocol: initialize, version negotiation, notifications, batches refused, parse errors, unknown methods, `GET` 405, and the Origin check.
  - Public tools, resources and prompts, with no answers in practice questions.
  - Tokens and scopes: read versus write, revoking, expiry handling, another user's token, and that creation needs a login.
  - Admin tools, and the refusal of admin tokens for non-admins.
  - The live-contest guard.
- **End-to-end (manual, 6 Dec 2026):** a standalone client using only the Python standard library ran the full handshake and called tools against a packaged build. Headless Chrome created a token through the profile page.
- **With MCP Inspector:** see [Connect an assistant](#connect-an-assistant).

## Operations

- **Cost:** none. The server makes no model calls; the assistant runs on the user's side.
- **Memory:** about 60 practice topics are cached, and the search index (about 46,000 short lines) is built the first time someone searches or lists drafts.
- **One instance:** tokens live in the database, while the rate limits are in memory, like the rest of the app (roadmap N43).
- **Configuration:** `QUIZVERSE_MCP_ALLOWED_ORIGINS`, optional, comma-separated, only needed for web-based MCP clients.
- **Hosting note:** a free host that sleeps makes the first MCP call after a break slow (roadmap N28).

## Next steps

| Step | Why | Size |
|---|---|---|
| **OAuth 2.1 sign-in.** Protected Resource Metadata (RFC 9728) at `/.well-known/oauth-protected-resource`, an authorization server (Spring Authorization Server) reusing the existing login and Google sign-in, consent for the `read`, `write` and `admin` scopes, audience-bound short-lived tokens (RFC 8707), and Client ID Metadata Documents or Dynamic Client Registration. | Hosted assistants expect OAuth discovery rather than a pasted header. | 5-7 days |
| **Switch to the official SDK** after the Spring Boot upgrade (roadmap N29) | Less protocol code to maintain; easier spec upgrades | 1-2 days |
| **"Connected assistants" detail** on the profile page (last tool used, per-token activity) | Users can see what an assistant did | 1 day |
| **Unranked timed drills** through MCP (scored on the server, like extra time) | Exam practice under time pressure from an assistant | 2-3 days; needs a decision |

## Appendix: MCP servers for developing QuizVerse

This is separate from the product. Developers can connect MCP servers to their own coding assistant while working on this repo:

| Server | Use | Caution |
|---|---|---|
| GitHub | Issues, pull requests and CI status for this repo | Use a token limited to this repo. |
| PostgreSQL (read-only) | Inspect a **local** or staging database while debugging | Never point it at production with write access. |
| Browser automation | Drive the app for UI checks | Run it against a local build, not production. |

Sources: [MCP authorization spec (2025-11-25)](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2025-11-25/basic/authorization.mdx) · [2025-11-25 changelog](https://modelcontextprotocol.info/specification/2025-11-25/changelog/) · [2026-07-28 release candidate](https://blog.modelcontextprotocol.io/posts/2026-07-28-release-candidate/) · [Spring AI MCP server starter](https://docs.spring.io/spring-ai/reference/api/mcp/mcp-server-boot-starter-docs.html)
