# Trace implementation handoff

## Stage and milestone

Implementation · P1-01 · Foundation, database bootstrap, authentication, and authorization.

## Status

**PASS** — P1-01 implementation and its focused verification.

## Approval status

The intent, reconciled technical design, implementation plan, and test plan each record human approval. The project owner explicitly initiated P1-01 in this session. Human approval of the completed P1-01 foundation is pending.

## Implementation summary

Alembic creates the user, session, and audit tables from an empty SQLite database. The interactive CLI creates the initial administrator once. Login verifies Argon2id credentials and starts an opaque server-side session. Protected API routes authorize against the current account, validate browser mutations, and record authentication, administrative changes, and denied access. Administrators can create analysts and revoke all sessions for a named user. Analysts can read their own user record. The React shell handles sign-in, session restoration, expiry, and sign-out.

## Files changed

| Paths | Responsibility |
|---|---|
| `.gitignore`, `backend/.env.example`, `backend/requirements*.txt` | Local-file exclusions, runtime configuration, and pinned dependency resolution |
| `backend/app/main.py`, `backend/app/core/`, `backend/app/database/`, `backend/alembic.ini`, `backend/alembic/` | App factory, safe request logs, SQLite connections, UTC timestamps, and initial migration |
| `backend/app/auth/`, `backend/app/models/`, `backend/app/services/`, `backend/app/schemas/`, `backend/app/cli.py` | Passwords, sessions, account roles, audit persistence, throttling, validation, and administrator bootstrap |
| `backend/app/api/` | Public health and login, protected session and user routes, request metadata, and backend checks |
| `backend/tests/conftest.py`, `backend/tests/test_health.py`, `backend/tests/auth/`, `backend/tests/database/test_auth_migration.py` | Disposable fixtures and focused API, security, CLI, and migration checks |
| `frontend/package*.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/index.html`, `frontend/src/` | Locked React/Vite shell, same-origin API transport, auth states, and frontend behavior tests |
| `artifacts/implementation-summary.md` | Milestone evidence, setup, and approval state |

## Design decisions

- SQLite serializes the bootstrap check and insert and serializes auth requests that update sessions or check throttling. Foreign keys are enabled on every connection. The database stores UTC timestamps and the initial migration owns schema creation. [SQLAlchemy SQLite transaction and foreign-key documentation](https://docs.sqlalchemy.org/en/20/dialects/sqlite.html)
- Sessions store a digest of the opaque cookie token and a separate CSRF token. Defaults are 30 minutes idle and eight hours absolute. The cookie is host-only, HttpOnly, SameSite Strict, and Secure in production. Login requires the configured Origin and JSON. Authenticated mutations also require the session's CSRF token. The browser rechecks expiry with the backend using the server's remaining lifetime. [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) · [OWASP CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- Login uses a persistent 15-minute window by default, allowing five failures per normalized account and 20 per connecting client. The audit table stores digests for these throttle keys. Request logs record a generated correlation ID, status, and a fixed error type when applicable. Account IDs link successful authentication, revocation, and administrative actions.
- The administrator provisions analysts through `POST /api/users`. The API rejects caller-supplied roles. `GET /api/users/{user_id}` allows the owner or an administrator. `POST /api/users/{user_id}/revoke-sessions` requires an administrator. The React shell keeps session metadata and the CSRF token in memory and uses a same-origin Vite proxy in development.

### Local setup

Use Python 3.12 and a supported Node version from `frontend/package.json`. Run the backend commands from the repository root on a fresh checkout. Copy `backend/.env.example` to `backend/.env` if you need to change defaults.

```powershell
python -m venv .venv
Set-Location backend
..\.venv\Scripts\python.exe -m pip install -c requirements-lock.txt -r requirements.txt
..\.venv\Scripts\alembic.exe upgrade 0001_auth_foundation
..\.venv\Scripts\python.exe -m app.cli create-admin --username trace-admin
..\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

Run `npm ci` and `npm run dev` in `frontend` from a second terminal. Open `http://localhost:5173`, which matches the default `APP_ORIGIN`. The CLI prompts for a password and confirmation. For local HTTPS configuration, set `APP_ENV=production` and an HTTPS `APP_ORIGIN` and serve the frontend and API under that origin.

## Verification

On 2026-12-24, the approved P1-01 block completed from the repository root on Windows PowerShell 5.1, Python 3.12.0, Node 24.23.0, and npm 11.21.3. The block used the Trace virtual environment. TestClient required Windows local loopback outside the restricted sandbox. The migration helper bound a fresh temporary SQLite file and restored the caller's `DATABASE_URL`. Each database-backed test bound a separate file and verified its resolved path against its pytest temporary directory before migration or engine use.

| Working directory | Command | Exit | Duration | Observed result |
|---|---|---:|---:|---|
| `backend` | `alembic upgrade 0001_auth_foundation` via `Invoke-TraceDisposableMigration` | 0 | 1.33 s | Migration created the expected disposable database |
| `backend` | `python -m pytest tests/test_health.py tests/auth tests/database/test_auth_migration.py -q` | 0 | 7.96 s | 20 passed in 5.80 s |
| `backend` | `python -m app.cli create-admin --help` | 0 | 1.45 s | Listed the username argument and help |
| `frontend` | `npm test -- --run LoginPage` | 0 | 6.36 s | 8 passed |
| `frontend` | `npm run build` | 0 | 2.23 s | TypeScript and Vite production build passed |

The complete PowerShell transcript is at `%TEMP%\Trace-P1-01-49ceeba1-d53e-4d7e-ad6f-be435ff47224.log`. Dependency setup also completed with an offline wheel and npm cache, and `python -m pip check` reported no broken requirements in the Trace virtual environment.

## Acceptance criteria

- **Satisfied.** The configured backend factory and application lifespan ran through the focused tests. The frontend rendered the auth flows and built successfully. Local startup commands are documented above.
- **Satisfied.** Bootstrap is explicit, concurrent creation produces one administrator, an existing administrator cannot be replaced, and an empty database has no accounts. Passwords are persisted as salted Argon2id hashes. Auth responses and request audit/logging checks omit submitted secrets.
- **Satisfied.** Protected routes require a valid session. Tested outcomes cover generic login errors, account and client throttling, cookie attributes, exact Origin and CSRF verification, idle and absolute expiry, logout replay rejection, and administrator revocation of multiple sessions.
- **Satisfied.** The backend enforces role and owner checks. An analyst cannot read another analyst's record, create privileged accounts, or revoke administrator sessions. Administrative changes and denied access produce audit records.
- **Satisfied.** An empty SQLite database reaches `0001_auth_foundation`. Tests check migration-to-model consistency, foreign keys, unique usernames, role and timestamp constraints, and session and audit persistence.

## Remediation

1. The first sandboxed run passed migration and stalled in TestClient startup. A focused `tests/test_health.py -vv -o faulthandler_timeout=10 -s` run located the wait in Python's Windows `socketpair()` during event-loop initialization. Both runs were stopped. The approved block then ran with local loopback available. Initial transcript: `%TEMP%\Trace-P1-01-de81b113-6f18-481d-b36b-b2234a3d3aff.log`.
2. The loopback-enabled run passed migration, 20 backend tests, CLI help, and 8 frontend tests. The build failed with TS2882 on the CSS import. Added Vite's client declarations to TypeScript configuration. The focused build and subsequent complete blocks passed. Failed build transcript: `%TEMP%\Trace-P1-01-db7b2b2f-bf54-48a4-a31d-df817044bb88.log`.

Two verification remediation iterations were used. The dependency setup separately recovered from unavailable registry metadata and an incorrectly extracted multi-tag cache wheel before test execution.

## Human decisions

Approve the secured P1-01 foundation before P1-02 starts.

## Next milestone or stage

P1-02 — Dataset registry, profiling, and source adapters — can start only after P1-01 approval.

## Skipped checks

- Formal testing and fixes, Unslop and code/security review, evaluation, and final validation are reserved for their separate gates.
- A standalone two-process browser test and live HTTPS were outside the approved block. The API used TestClient and the React tests used mocked HTTP responses.

## Remaining risks

- SQLite serializes the short auth transactions. Lock contention, audit retention, and traffic through a shared local proxy have no load-test evidence at this milestone.
- Later feature routes must wire the appropriate session, role, and resource checks. P1-01 verification covers the routes delivered in this milestone.
- Live TLS and browser cookie behavior through a deployment proxy remain unverified.

### Local startup follow-up

The IDE launched Uvicorn with `app.main:app --reload`, which raised `Attribute "app" not found`. The failed Trace reload launcher retained port 8000, and Vite returned HTTP 502 for API requests. The documented target is `app.main:create_app --factory`. The failed launcher was stopped, the missing local `backend/trace.sqlite3` was initialized at revision `0001_auth_foundation`, and Uvicorn was restarted with the factory target. Direct backend health and health through Vite both returned `ok`. This was a development startup check. The new database still requires interactive administrator bootstrap.

### Persistent backend error log

Trace creates `backend/logs/errors.log` at backend startup when launched from `backend`. Set `TRACE_ERROR_LOG` to override the path. Each backend HTTP 5xx response writes a JSON line with a UTC timestamp, request ID, status, route template when available, and exception type when applicable. Request data and exception messages are excluded. The default file is Git-ignored and rotates at 1 MiB with three backups. Browser errors and failures before application startup remain in their respective consoles.

On 2026-12-28, `python -m pytest tests/test_health.py -q` passed 2 tests. The approved focused backend command, `python -m pytest tests/test_health.py tests/auth tests/database/test_auth_migration.py -q`, passed 21 tests. Both ran from `backend` in the Trace virtual environment with disposable databases and log paths. The new test confirms that a controlled 500 has a matching response and log request ID and that raw error text and URL values are omitted. No remediation was needed for this follow-up.

### Pytest launcher follow-up

From `backend`, the virtual environment's `pytest.exe --collect-only -q` initially exited 4 with `ModuleNotFoundError: No module named 'app'`. Added `backend/pytest.ini` so pytest adds the backend directory to its import path. Collection then found 21 tests. The console launcher passed both health tests, and the approved `python -m pytest tests/test_health.py tests/auth tests/database/test_auth_migration.py -q` command passed all 21 focused backend tests using disposable databases. One remediation was needed for this follow-up.
