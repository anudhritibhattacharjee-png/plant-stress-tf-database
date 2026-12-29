# Plant Stress TF Atlas — Phase 10.48 Final Project Handover

**Phase:** 10.48 — Final Project Handover, Release Blocker Register and Production-Readiness Closure
**Phase date:** 31 December 2026
**Project:** Plant Stress TF Atlas
**Workspace:** `C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\anudhritibhattacharjee-png-animated-spoon`
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`
**HEAD:** `66347627c9deabef39a2dc198a0e02d268e4e340` (`66347627`)
**Final verdict:** B — IMPLEMENTATION COMPLETE, EXTERNAL RELEASE BLOCKED

This document consolidates Phases 10.38–10.47. It does not claim production readiness or deployment. No production deployment, infrastructure change, production environment-variable change, DNS/Tunnel/ingress change, or production database operation was performed.

---

## 1. Project overview

Plant Stress TF Atlas is a Python/FastAPI backend with a React/Vite frontend. The backend serves transcription-factor, sequence, structure, interaction, paper, pathway, and related data from SQLite. The frontend renders catalogue, profile, structure, STRING-network, and Cytoscape views. Phases 10.38–10.47 added HMAC-SHA256 gateway authentication, fail-closed enforcement, a Redis-backed nonce abstraction with a Redis adapter, pre-authentication rate limiting, request-body size limits, health-liveness exemption, a Cloudflare Worker gateway implementation, and backend/Worker contract tests.

The project is at implementation and local-test completeness. External release remains blocked by isolated Redis, Worker deployment/secrets/route, live Render/Cloudflare verification, authorized production backup/restore, ingress/trusted-proxy verification, staging end-to-end acceptance, and separate authorization for Q8LFV3/448 AlphaFold regeneration.

---

## 2. Final repository baseline

- Workspace: `C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\anudhritibhattacharjee-png-animated-spoon`
- Branch: `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`
- HEAD: `66347627c9deabef39a2dc198a0e02d268e4e340` (`66347627`)
- Upstream `origin/anudhritibhattacharjee-png-phase-6-5-backend-cleanup`: `66347627c9deabef39a2dc198a0e02d268e4e340` (matches HEAD)
- Git status: **123 unstaged (4 added, 85 modified, 34 deleted), 76 untracked, 0 staged**
- Comparison with Phase 10.47: 123/75/0 before this document; final count 123/76/0 after adding this handover document. The only additions are the four Worker files under untracked `worker/` and this new `docs/PHASE_10_48_FINAL_PROJECT_HANDOVER.md`.
- No `git add`, `git add -A`, `commit`, `push`, `reset`, `clean`, `stash`, `checkout`, or amend was used.
- No untracked file was deleted, overwritten, or discarded.
- Pre-existing user modifications preserved, including the 123 unstaged entries.

### Worker files

- `worker/package.json` — isolated Node test script (`node --test test/`), no runtime dependencies.
- `worker/src/canonical.js` — canonical request, SHA-256 body hash, HMAC-SHA256, CSPRNG nonce, Unix timestamp, backend-compatible header.
- `worker/src/index.js` — fetch handler: `CF-Connecting-IP` visitor IP, current-key signing, exact path/query/body forwarding, header stripping, 1 MiB limit, 503/502 fail-closed, one-hop 307/308 re-signing, previous-key helper.
- `worker/test/worker.test.js` — 16 isolated tests using `node:crypto` independently of the Worker's Web Crypto.

### Protected frontend files

- `frontend/src/pages/TranscriptionFactorProfile.jsx` — pre-existing unstaged modifications (20 insertions/3 deletions) for the STRING-network integration; **not modified in Phase 10.48**.
- `frontend/src/styles/global.css` — pre-existing unstaged modifications (203 insertions/0 deletions) for STRING-network styles; **not modified in Phase 10.48**.
- `frontend/src/components/StringNetworkSection.jsx` — untracked new file; **not modified in Phase 10.48**.
- `frontend/src/data/stringNetwork.js` — untracked new file; **not modified in Phase 10.48**.

### Other preservation checks

- `render.yaml` — unmodified; `git diff` clean; line 7 remains `healthCheckPath: /api/health`.
- No staged changes (`git diff --cached` empty).
- No secrets accidentally committed or exposed: the Worker reads secrets from environment bindings and contains no logging of secrets; Worker test values are deterministic test-only constants, not production credentials. No new `.env` or secret file was created. The pre-existing deletion of `backend/.env` and modification of `backend/.env.example` remain part of the preserved working tree.

---

## 3. Implementation summary

Source implementation is distinct from external deployment.

### Backend APIs and database integration

- FastAPI application under `backend/app`, routers, schemas, services, and SQLAlchemy models.
- Local/test database: `phytostress.db`, 786,432 bytes, SHA-256 `EA29890C159F54AD592DFF970817E86A25734C409714F5F63C6BCF2F4B0A771B` (unchanged in Phase 10.48).
- Production path referenced by configuration: `/opt/render/project/src/phytostress.db` (not accessed).
- API endpoints, pagination, filtering, imports, validators, and structure-asset handling are implemented and covered by the local suite.

### Frontend functionality

- React/Vite SPA with catalogue, profile, structure, STRING network, Cytoscape, and related views.
- Protected frontend files contain pre-existing STRING-network integration; no Phase 10.48 changes.
- Frontend tests: 17/17. Production build succeeds: 44 modules, `index-Cj6BXxs2.js` 257.43 kB (78.72 kB gzip), CSS 36.16 kB (6.89 kB gzip), `index.html` 0.60 kB.

### HMAC-SHA256 authentication

- Raw ASGI `HMACAuthMiddleware` in `backend/app/auth.py`.
- Canonical request: `METHOD\nPATH\nQUERY\nVISITOR_IP\nTIMESTAMP\nNONCE\nBODY_HASH`.
- Auth header: `PHYTO-GW key-id=...,ts=...,nonce=...,sig=...,ip=...`.
- SHA-256 body hash, HMAC-SHA256 signature, constant-time comparison, key ID validation, timestamp skew (300s default), nonce replay rejection, previous-key rotation, fail-closed behavior, no secret leakage.

### Fail-closed gateway authentication

- Missing/malformed headers, unknown key IDs, invalid signatures, stale timestamps, replayed nonces, and nonce-store failures return 401/503 rather than allowing through.
- Unauthenticated `/api/*` requests are subject to a pre-authentication peer-IP limiter; forwarded headers are not trusted before authentication.

### Shared nonce-store abstraction

- `NonceStore` ABC, `InMemoryNonceStore` (thread-safe, TTL), `RedisNonceStore` (`SET NX EX`, TTL, key prefix `phytostress:nonce:`, 5s timeouts, 503 on failure), and `create_nonce_store`.
- Production configuration requires a nonce-store URL; development/test can use in-memory.

### Redis nonce-store adapter

- Redis client integration with lazy import, connection/timeout handling, and fail-closed behavior.
- Real Redis connectivity is **not verified**; the 21/21 Redis tests use fake/failing/timeout clients.

### Pre-authentication rate limiting

- Direct peer-IP limiter for unauthenticated API requests (500/60s defaults), skipped when a `PHYTO-GW` header is present, not trusting forwarded headers before authentication.
- Authenticated requests use the downstream rate limiter with the authenticated client identity.

### Request-body size limits

- Backend `MAX_REQUEST_BODY_BYTES` default 1,048,576 bytes with incremental buffering and 413 responses.
- Worker-side configurable limit (default 1 MiB) with 413 before upstream forwarding.

### Health endpoint behavior

- `/api/health/live`: HMAC-exempt, no database access, minimal `{"status":"ok"}`, still health-rate-limited.
- `/api/health` and `/api/health/ready`: require HMAC.
- `render.yaml` currently points at `/api/health`, which conflicts with unauthenticated platform checks; correction to `/api/health/live` is proposed but not applied.

### Cloudflare Worker source

- Implemented and locally tested, not deployed.
- Uses `CF-Connecting-IP` as visitor IP, fails closed if absent, signs with the current key from bindings, forwards exact path/query/body, strips hop-by-hop/client auth/CF headers, supports one-hop redirect re-signing, and supports previous-key signing.
- Wrangler/Cloudflare tooling is not installed; no Worker, secret, route, DNS, or Tunnel was created.

### Backend/Worker canonical-signature compatibility

- Cross-language check with deterministic inputs produced an identical header and signature (`7714869067bfe6b0406319e097fc5a8287f3e907dc6a741dc4f6435600cf0ba2` for the documented test vector).
- 14 backend contract tests plus 16 Worker tests cover accept/reject/rotation/replay/redirect/body/fail-closed behavior.

### CORS and rate limiting

- CORS middleware with exact configured origins; OPTIONS preflight bypasses HMAC and is handled by CORS.
- Rate limits: API 120/60s, health 240/60s, pre-auth 500/60s by peer IP (defaults), in-process per-instance state (not distributed).
- In-memory rate-limit state resets on restart and is not shared across instances/workers; this is a known limitation unless externalized.

---

## 4. Security architecture

- **Canonical string:** seven newline-separated fields, exact order, no sorting, deduplication, percent-decoding, re-encoding, or path/query normalization. Method is uppercased. UTF-8 behavior matches the backend.
- **Signing:** HMAC-SHA256 over the canonical UTF-8 string using the key secret; lowercase hex signature; body hash is SHA-256 over the exact raw body bytes.
- **Key rotation:** current key plus optional previous key ID/secret; the backend accepts both during rotation. The Worker uses the current key from bindings; rotation is coordinated by deploying the new Worker binding while the backend still accepts the previous key.
- **Nonce:** cryptographically secure per request; backend stores it atomically with TTL; duplicate submission is rejected. Shared Redis storage is required for multi-instance replay protection.
- **Fail-closed:** missing secrets/IP/config, nonce-store failure, upstream failure, and oversized bodies return 503/413/502 rather than forwarding unauthenticated or unverified traffic.
- **Secrets:** environment/Worker secret bindings only; never hardcoded, logged, or placed in error responses. The handover documents variable names only.
- **Trusted proxy:** the backend requires validated `TRUSTED_PROXY_CIDRS` in production and must not trust arbitrary forwarded headers. The Worker supplies a signed visitor IP from the Cloudflare request context; direct origin access must be restricted so that context is trustworthy.
- **Body limits:** backend 1 MiB incremental limit with 413; Worker default 1 MiB with 413 before forwarding.
- **Health:** liveness is HMAC-exempt and DB-free; readiness/health require HMAC. This separation prevents unauthenticated database checks while keeping platform liveness available.
- **Rate limiting:** per-process fixed windows by authenticated client (or peer IP pre-auth); not distributed; resets on restart; known limitation for multi-instance deployments.

---

## 5. Test evidence

Commands run from the repository root unless noted:

- Backend: `python -m pytest backend/tests -q`
- Worker: `npm test` in `worker/`
- Frontend: `npm test` and `npm run build` in `frontend/`

Latest results:

| Suite | Result |
|---|---|
| Full backend | **276 passed, 1 skipped, 2 failed** (33.28s) |
| Focused auth | 71/71 |
| Focused fake-Redis adapter | 21/21 |
| Backend Worker contract | 14/14 |
| CORS | 16/16 |
| Health/rate-limit | 12/12 |
| Focused security total | 134 passed |
| Worker isolated | **16/16 passed** |
| Worker/backend cross-language canonical/signature | MATCH |
| Frontend tests | **17/17 passed** |
| Frontend production build | Success (44 modules; 257.43 kB JS / 78.72 kB gzip; 36.16 kB CSS / 6.89 kB gzip) |

No new regressions were introduced. The two backend failures are pre-existing historical CDF3/AlphaFold failures (section 6). The Worker test defects found during Phase 10.47 (body-limit boundary, unawaited `response.text()`, redirect mock index) were test defects, fixed, and re-run green; they were not implementation defects.

---

## 6. Known defects and historical failures

1. **CDF3 structure/sequence concordance:** `test_sequence_to_structure_residue_concordance` fails for TF #5 `CDF3_8413b` rank 1: the PDB has 437 C-alphas while the sequence has 448 AA.
2. **AlphaFold validator:** `test_all_validators_pass_against_isolated_database` fails because `validate_alphafold` reports errors #41–45, all “437 C-alphas vs 448 AA” for the same record.
3. These are historical and out of scope for this phase. They require separate authorization for Q8LFV3/448 structure regeneration/import and validation. No scientific data was regenerated or modified.
4. Known non-defect limitations: in-process rate-limit state is not distributed; Worker/Wrangler runtime and live deployment are unverified; real Redis is unverified; production backup/restore is unverified.

---

## 7. Infrastructure status

- **Real Redis:** not available. No binary, Docker, service, environment variable, config, or open localhost port (6379/6380). `redis-py 5.2.1` is client-only. REAL REDIS CONNECTIVITY NOT VERIFIED.
- **Cloudflare:** no account/CLI/tooling access; no Worker, secret, route, DNS, or Tunnel. Wrangler is not installed. Live configuration NOT VERIFIED.
- **Render:** no dashboard/CLI/credentials; live status, exposure, disk, health, environment variables, trusted proxy, and ingress NOT VERIFIED. `render.yaml` is repository intent only and remains on `/api/health`.
- **Staging:** no staging endpoint, credentials, isolated Redis, or Worker deployment. Staging E2E NOT RUN.
- **Production:** no deployment, no environment changes, no DNS/Tunnel/ingress changes, no database access.
- **Local database:** unchanged; 786,432 bytes, SHA-256 `EA29890C159F54AD592DFF970817E86A25734C409714F5F63C6BCF2F4B0A771B`.

---

## 8. Database recovery status

- Production SQLite `/opt/render/project/src/phytostress.db`: not accessed, backed up, restored, migrated, or modified. No backup authorization or access was provided.
- Backup/integrity/restore/rollback: **NOT VERIFIED.** A verified backup is not claimed.
- Prepared procedure: consistent online backup via `sqlite3 .backup` (or `VACUUM INTO`; not a live file copy) → SHA-256 → `PRAGMA integrity_check` (expect `ok`) → per-table counts (read-only live comparison only with separate approval) → isolated restore → schema/data/read-only smoke verification → optional isolated backend smoke with `DATABASE_URL` pointing only at the copy.
- Rollback: stop service, move live DB aside, restore verified backup, restart, verify liveness/ready, retain backup and pre-restore file, delete only after owner confirmation; if the backup fails integrity, do not restore.
- Required owner actions: explicit backup authorization; Render shell/exec or persistent-disk access; maintenance window or approved online backup; no writes/migrations; separate approval for restore/replace; no secret printing.
- Path note: `render.yaml` uses `/opt/render/project/src/phytostress.db`, while the Phase 8E plan recommended `/var/data/phytostress.db`. The owner must confirm the actual mounted disk path and reconcile the documented path with `DATABASE_URL`.

---

## 9. Release blocker register

### BLOCKER 1 — Real isolated Redis service and real-client verification

- **Why it matters:** shared nonce storage is required for cross-instance replay protection; production configuration requires a nonce-store URL; in-memory fallback would allow replay across instances and must not be used in production.
- **Current evidence:** no Redis binary/Docker/service/env/config; localhost 6379/6380 closed; `redis-py 5.2.1` client-only; 21/21 fake-client adapter tests pass.
- **What is missing:** isolated Redis, real-client integration, noeviction/memory policy, secret URL, real connectivity/timeout/outage tests.
- **Exact owner action:** provision isolated Redis reachable only by the backend; configure auth/TLS and `maxmemory-policy noeviction` or sufficient memory; provide `HMAC_NONCE_STORE_URL` via a secret; run real-client tests.
- **Required access/authorization:** infrastructure provisioning and network access; explicit owner authorization; isolated (non-production) Redis; never production Redis/credentials.
- **Acceptance criteria:** PING; `SET NX EX` success/failure; duplicate rejection; concurrent duplicates exactly one success; TTL expiry; cross-instance shared nonce; 5s timeout → 503; outage → 503; credentials absent from logs/outputs.
- **Blocks:** staging and production acceptance.

### BLOCKER 2 — Cloudflare Worker staging deployment, secret bindings, isolated API route

- **Why it matters:** the Worker is the intended edge gateway/TLS/ingress component and must hold signing secrets without exposing them; an isolated route prevents accidental production traffic.
- **Current evidence:** four Worker source/test files; 16/16 isolated tests; cross-language MATCH; Wrangler not installed; nothing deployed; no Cloudflare credentials/route/secrets.
- **What is missing:** Wrangler/Cloudflare tooling, account/credentials, staging secrets, isolated non-production route, explicit staging deployment authorization, non-production verification.
- **Exact owner action:** explicitly authorize staging deployment; provide Cloudflare credentials, staging-only secrets, and an isolated route; provide/install Wrangler or CI; deploy only to the isolated route; verify non-production destination.
- **Required access/authorization:** Cloudflare account/CLI or CI; owner authorization; staging-only secrets; isolated route; positive non-production verification.
- **Acceptance criteria:** Worker deployed only to the isolated route; secret bindings configured; 14-scenario staging E2E passes; no secrets in logs/responses; rollback/removal path validated.
- **Blocks:** staging gateway acceptance and production gateway release.

### BLOCKER 3 — Render health-check correction `/api/health` → `/api/health/live` (owner-authorized)

- **Why it matters:** `/api/health` requires HMAC and returns 401 to unauthenticated platform checks, which can mark the service unhealthy or block deployment; `/api/health/live` is HMAC-exempt, DB-free, minimal, and health-rate-limited.
- **Current evidence:** `render.yaml` line 7 is `/api/health`; `git diff` clean; no owner authorization for the one-line change.
- **What is missing:** explicit authorization for the exact repository change and application via Render; live verification.
- **Exact owner action:** authorize the exact one-line patch and apply it via Render configuration/deploy; verify live `/api/health/live` 200 unauthenticated and `/api/health` still 401 without a signature.
- **Required access/authorization:** Render dashboard/CLI or CI; explicit owner authorization for this exact change; no other `render.yaml` changes.
- **Acceptance criteria:** live liveness 200 without HMAC; protected health still requires HMAC; Render reports healthy; diff contains only the approved line.
- **Blocks:** staging/deployment reliability and production release.

### BLOCKER 4 — Render environment-variable and backend configuration verification

- **Why it matters:** production validation requires active HMAC keys and a nonce-store URL; missing values cause validation failure or fail-closed 503. `TRUSTED_PROXY_CIDRS`, `CORS_ORIGINS`, and `DATABASE_URL` must be correct.
- **Current evidence:** no dashboard/CLI/credentials; `render.yaml` shows some keys with `sync: false` and omits HMAC key/nonce URL/trusted proxy/CORS concrete values; live state unverified.
- **What is missing:** read-only live inspection, secret-based values, confirmation of names/presence, documented trusted-proxy CIDRs, CORS origins, and database path.
- **Exact owner action:** inspect Render read-only; set secrets for HMAC keys/previous keys/nonce URL; configure `TRUSTED_PROXY_CIDRS` with documented guidance, `CORS_ORIGINS`, and `DATABASE_URL`; verify production startup and signed health/readiness.
- **Required access/authorization:** Render dashboard/CLI or CI; secret management access; owner authorization; no plaintext secrets in the repository.
- **Acceptance criteria:** app starts in the target environment; signed health/ready 200; unsigned requests 401; nonce-store failure 503; rate limiting uses trusted client identity; no secrets in logs/errors.
- **Blocks:** staging and production acceptance.

### BLOCKER 5 — Persistent SQLite disk verification

- **Why it matters:** SQLite data must live on durable, non-ephemeral storage; multi-instance scaling would corrupt/share semantics incorrectly; snapshots are not a substitute for a tested backup.
- **Current evidence:** `render.yaml` sets `DATABASE_URL=sqlite:////opt/render/project/src/phytostress.db`; live disk mount/attachment/single-instance configuration unverified; Phase 8E recommended `/var/data/phytostress.db`, creating a path reconciliation item.
- **What is missing:** confirmation of the attached persistent disk, actual mount path, single-instance constraint, non-ephemeral behavior, and reconciliation with `DATABASE_URL`/documentation.
- **Exact owner action:** inspect Render disk/service configuration; confirm the disk is mounted at the path used by `DATABASE_URL`; reconcile `/opt/render/project/src/phytostress.db` vs `/var/data/phytostress.db`; confirm single-instance deployment and backup coverage.
- **Required access/authorization:** Render dashboard/CLI; owner authorization; no database modification.
- **Acceptance criteria:** data persists across restart/redeploy; app reads the durable path; single instance enforced; backup/restore plan covers the confirmed path; no multi-instance SQLite sharing.
- **Blocks:** staging and production acceptance.

### BLOCKER 6 — Authorized production database backup, integrity verification, isolated restore, and rollback rehearsal

- **Why it matters:** without a verified backup/restore/rollback, there is no tested recovery point and production data is not demonstrably protected.
- **Current evidence:** no production access/authorization; production untouched; local DB hash/size unchanged; checklist prepared.
- **What is missing:** explicit authorization, shell/disk access, maintenance window, execution, isolated restore, schema/data verification, read-only app smoke, rollback rehearsal.
- **Exact owner action:** authorize a fresh production read backup; provide access; execute the checklist; restore to an isolated location; verify schema/counts/read-only access; rehearse rollback; document RPO/RTO.
- **Required access/authorization:** explicit backup authorization; Render shell/exec or persistent-disk access; maintenance window or approved online backup; separate approval for any restore/replace; no secret printing.
- **Acceptance criteria:** checksum match; `integrity_check` ok; table counts verified (read-only live comparison with approval); isolated restore application-readable; rollback rehearsed; documented recovery objectives; no migration/replacement without separate approval.
- **Blocks:** production release (staging can use a copy/rehearsal).

### BLOCKER 7 — Backend ingress restriction and trusted proxy/client-IP verification

- **Why it matters:** direct origin access can bypass edge policy/rate limits; correct client identity is required for rate limiting and trust; production requires valid `TRUSTED_PROXY_CIDRS`.
- **Current evidence:** no live access; documentation reports no verified Render ingress CIDRs/client-IP contract; app fails closed without valid production CIDRs; Worker supplies a signed IP from the Cloudflare context.
- **What is missing:** documented ingress/trust contract, Cloudflare-only/WAF/mTLS or equivalent restriction, `TRUSTED_PROXY_CIDRS` configuration, spoofed-header tests, monitoring.
- **Exact owner action:** obtain documented Render/Cloudflare ingress guidance; restrict origin access; configure trusted proxy CIDRs; test direct access, forwarded-header spoofing, and signed requests; monitor.
- **Required access/authorization:** Render/Cloudflare/network access; owner authorization; security review.
- **Acceptance criteria:** direct origin access blocked or appropriately authenticated; signed requests accepted with correct IP; spoofed forwarded headers ignored; rate limiting per client; fail-closed behavior preserved.
- **Blocks:** production release (and staging if the origin is exposed).

### BLOCKER 8 — Fourteen-scenario staging end-to-end gateway acceptance

- **Why it matters:** proves the real topology (Worker + isolated Redis + staging Render) accepts/rejects exactly as specified, including rotation, outage, CORS, liveness, and readiness.
- **Current evidence:** no staging endpoint/creds/Worker deploy; E2E NOT RUN; local 16/16 Worker tests, 14/14 backend contract tests, and cross-language MATCH exist but are not staging acceptance.
- **What is missing:** staging infrastructure, isolated Redis, Worker deployment, staging secrets, execution of all 14 scenarios, production-host rejection guard.
- **Exact owner action:** provide staging infrastructure and credentials; deploy the Worker to the isolated route; run the 14-scenario matrix with staging-only secrets; stop on any unexpected production response.
- **Required access/authorization:** staging infrastructure/credentials; explicit staging authorization; isolated non-production resources; no production traffic.
- **Acceptance criteria:** all 14 scenarios return expected statuses; no production traffic; no secrets leaked; results reproducible; failures block release.
- **Blocks:** staging acceptance and production release.

### BLOCKER 9 — Separate authorization for Q8LFV3/448 AlphaFold structure regeneration

- **Why it matters:** clears the two historical failures (437 vs 448) and restores structure/sequence concordance and validator green status.
- **Current evidence:** pre-existing failures; no Q8LFV3/448 structure/PDB/asset in the workspace; regeneration/import not authorized; no unrelated data changed.
- **What is missing:** owner authorization, regeneration/import plan, validation of 448 AA vs structure/PDB, full-suite rerun.
- **Exact owner action:** authorize regeneration/import/deploy as appropriate; validate concordance; rerun validators and full backend suite.
- **Required access/authorization:** explicit owner authorization; any required source/data/compute access; no unauthorized data modification.
- **Acceptance criteria:** sequence/structure concordance passes or a documented justified exception; validators pass; full suite has no new failures; unrelated data unchanged.
- **Blocks:** release acceptance (not a security/infrastructure blocker, but prevents a green suite).

---

## 10. Staging deployment runbook (cannot accidentally target production)

Every action marked **[AUTHORIZATION REQUIRED]** requires separate explicit owner approval. Do not execute this runbook without the prerequisites and approvals.

1. **Infrastructure prerequisites.** Confirm isolated Redis, staging Render service/disk (if applicable), Cloudflare account/route, secret manager, staging-only credentials, and explicit staging authorization. **[AUTHORIZATION REQUIRED]** Verify every target is non-production before use; reject any host/URL containing production markers or matching production identifiers.
2. **Isolated Redis verification.** **[AUTHORIZATION REQUIRED]** Connect with credentials from the secret manager (never printed). Run PING, `SET NX EX`, duplicate rejection, concurrency (one success), TTL expiry, cross-instance sharing, timeout/outage → 503, and credential non-exposure. Use an isolated test namespace/keys. Confirm `noeviction` or sufficient memory.
3. **Staging Worker deployment prerequisites.** **[AUTHORIZATION REQUIRED]** Install/provide Wrangler or CI; confirm source, environment bindings, and isolated route. Set staging secrets (current/previous key ID/secret, API origin, nonce URL) via the secret manager. Dry-run/config validation only; do not deploy to production. Verify the destination is non-production.
4. **Render staging configuration.** **[AUTHORIZATION REQUIRED]** Configure a staging service (separate service/account/alias if possible) with staging database/state, staging environment variables via secrets, and the approved health path if authorized. Do not reuse production credentials or data. Confirm no production aliases/routes point to staging changes.
5. **Environment-variable configuration.** Use variable names only in documentation/runbooks: `ENVIRONMENT`, `DEBUG`, `DATABASE_URL`, `API_V1_PREFIX`, `CORS_ORIGINS`, `TRUSTED_PROXY_CIDRS`, `HMAC_KEY_ID`, `HMAC_KEY_SECRET`, `HMAC_PREVIOUS_KEY_ID`, `HMAC_PREVIOUS_KEY_SECRET`, `HMAC_TIMESTAMP_SKEW_SECONDS`, `HMAC_NONCE_STORE_URL`, `MAX_REQUEST_BODY_BYTES`, `PRE_AUTH_RATE_LIMIT_REQUESTS`, `PRE_AUTH_RATE_LIMIT_WINDOW_SECONDS`. Store secrets in the secret manager; never commit/print values. **[AUTHORIZATION REQUIRED]** Set per-environment values.
6. **Health-check verification.** **[AUTHORIZATION REQUIRED]** Verify `/api/health/live` returns 200 without HMAC and no DB access; `/api/health` and `/api/health/ready` return 401 without a signature and 200 with a valid signature; Render health configuration matches the approved path (currently `/api/health` in `render.yaml`; correction pending authorization). Confirm rate limits do not cause false unhealthy results.
7. **Backend ingress restriction.** **[AUTHORIZATION REQUIRED]** Restrict the origin to Cloudflare/WAF/mTLS or the approved mechanism; configure `TRUSTED_PROXY_CIDRS` with documented guidance; test direct access, forwarded-header spoofing, signed requests, and fail-closed behavior. Do not guess CIDRs or trust arbitrary headers.
8. **Fourteen staging E2E scenarios.** **[AUTHORIZATION REQUIRED]** Run: valid signed GET; valid signed POST; invalid signature; expired timestamp; replayed nonce; altered path; altered query; altered body; altered visitor IP; previous-key rotation; Redis unavailable; CORS OPTIONS; unauthenticated liveness; signed readiness. Expected: 200/2xx for valid/rotation/OPTIONS/liveness/ready-signed; 401 for invalid/stale/replay/altered path/query/body/IP; 503 for Redis unavailable; 200 for unauthenticated liveness. Use staging-only secrets and isolated Redis namespace; reject production hosts; stop on unexpected production responses. Do not substitute unit tests for staging acceptance.
9. **Database backup and restore verification.** **[AUTHORIZATION REQUIRED]** If production/staging data is involved, use the section 8 checklist: consistent online backup, SHA-256, integrity_check, counts, isolated restore, schema/data/read-only smoke, rollback rehearsal. Do not restore into production. For staging, use an isolated copy and mark results as staging-only.
10. **Full regression testing.** Run `python -m pytest backend/tests -q` (expected 276 passed, 1 skipped, 2 known historical failures), Worker `npm test` (16/16), frontend `npm test` (17/17), and `npm run build` (success). Investigate any new failure; do not alter historical data or regenerate AlphaFold without separate authorization.
11. **Production deployment prerequisites.** All staging acceptance and blocker closure items complete; production backup/restore/rollback verified or explicitly waived with owner risk acceptance; ingress/trusted proxy verified; secrets configured; monitoring/rollback ready; maintenance window and on-call confirmed. **[AUTHORIZATION REQUIRED]**
12. **Explicit production deployment approval gate.** **[AUTHORIZATION REQUIRED]** Named owner approval with a checklist sign-off covering each blocker, evidence links, rollback plan, and production target verification. No deployment without this gate. Staging success does not imply production authorization.
13. **Post-deployment monitoring and rollback criteria.** Monitor health/liveness, readiness, auth 401/503 rates, latency, error rates, Redis connectivity/latency/evictions, SQLite integrity/lock/IO, and application errors. Roll back if error/latency/auth-failure thresholds are exceeded, integrity checks fail, or unauthorized access/signatures are observed. Rollback procedure: stop/shift traffic, restore the verified backup or previous artifact if data integrity is at risk, retain logs/backups, verify, and communicate. **[AUTHORIZATION REQUIRED]** for any production restore/replace.

---

## 11. Production deployment approval requirements

- Every blocker in section 9 is closed with evidence, or the owner explicitly accepts the residual risk in writing.
- Staging 14-scenario E2E passes with no production traffic and no secret exposure.
- Real Redis verified (or an explicitly approved equivalent with the owner accepting the risk).
- Render/Cloudflare live configuration verified: health path, environment variables, persistent disk path, trusted proxy/ingress.
- Production backup/integrity/restore/rollback verified, or a documented, owner-approved alternative.
- Full regression has no new failures; historical CDF3 failures are either resolved or explicitly accepted with a remediation plan.
- Named production deployment approval, target verification (non-production until the gate), maintenance window, on-call, and rollback criteria.
- Separate explicit authorization for production deployment, production environment changes, DNS/Tunnel/ingress changes, and any production database operation.

---

## 12. Owner action checklist

1. Provision isolated Redis; provide `HMAC_NONCE_STORE_URL` via secret; run real-client integration. **[AUTHORIZATION REQUIRED]**
2. Explicitly authorize staging Worker deployment; provide Cloudflare credentials, staging secrets, isolated route, and non-production verification; provide Wrangler/CI. **[AUTHORIZATION REQUIRED]**
3. Explicitly authorize the exact `render.yaml` one-line health correction; apply and verify. **[AUTHORIZATION REQUIRED]**
4. Inspect and set Render environment variables via secrets; confirm `TRUSTED_PROXY_CIDRS` with documented guidance, CORS origins, and database path. **[AUTHORIZATION REQUIRED]**
5. Confirm the persistent SQLite disk, mount path, single-instance constraint, and reconciliation with `/opt/render/project/src/phytostress.db` vs `/var/data/phytostress.db`. **[AUTHORIZATION REQUIRED]**
6. Authorize and execute a fresh production backup, integrity check, isolated restore, read-only app smoke, and rollback rehearsal; separate approval for any restore/replace. **[AUTHORIZATION REQUIRED]**
7. Configure ingress restrictions and trusted proxy/client-IP verification; test direct access and spoofed headers. **[AUTHORIZATION REQUIRED]**
8. Provide staging infrastructure/credentials; run the 14-scenario E2E; do not send production traffic. **[AUTHORIZATION REQUIRED]**
9. Authorize Q8LFV3/448 AlphaFold regeneration/import and validation if clearing the two historical failures is desired. **[AUTHORIZATION REQUIRED]**
10. Provide explicit production deployment approval only after all prerequisites and evidence are complete. **[AUTHORIZATION REQUIRED]**

---

## 13. Final acceptance matrix

| Component | Classification |
|---|---|
| Backend APIs/database integration | IMPLEMENTED AND TESTED (local suite; production DB not verified) |
| Frontend functionality | IMPLEMENTED AND TESTED (17/17; build success) |
| HMAC-SHA256 authentication middleware | IMPLEMENTED AND TESTED (71/71) |
| Fail-closed gateway authentication | IMPLEMENTED AND TESTED (local; external topology not verified) |
| Shared nonce-store abstraction | IMPLEMENTED AND TESTED (local) |
| Redis nonce-store adapter | IMPLEMENTED BUT NOT EXTERNALLY VERIFIED (21/21 fake-client tests only) |
| Pre-authentication rate limiting | IMPLEMENTED AND TESTED (local) |
| Request-body size limits | IMPLEMENTED AND TESTED (backend/Worker local) |
| Health endpoint behavior | IMPLEMENTED AND TESTED (local; live Render unverified) |
| Cloudflare Worker source | IMPLEMENTED AND TESTED (16/16; not deployed) |
| Backend/Worker canonical-signature compatibility | IMPLEMENTED AND TESTED (cross-language MATCH; contract tests) |
| CORS and rate-limiting configuration | IMPLEMENTED AND TESTED (local) |
| Real isolated Redis | BLOCKED BY OWNER ACTION / NOT VERIFIED |
| Worker staging deployment, secrets, isolated route | BLOCKED BY OWNER ACTION / NOT AUTHORIZED |
| Render health-check correction | BLOCKED BY OWNER ACTION (not applied) |
| Render environment-variable/backend configuration | NOT VERIFIED / BLOCKED BY OWNER ACTION |
| Persistent SQLite disk verification | NOT VERIFIED / BLOCKED BY OWNER ACTION |
| Production backup/integrity/restore/rollback | NOT VERIFIED / BLOCKED BY OWNER ACTION |
| Backend ingress restriction/trusted proxy | NOT VERIFIED / BLOCKED BY OWNER ACTION |
| Fourteen-scenario staging E2E | NOT RUN / BLOCKED BY EXTERNAL INFRASTRUCTURE |
| Q8LFV3/448 AlphaFold regeneration | BLOCKED BY OWNER ACTION / KNOWN HISTORICAL FAILURE |
| Production deployment | NOT AUTHORIZED / NOT PERFORMED |
| CDF3_8413b 437-vs-448 and AlphaFold #41–45 | KNOWN HISTORICAL FAILURE |

No generic PASS is used where external verification is missing.

---

## 14. Final verdict

**B — IMPLEMENTATION COMPLETE, EXTERNAL RELEASE BLOCKED.**

Source implementation and local tests are complete and consistent: 276 backend passed / 1 skipped / 2 known historical failures; 16/16 Worker tests with cross-language MATCH; 17/17 frontend; successful build; protected files preserved; 0 staged; no deployment or production action. A is not awarded because external infrastructure, authorization, staging E2E, and recovery evidence are outstanding. C is not awarded because no new critical defect, security failure, data-integrity problem, or regression was found; the two failures are pre-existing CDF3/AlphaFold issues requiring separate authorization. Production acceptance by 31 December 2026 is not achievable based on actual evidence; it requires owner-provisioned infrastructure, credentials, explicit authorizations, execution, and review.

---

## 15. Explicit statement of what has NOT been deployed or verified

- Nothing has been deployed to production, staging, Cloudflare, or Render for this phase.
- No production environment variables, secrets, DNS, Tunnel, ingress, or infrastructure settings were changed.
- No production database was accessed, backed up, restored, migrated, or modified.
- No Redis was provisioned, purchased, or connected to; real Redis connectivity is not verified.
- No Cloudflare Worker, secret binding, route, DNS record, or Tunnel was created or deployed.
- No staging end-to-end test was run; the 14-scenario matrix is prepared but NOT RUN.
- No production backup/restore/rollback was performed; recovery is NOT VERIFIED.
- The two CDF3/AlphaFold failures remain open and unmodified; no AlphaFold regeneration was performed.
- The Worker is source-only and undeployed; Wrangler/Cloudflare tooling is not installed.
- `render.yaml` remains on `/api/health`; the `/api/health/live` correction is proposed but not applied.
- The protected frontend files were not modified in Phase 10.48; their pre-existing working-tree changes were preserved.