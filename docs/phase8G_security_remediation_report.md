# Phase 8G — Security Remediation Report

## Executive summary

Phase 8G implemented the application-only security and reproducibility
remediations that were approved. The API now has database-independent
liveness, schema-and-data readiness, generic public database failure
responses, and bounded anonymous request limits. Forwarded client addresses
are accepted only from configured trusted proxy networks; production startup
now fails closed unless those networks are explicitly supplied. Runtime and
development Python dependencies are version-pinned, with Python 3.14.6
recorded as the tested interpreter.

Verification succeeded: **118 backend tests passed**, a clean temporary
Python 3.14.6 development environment installed and passed `pip check`, and a
local Uvicorn smoke test returned successful liveness, readiness, legacy
health and scientific API responses using a temporary copy of the canonical
database. The canonical database hash and integrity, all 17 table counts,
the 864-file biological-source manifest and the original prototype copies
remain unchanged.

This does not authorize or perform deployment. Production still requires the
operator to supply verified ingress CIDRs and production-specific values.
Linux/Render installation has not been tested; the in-memory limiter is
single-instance only; and pattern-based secret scanning cannot prove that
all possible credential formats are absent.

## Implemented changes

### Health and readiness

- `GET /api/health/live` returns `{"status":"ok"}` without contacting the
  database. It indicates that the application process can serve requests.
- `GET /api/health/ready` checks `SELECT 1`, the tables registered in
  SQLAlchemy metadata, and the presence of at least one transcription factor.
  Success returns `{"status":"ready"}`.
- The backward-compatible `GET /api/health` success body remains
  `{"status":"ok","database":"connected"}` and uses the same readiness
  checks.
- Readiness failures return HTTP 503 with the generic body
  `{"detail":"Service not ready"}`. The exception and traceback are written
  to server logs, not returned to the caller.

### Anonymous request limiting and proxy trust

- The ASGI middleware applies a fixed-window limit of **120 API requests per
  client per 60 seconds** and a separate **240 health requests per client per
  60 seconds**. `OPTIONS` preflights are not counted. Rejected requests return
  HTTP 429 and a `Retry-After` header.
- Rate-limit state is in memory and bounded to 10,000 client/category keys.
  It resets at process restart and is not shared across service instances.
- `X-Forwarded-For` is ignored unless the direct peer belongs to a configured
  `TRUSTED_PROXY_CIDRS` network. The chain is parsed from the trusted end,
  with malformed or oversized headers falling back to the direct peer.
- `TRUSTED_PROXY_CIDRS` is optional in development and required in production.
  Production startup validates the CIDR syntax and refuses an absent or empty
  value. No Render ingress ranges were guessed or configured.
- The existing CORS policy remains exact-origin allowlisting, no credentials,
  and GET-only browser methods. CORS is not authentication and does not limit
  non-browser clients.

### Python dependencies and documentation

- `backend/requirements.txt` contains exact runtime version pins, including
  transitive runtime packages.
- `backend/requirements-dev.txt` includes the runtime set and exact pins for
  tests, imports and migrations.
- `.python-version` records `3.14.6`.
- `README.md` and `backend/.env.example` document the setup, health checks,
  rate-limit behavior, proxy trust boundary and production configuration.

The exact versions declared in the production requirements are:

| Package | Version |
|---|---:|
| fastapi | 0.142.2 |
| uvicorn | 0.54.0 |
| sqlalchemy | 2.1.3 |
| pydantic | 2.13.5 |
| pydantic-settings | 2.15.0 |
| python-dotenv | 1.2.4 |
| annotated-doc | 0.0.5 |
| annotated-types | 0.8.0 |
| anyio | 4.15.1 |
| click | 8.5.0 |
| h11 | 0.16.0 |
| idna | 3.20 |
| opentelemetry-api | 1.45.1 |
| pydantic-core | 2.46.5 |
| starlette | 1.7.0 |
| typing-extensions | 4.16.0 |
| typing-inspection | 0.4.4 |

Development pins are separately listed in `backend/requirements-dev.txt`.
Exact version pins were installed successfully on Windows, but the
requirements do not include artifact hashes and have not been tested on the
planned Linux host.

## Secret-history scan

The scan was local and redacted. No secret values were printed, copied to a
report, or sent to an external service.

- Scanned **1,400 locally reachable Git objects**, including **1,141 blobs**.
- Scanned **880 text blobs** for common API-key/token formats, private-key
  headers and high-entropy credential assignments. The remaining **261 blobs**
  were binary and contained no text-pattern scan target. No blob exceeded
  the scanner's 50 MiB per-object ceiling.
- Result: **zero matching patterns** in reachable history.
- The current working tree scan covered **397 text files** and also found
  zero matching patterns.

This is a signature-based scan, not proof that every possible secret format
or encoding is absent. It does not replace credential-owner confirmation or
rotation of any credential independently known to have been committed.

## Verification results

### Tests and runtime checks

- Full backend test suite: **118 passed, 0 failed**.
- Test run reported **1,241 warnings**, primarily existing SQLAlchemy
  `datetime.utcnow()` deprecations, plus the existing Starlette/httpx
  deprecation notice.
- A clean temporary Python 3.14.6 environment installed
  `backend/requirements-dev.txt`; `pip check` and imports succeeded. The
  temporary environment was removed after the check.
- Actual local Uvicorn HTTP smoke test, using a temporary copy of
  `phytostress.db`:

  | Request | Result |
  |---|---|
  | `GET /api/health/live` | 200 `{"status":"ok"}` |
  | `GET /api/health/ready` | 200 `{"status":"ready"}` |
  | `GET /api/health` | 200 `{"status":"ok","database":"connected"}` |
  | `GET /api/plants?page=1&page_size=1` | 200 with a plant result |

- Focused tests also exercise generic readiness failures, missing schema/data,
  production proxy-CIDR validation, rate-limit responses and headers,
  preflight bypass, and trusted-proxy address parsing.
- The HTTP smoke test was local only. No Render deployment, browser test,
  frontend build, or Vite-to-FastAPI proxy request was performed. No frontend
  file was changed; Node.js/npm were unavailable on the current PATH.

### Production configuration and CORS

The following must be provided explicitly for production:

| Setting | Requirement |
|---|---|
| `ENVIRONMENT` | `production` |
| `DEBUG` | `false` |
| `DATABASE_URL` | Explicit SQLite URL pointing to the mounted persistent disk, e.g. `sqlite:////var/data/phytostress.db` |
| `CORS_ORIGINS` | One or more exact approved frontend origins; no wildcard, path, query, credentials or trailing slash |
| `TRUSTED_PROXY_CIDRS` | One or more verified ingress CIDRs; the application rejects an unset value in production |

The Render ingress CIDRs and final frontend/API hostnames remain operator
inputs. Use Uvicorn with `--no-proxy-headers` so the application, rather than
an additional implicit Uvicorn proxy-trust layer, validates the immediate
peer before interpreting forwarded addresses. Do not configure trusted
forwarded addresses as `*`.

The existing CORS tests passed as part of the full suite. Production CORS was
not weakened. The production settings tests use a documentation-only
placeholder network to verify validation; that placeholder is **not** a
Render range and must not be deployed.

### Database and research-data integrity

- Canonical `phytostress.db` SHA-256:
  `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`
- Read-only SQLite `PRAGMA integrity_check`: `ok`.
- The database still has 17 tables, with these row counts:

  | Table | Rows | Table | Rows |
  |---|---:|---|---:|
  | `alembic_version` | 1 | `import_audits` | 1 |
  | `pathways` | 110 | `plants` | 30 |
  | `protein_interactions` | 489 | `protein_sequences` | 46 |
  | `protein_structures` | 60 | `research_papers` | 60 |
  | `stress_conditions` | 21 | `target_genes` | 75 |
  | `tf_families` | 23 | `tf_identifiers` | 92 |
  | `tf_paper_associations` | 63 | `tf_pathway_associations` | 121 |
  | `tf_stress_associations` | 89 | `tf_target_associations` | 76 |
  | `transcription_factors` | 63 | | |

- The biological source roots still contain **864 files** and **207,905,575
  bytes**. Their computed manifest SHA-256 is
  `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`,
  matching the Phase 8F baseline.
- Both original HTML prototype copies remain 78,038 bytes with SHA-256
  `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.
- The workbook and JSON fixtures were not written by this work. Their
  observed current fingerprints are:
  - `data/raw/Transcription factors regulating plant stress (1).xlsm`:
    27,923 bytes; SHA-256
    `9c128717a4a6aad9f9c2abf992f620cd0c69120cf4e0e3745e4fb1059cc39c6d4`.
  - `data/raw/prototype_63_records.json`: 67,975 bytes; SHA-256
    `5ba11e541a405acc3ecff2283079598adeee26afc7619779c8106ef51ed7e9d9`.
  - `data/test/test_records.json`: 5,122 bytes; SHA-256
    `7a9be95e2950f821f0d9437ebf58a9d5edb4ea282335f81a2bd33b15667528a6`.
- No migrations were created or run. The server smoke test used and then
  removed a temporary database copy; it did not open the canonical database
  for writes.

### Git preservation

At Phase 8G start, the recorded status had 151 paths: 62 staged, 50
unstaged and 39 untracked. After the approved Phase 8G implementation, but
before adding this report, read-only status showed 156 paths: **62 staged,
51 unstaged and 43 untracked**. The increase consists of Phase 8G working-tree
implementation/documentation files; no Git staging command was run and the
staged-path count remains 62.

Git commands through the default PATH initially failed with a
`BUG (fork bomb)` error. Status and both whitespace checks were then run
successfully using the installed Git-for-Windows core executable with
inherited Git configuration overrides removed. Both `git diff --check` and
`git diff --cached --check` passed. A post-report status check is recorded in
the completion summary outside this document because this report itself is
untracked.

No staging, unstaging, commit, push, merge, reset, stash, rebase or history
rewriting was performed. No deployment or external provider connection was
attempted.

## Limitations and remaining blockers

1. **Trusted proxy configuration:** Production will not start until the owner
   supplies the actual verified ingress CIDRs. The Phase 8E placeholder
   command/configuration must be reconciled with `--no-proxy-headers` and the
   required `TRUSTED_PROXY_CIDRS` before any service is configured.
2. **Single-instance rate limiting:** In-memory state resets on restart and
   does not coordinate across instances. It is suitable only as a
   conservative single-instance control, not a distributed quota or DDoS
   defense. High unique-client churn can evict older buckets within the
   configured memory bound.
3. **Request and query bounds:** Rate limiting does not replace request-size
   or query-size limits. As identified in Phase 8F, page size and search result
   counts are capped, but page offsets and some text filters/search terms do
   not have explicit maximums. GET-only API routes do not accept normal
   request bodies.
4. **Public access and data rights:** API endpoints remain anonymous and
   publicly callable. Authentication was not added. The scientific data
   redistribution and public-exposure approvals identified in Phase 8F remain
   unresolved.
5. **Deployment isolation:** This phase did not create an allowlisted
   deployment source or alter Git tracking. The existing repository still
   contains historical research data and database artifacts; `.gitignore`
   does not remove already-tracked material.
6. **Platform verification:** The pinned environment and HTTP smoke test were
   verified on Windows/Python 3.14.6 only. Linux/Render compatibility and
   the configured production disk path remain unverified. Frontend build,
   browser console and Vite proxy testing were not repeated.
7. **Dependency artifact integrity:** Versions are pinned, but requirements
   do not yet include package hashes. A Linux clean install and release-time
   dependency advisory review remain appropriate before deployment.
8. **Secret scan scope:** No common patterns were found in reachable text
   history or the current text tree, but pattern-based scanning can miss
   unknown formats, encrypted values and secrets not recognizable by the
   selected signatures.

## Recommended remediation sequence

1. Have the deployment owner confirm the approved frontend/API hosts,
   persistent-disk path, supported Python patch version and actual ingress
   CIDRs. Do not deploy the example CIDR.
2. Run a clean Linux install and the backend suite from the pinned runtime and
   development requirements. Consider adding package hashes before release.
3. Confirm the deployment command disables Uvicorn proxy-header rewriting and
   verify forwarded-address handling through the real approved ingress.
4. Approve redistribution/public exposure of the curated dataset and select
   the already proposed minimal deployment-source approach before connecting
   any repository or publishing an artifact.
5. Review the public rate/query limits against the intended traffic and
   operational budget; decide whether the single-instance limiter is
   sufficient for the initial launch.
6. After those decisions, request a separate phase for deployment
   configuration. No Phase 8H work was started.

## Files changed in Phase 8G

- `.python-version`
- `README.md`
- `backend/.env.example`
- `backend/app/config.py`
- `backend/app/main.py`
- `backend/app/rate_limit.py` (new)
- `backend/app/routers/health.py` (new)
- `backend/requirements.txt`
- `backend/requirements-dev.txt` (new)
- `backend/tests/test_cors_config.py`
- `backend/tests/test_health_and_rate_limit.py` (new)
- `docs/phase8G_security_remediation_report.md` (this report)

No frontend, database, research asset, migration or Git ignore/tracking file
was intentionally changed.
