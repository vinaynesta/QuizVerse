# Security Policy

## Supported versions

QuizVerse is deployed continuously from `main`; there are no versioned releases. Only the latest `main` is supported, and fixes land there.

## Reporting a vulnerability

Please report privately rather than in a public issue:

1. On GitHub, open the repository's **Security** tab, then **Report a vulnerability**, which is a private advisory visible only to the maintainers.
2. If that option isn't available, open an issue titled "Security contact request", **without details**, and a maintainer will reply with a private channel.

Please include the affected page or endpoint, steps to reproduce, and what an attacker could do. Expect an acknowledgement within a week. Valid reports are fixed on `main` and credited in the advisory if you wish. Please don't test against other users' accounts or data, run automated scans that degrade the service, or try to access production data.

## How the app protects users

| Area | Measures |
|---|---|
| Accounts | BCrypt password hashes; server-side sessions (30-day cookie, `Secure` in production); a password change logs out other sessions; password-reset links are single-use, last 30 minutes, and are stored only as SHA-256 hashes. |
| Requests | CSRF protection on every state-changing API call (the `XSRF-TOKEN` cookie echoed in a header); access rules in `SecurityConfig`; admin rights only for usernames in `QUIZVERSE_ADMIN_USERNAMES`; in-memory rate limits on password-reset emails, quiz submission, MCP token creation and MCP calls. |
| Scores | Timed quizzes and mocks are published without answers and scored on the server from `answer-keys.json` (classpath only, never served). Start tokens and receipts are signed with `QUIZVERSE_SIGNING_KEY`; only verified results are ranked. |
| AI assistants (MCP) | `/mcp` ignores cookies and authenticates only by personal access token (`qvm_…`, stored as a SHA-256 hash, scoped `read`/`write`/`admin`, expiring, revocable). Admin rights are re-checked on every call. Browser origins other than loopback or configured ones get 403, against DNS rebinding. MCP never reads answer keys, nothing saved through it is ranked, and answers to live-contest questions are withheld. See [`docs/MCP_INTEGRATION.md`](docs/MCP_INTEGRATION.md#security-and-integrity-rules). |
| Browser | All dynamic HTML is escaped (`& < > " '`, safe in text and attributes). Figures are drawn only from a fixed grammar (`figures.js`). Quiz progress restored from `localStorage` and `sessionStorage` is validated and coerced before use, so tampered storage can't inject markup. |
| Secrets | Real values live only in environment variables or a gitignored `.env`; `application*.properties` only reference `${VAR}`. The pre-commit hook (`git config core.hooksPath .githooks`) blocks staged `.env` and key files, and lines that look like API keys, passwords, database URLs with credentials or MCP tokens. |
| Data | Deleting an account deletes its attempts, answers, bookmarks, reports, challenges and MCP tokens (`ON DELETE CASCADE`). |
| Checks | CI runs the Java test suite (including server scoring, contests and MCP access rules). GitHub code scanning (CodeQL) checks pull requests. |

## Known gaps

These are tracked in [`docs/FEATURE_ROADMAP.md`](docs/FEATURE_ROADMAP.md):

- **Login rate limit:** sign-in (`POST /api/auth/login`) has no rate limit or lockout yet, so passwords could be guessed repeatedly (N31).
- **Framework support:** Spring Boot 3.2 no longer receives open-source security fixes (N29).
- **Scanning and headers:** Dependabot and secret scanning aren't confirmed on (N30), and there's no Content Security Policy or other explicit security headers yet (N31).
- **Backups and monitoring:** backups are manual and there's no uptime or error alerting (N32, N33).
- **Privacy law:** DPDP Act compliance (privacy notice, consent, data export) is due by 13 May 2027 (N26).
