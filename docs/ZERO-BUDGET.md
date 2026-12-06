# Zero-budget hosting plan

QuizVerse is a hobby project, so the goal is to run it for **€0 a month** while keeping user accounts and their data safe. This document compares the free options, recommends one, and lists the steps. Free-tier limits change often; each figure below was checked on 23 Nov 2026 and should be re-checked on the provider's pricing page before you rely on it.

## What the app needs

| Part | Needs |
|---|---|
| Spring Boot app | One small server with about 512 MB of memory, always on or waking quickly |
| PostgreSQL | One database, around 100 MB today, with nightly backups |
| Static quiz files | Served with the app; they could also live on free static hosting |
| HTTPS and a domain | A free subdomain plus a free TLS certificate |
| Email (optional) | Only for password reset and reminders; can stay off until needed |
| MCP server (AI assistants) | Runs inside the app at `/mcp`; no extra service, no model calls, no cost. A host that sleeps makes the first assistant request after a break slow. |

The app is designed so that **no feature depends on a paid service**: email is off unless configured, practice quizzes work offline, and scoring runs on the server from a key file.

## Options

| Option | Monthly cost | Pros | Cons |
|---|---|---|---|
| **A. One free VM, everything on it** (Oracle Cloud Always Free, plus PostgreSQL and Caddy in Docker) | €0 | No code changes beyond deployment. Always on. Database and app on one machine, no monthly database limit. | Needs a card for sign-up. Idle machines may be reclaimed. Limits are shown differently across sources, so check Oracle's page. You run the server yourself. |
| **B. Render free web service + Neon free database** | €0 | No server to manage. Neon is standard PostgreSQL. | The web service sleeps after 15 minutes idle, so the first visit after a break is slow (about a minute). Neon's free compute pauses when idle and has a monthly compute cap. Free Postgres on Render expires, so don't use it. |
| **C. Static only** (GitHub Pages or Cloudflare Pages) | €0 | Practice quizzes stay free, fast and offline-capable. No server at all. | No accounts, saved history, leaderboards, contests or challenges. |

## Recommendation

**Start with B to get the site back online this week**, because it needs the least setup and no card. Use the Neon steps from my earlier answer.

**Move to A** if the free service's sleeping becomes a problem or you want accounts to be always responsive. It's a bit more work (you run a small server), but it's the most capable free setup.

**Fall back to C** if you ever need to shut the server down. The practice side of the app keeps working as static files.

## Moving off Railway (urgent)

Railway's trial has ended and the Free plan gives only $1 of monthly credit, which can't keep the app running, so the Railway service will stop. Move it to Render (Option B) now:

1. **Neon:** create a free project and copy its host, database name, user and password.
2. **Render:** New → Web Service → connect the GitHub repo. Choose the **Docker** runtime (it uses the repo's `Dockerfile`) and the **Free** instance type.
3. **Environment variables** on the Render service:

| Variable | Value |
|---|---|
| `SPRING_PROFILES_ACTIVE` | `prod` (required: without it the app quietly uses a temporary database) |
| `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD` | from Neon (`PGPORT` is `5432`) |
| `PGSSLMODE` | `require` |
| `QUIZVERSE_PUBLIC_URL` | your Render URL, e.g. `https://quizverse.onrender.com`, with no trailing slash |
| `QUIZVERSE_ADMIN_USERNAMES` | your username, so you can open the reports page |
| `QUIZVERSE_SIGNING_KEY` | a long random string, e.g. output of `openssl rand -base64 48`; keep it secret |

Optional, only if you use them: `GOOGLE_CLIENT_ID`, `RESEND_API_KEY`, `MAIL_FROM`.

4. Deploy and watch the logs. The app should start and create its tables in Neon.
5. Open the site, create a test account, and try a quiz and a score.
6. Once it works, delete the Railway service so nothing else is ever billed to it.

Render's free web service sleeps after 15 minutes without visits and takes about a minute to wake, and it can restart at any time. Nothing is lost on restart, because accounts and scores live in Neon.

## Recommended architecture (A)

```mermaid
flowchart LR
    user(["Users"]) -->|HTTPS| caddy["Caddy<br/>TLS, reverse proxy"]
    subgraph vm["Free VM (Oracle Always Free)"]
        caddy --> app["Spring Boot app<br/>static site + API"]
        app --> pg[("PostgreSQL<br/>same machine")]
        cron["nightly pg_dump"] --> pg
    end
    cron -->|encrypted copy| backup[("Off-machine backup<br/>free object storage")]
    uptime(["Uptime monitor<br/>free plan"]) -.->|checks every few minutes| caddy
```

Everything runs in one `docker compose` file: the app, PostgreSQL and Caddy. Backups go to a **different provider** than the machine, so losing the VM doesn't lose the data.

## Phased plan

**Phase 0 — get back online (this week)**
1. Nothing to restore: the only data in the old Aiven database was a test account, so start with an empty database.
2. Set up Option B (Neon + Render) and point the `PG*` variables at Neon. Flyway creates the tables on first start.
3. Create a test account and check login, a quiz, and scoring on the live site.

**Phase 1 — protect the data**
1. Schedule a nightly `pg_dump`, keep the last 14 copies, and copy them to free object storage on a different provider.
2. Test a restore once a month. A backup you have never restored is not a backup.
3. Keep a copy of the secrets in a password manager, never in the repository.

**Phase 2 — keep it up at no cost**
1. Add a free uptime monitor that checks the site every few minutes and emails you when it's down. On Render, the same pings keep the service awake; one always-on free service fits within the monthly free hours.
2. Turn on billing alerts on every account you use, even free ones, and never add a payment method you don't need.

**Phase 3 — move to Option A when you're ready**
1. Create the free VM, install Docker, and run the same `docker compose` file.
2. Restore the latest backup into the VM's PostgreSQL, then point the domain at the VM.
3. Keep Option B running for a week as a fallback before turning it off.

**Phase 4 — features that fit a zero budget**
- Keep practice quizzes and the offline mode as they are: they cost nothing to serve.
- Prefer features that run on the server's existing database (spaced repetition, mock analysis, percentiles from the existing scores) over ones that need extra services.
- Avoid features that need paid services: hosted email at volume, video, paid AI calls, and real-time contests that need a bigger database. Items N8, N16, N21 and N27 in the roadmap depend on budget; schedule them only if funding appears.

## Risks and how to handle them

| Risk | What to do |
|---|---|
| Free plan changes or ends | Keep the nightly backup off-provider, so you can move to another host in a day. |
| VM reclaimed for low use | Oracle's rule is based on sustained low CPU, memory and network use over a week. A small app may look idle. Check the current wording before relying on the VM, and keep Option B ready. |
| Data loss from an accidental delete | Backups plus a monthly restore test. |
| Abuse or a traffic spike | Rate limits in the app; the free tiers cap usage, so the site slows rather than costs money. |
| Forgotten accounts | Keep one owner email on every provider and check them monthly. |

## Not verified

These figures were not confirmed against the provider pages, so check them before relying on them: Oracle's exact Always Free allowance (the sources disagree), whether Oracle reclaims instances from a small app, the exact free storage limits of the backup provider, and the uptime monitor's free check interval.
