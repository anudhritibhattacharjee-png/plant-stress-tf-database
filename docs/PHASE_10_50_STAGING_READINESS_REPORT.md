# Plant Stress TF Atlas — Phase 10.50 Staging Readiness Report

**Phase date:** 28 December 2026
**Project:** Plant Stress TF Atlas
**Workspace:** `C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\anudhritibhattacharjee-png-animated-spoon`
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`
**HEAD:** `66347627c9deabef39a2dc198a0e02d268e4e340` (`6634762`)
**Upstream:** `origin/anudhritibhattacharjee-png-phase-6-5-backend-cleanup` (in sync; no ahead/behind)
**Authoritative documents:** `docs/PHASE_10_48_FINAL_PROJECT_HANDOVER.md`, `docs/PHASE_10_49_RELEASE_BLOCKER_RESOLUTION.md`
**Phase 10.49 verdict:** B — PARTIALLY READY: external dependencies or authorizations remain missing
**Phase 10.50 staging acceptance verdict:** **B — PARTIALLY READY: one or more external dependencies or approvals remain missing**
**Production acceptance:** NOT GRANTED and NOT PERFORMED; remains a separate approval gate.

No production, Redis, Cloudflare, Render, DNS, Tunnel, ingress, or infrastructure action was taken. No staging or production traffic was sent. No secrets were printed. All owner-dependent tasks were blocked because the required authorization, credential, or infrastructure dependency was absent. Independent authorized work was completed: baseline audit, static Worker inspection, local database integrity check, and full regression.

---

## 1. Repository baseline

| Item | Phase 10.50 result | Comparison |
|---|---|---|
| Workspace | Correct Phase 10.50 workspace | Matches |
| Branch | `anudhritibhattacharjee-png-phase-6-5-backend-cleanup` | Matches |
| HEAD | `66347627c9deabef39a2dc198a0e02d268e4e340` (`6634762`) | Matches expected |
| Upstream | `origin/<same branch>`, in sync | Matches |
| Staged files | 0 | Matches Phase 10.49 |
| Unstaged files | 123 (4 added, 85 modified, 34 deleted) | Matches Phase 10.49 |
| Untracked files | 77 at Task 1; 78 after this report | Phase 10.49 was 76 before its report; 77 includes the 10.49 report |
| Staged changes | None | No staging performed |
| Commits/pushes | None | No commit, push, reset, clean, stash, checkout, or amend |

**Worker source files (4):**

- `worker/package.json` (`"test": "node --test test/"`)
- `worker/src/canonical.js`
- `worker/src/index.js`
- `worker/test/worker.test.js`

**Authoritative documents:** `docs/PHASE_10_48_FINAL_PROJECT_HANDOVER.md` and `docs/PHASE_10_49_RELEASE_BLOCKER_RESOLUTION.md` both exist.

**Protected frontend file status (unchanged by this phase):**

- `frontend/src/pages/TranscriptionFactorProfile.jsx` — tracked, unstaged modified (` M`), pre-existing
- `frontend/src/styles/global.css` — tracked, unstaged modified (` M`), pre-existing
- `frontend/src/components/StringNetworkSection.jsx` — untracked (`??`), new pre-existing
- `frontend/src/data/stringNetwork.js` — untracked (`??`), new pre-existing

Their status matches Phase 10.49; no protected file was edited in Phase 10.50.

**render.yaml:** unmodified. `git diff -- render.yaml` produced no output; line 7 remains `healthCheckPath: /api/health`.

**Secret exposure:** scanned source/test/config text files for private-key blocks, AWS access-key IDs, and certificate blocks: 0 matches. Only `backend/.env.example` and `frontend/.env.example` exist (example templates, not secrets). No `.dev.vars`, `wrangler.toml`, staging credential file, or real `.env` was present. No credentials or secret values were printed. Environment variable names matching `REDIS|CLOUDFLARE|WRANGLER|RENDER|STAGING|HMAC|PHYTOSTESS` were absent.

No existing file was modified merely to make the repository clean.

---

## 2. Owner resources and approvals received

| Item | Status | Evidence / notes |
|---|---|---|
| Isolated Redis endpoint, auth/TLS, connection authorization, nonce namespace | **UNAVAILABLE / NOT AUTHORIZED / NOT VERIFIED** | No endpoint, URL, env var, config, service, or localhost listener; no explicit connection authorization |
| Cloudflare account access, Wrangler/approved CI, staging secrets, isolated route, staging deployment authorization | **UNAVAILABLE / NOT AUTHORIZED / NOT VERIFIED** | No `wrangler`, Cloudflare CLI/account, `~/.cloudflare`, secrets, route, or authorization |
| Read-only Render dashboard/CLI access, staging service/endpoint, exact health-correction authorization | **UNAVAILABLE / NOT AUTHORIZED / NOT VERIFIED** | No `render` CLI/dashboard access/staging endpoint; no approval artifact; `render.yaml` unchanged |
| Persistent disk/mount-path information, production read-backup authorization, access method, maintenance window | **NOT AVAILABLE / NOT AUTHORIZED / NOT VERIFIED** | No Render config/disk evidence or approval; production DB not accessed |
| Q8LFV3/448 regeneration authorization, valid source data, compute access | **NOT AUTHORIZED / NOT AVAILABLE / NOT VERIFIED** | No approval/source/compute evidence; no regeneration performed |

No plaintext credentials were requested or printed. Because essential dependencies are unavailable, blockers were recorded and independent authorized work continued.

---

## 3. Redis real-client evidence (Task 3 — REAL REDIS ACCEPTANCE NOT RUN)

- No isolated Redis endpoint, URL, environment variable, config file, or service was available.
- TCP 127.0.0.1 ports 6379 and 6380 are **CLOSED**; `redis-server` and `redis-cli` are **NOT FOUND**; Docker is unavailable.
- `redis-py 5.2.1` is installed as a client only.
- No PING, `SET NX EX`, duplicate rejection, concurrent duplicate handling, TTL expiration, cross-instance sharing, timeout behavior, or outage-to-503 test was run against a real server. No simulation or fake-server substitution was performed.
- The 21/21 fake-client adapter tests remain protocol-level coverage only and are not real-Redis verification.
- **Blocker:** no isolated non-production Redis, no connection authorization, and no nonce namespace were provided. Production Redis must never be used.
- **Required to unblock:** isolated authenticated/TLS non-production Redis with `noeviction`/sufficient memory, `HMAC_NONCE_STORE_URL` via secret, explicit authorization, and real-client tests.

---

## 4. Worker deployment evidence (Task 4 — NOT DEPLOYED)

Static inspection of the existing implementation:

- **Canonical request:** exactly seven newline-separated fields in backend order — `METHOD`, `PATH`, `QUERY`, `VISITOR_IP`, `TIMESTAMP`, `NONCE`, `BODY_HASH`; no path/query normalization, sorting, or deduplication. Matches `backend/app/auth.py::build_canonical_request`.
- **HMAC-SHA256:** Web Crypto `HMAC`/`SHA-256`; lowercase hex body SHA-256; header format `PHYTO-GW key-id=...,ts=...,nonce=...,sig=...,ip=...`; backend parses with `split("=", 1)` and constant-time compares.
- **Timestamp/nonce:** `unixTimestamp()` and `createNonce()` (UUID v4 or 128-bit random fallback); backend enforces 300s skew and nonce replay.
- **Visitor IP:** read from `cf-connecting-ip`; missing IP fails closed with 503 and no upstream call.
- **Body preservation:** raw body bytes forwarded; binary body byte-for-byte test passes; GET sends no body and signs the empty-body hash; 1 MiB default limit enforced before signing with 413.
- **Secret bindings:** implementation expects `HMAC_KEY_ID`, `HMAC_KEY_SECRET`, `API_ORIGIN` (optional `MAX_BODY_BYTES`); runtime bindings and secret storage are **NOT VERIFIED** (no deployment).
- **Previous-key handling:** backend supports `HMAC_PREVIOUS_KEY_ID/SECRET`; Worker signs with one configured active key. Rotation compatibility is backend-side; runtime rotation was not exercised.
- **Fail-closed:** missing config 503, missing IP 503, upstream failure 502, oversized body 413; no fallback to direct peer IP.
- **Redirect handling:** one-hop re-sign for 307/308 at the new path/query with the same method/body; no redirect loop.
- **No secret leakage:** no `console.log/error/warn/info` statements; 502 response is generic; Worker suite reports no secret leakage.
- **Tests:** 16/16 pass, including canonical order, independent HMAC/body hash, raw query preservation, binary body, previous-key signing, redirect re-sign, header stripping, fail-closed 503/502, and no-upstream-call cases.

Cloudflare access, staging-only secrets, an isolated route, and explicit staging deployment authorization were unavailable. Nothing was deployed. No Worker, secret binding, route, DNS, or Tunnel was created, and the destination could not be positively verified as non-production, so deployment was withheld.

---

## 5. Render configuration evidence (Task 5 — NOT APPLIED)

- `render.yaml` is unmodified; line 7 remains `healthCheckPath: /api/health`.
- No explicit authorization for the exact one-line correction was provided.
- Exact proposed patch (not applied):

```diff
-    healthCheckPath: /api/health
+    healthCheckPath: /api/health/live
```

- Code-level evidence (not production verification): `/api/health/live` exists and returns `{"status":"ok"}` without a DB check; `/api/health` and `/api/health/ready` perform DB/schema/data readiness checks. The HMAC middleware exempts only `/api/health/live` (and subpaths) and requires HMAC for `/api/health` and `/api/health/ready`.
- Live unauthenticated liveness 200 and protected 401/200 behavior were **NOT VERIFIED** because no staging/render endpoint was available and nothing was deployed.
- No production Render settings, environment variables, DNS, Tunnel, or ingress were changed.

---

## 6. Staging end-to-end results (Task 6 — NOT RUN / BLOCKED)

No isolated Redis, deployed staging Worker, Render staging endpoint, or staging-only credentials were available, and no explicit staging authorization was provided. No request was sent to any staging or production endpoint. Unit/integration tests were not substituted for staging E2E evidence.

| # | Scenario | Result | Expected |
|---|---|---|---|
| 1 | Valid signed GET | BLOCKED / NOT RUN | 200 |
| 2 | Valid signed POST | BLOCKED / NOT RUN | 200/2xx |
| 3 | Invalid signature | BLOCKED / NOT RUN | 401 |
| 4 | Expired timestamp | BLOCKED / NOT RUN | 401 |
| 5 | Replayed nonce | BLOCKED / NOT RUN | 401 after first success |
| 6 | Altered path | BLOCKED / NOT RUN | 401 |
| 7 | Altered query | BLOCKED / NOT RUN | 401 |
| 8 | Altered body | BLOCKED / NOT RUN | 401 |
| 9 | Altered visitor IP | BLOCKED / NOT RUN | 401 |
| 10 | Previous-key rotation | BLOCKED / NOT RUN | 200 with previous key |
| 11 | Redis unavailable | BLOCKED / NOT RUN | 503, never 200 |
| 12 | CORS OPTIONS | BLOCKED / NOT RUN | 200 with CORS headers |
| 13 | Unauthenticated liveness | BLOCKED / NOT RUN | 200 |
| 14 | Signed readiness | BLOCKED / NOT RUN | 200 |

Production hosts were not rejected because no requests were sent. The required guard remains: reject any production host/URL before sending traffic, use staging-only secrets and an isolated Redis namespace, and stop immediately on any unexpected production response.

---

## 7. Database durability and recovery evidence (Task 7 — NOT PERFORMED / BLOCKED)

- No persistent-disk configuration, mount path, single-instance confirmation, production read-backup authorization, or approved access method/maintenance window was provided.
- Production `/opt/render/project/src/phytostress.db` was not accessed, copied, backed up, restored, migrated, or modified.
- Local `phytostress.db` read-only integrity check: **integrity_check ok**, 17 tables, 63 transcription factors; SHA-256 `ea29890c159f54ad592dff970817e86a25734c409714f5f63c6bcf2f4b0a771b` before and after; unchanged.
- No backup checksum, isolated restore, schema/data verification, read-only application smoke, rollback rehearsal, or RPO/RTO evidence was produced. A verified production backup is not claimed.
- The Phase 10.48 recovery checklist remains preserved: consistent online backup (`.backup` or `VACUUM INTO`, not a live file copy) → SHA-256 → `integrity_check` → counts (read-only live comparison only with approval) → isolated restore → schema/data/read-only smoke → optional isolated app smoke. Rollback: stop/shift, move live DB aside, restore verified backup, restart, verify liveness/ready, retain artifacts, delete only after owner confirmation; do not restore on failed integrity.
- **Required to unblock:** explicit backup authorization; Render shell/exec or persistent-disk access; maintenance window/approved online backup; separate approval for any restore/replace; no secret printing; no migration/replacement without approval.

---

## 8. Q8LFV3/448 historical failures (Task 8 — RETAINED)

No separate authorization for Q8LFV3/448 regeneration and no new valid source data or compute access were provided. Both historical failures remain:

1. `test_sequence_to_structure_residue_concordance`: TF #5 `CDF3_8413b` rank 1 — PDB 437 C-alphas vs 448 AA.
2. `test_all_validators_pass_against_isolated_database` — AlphaFold validator errors #41–#45, all 437 vs 448 for the same record.

No structures were regenerated and no scientific data was modified. **Required to unblock:** separate owner authorization, a regeneration/import plan, valid source data, concordance validation, and a full-suite rerun. Otherwise the failures remain documented historical blockers.

---

## 9. Regression results (Task 9)

| Suite | Result |
|---|---|
| Full backend | **276 passed, 1 skipped, 2 failed** (40.68s) |
| Worker isolated | **16/16 passed** (3.307s) |
| Frontend tests | **17/17 passed** (3.754s) |
| Frontend production build | Success: 44 modules; `dist/index.html` 0.60 kB / 0.36 kB gzip; CSS 36.16 kB / 6.89 kB gzip; JS 257.43 kB / 78.72 kB gzip |

No new failures. The two backend failures are the documented historical CDF3/AlphaFold failures. Worker/backend cross-language canonical/signature compatibility remains MATCH from static inspection and the 16/16 suite.

---

## 10. Remaining release blockers

1. Real isolated Redis and real-client verification (BLOCKED — no service/URL/authorization).
2. Worker staging deployment, secret bindings, isolated route, and non-production verification (BLOCKED — no authorization/access/tooling).
3. Render health-path correction, owner-authorized and applied (BLOCKED — no authorization/access; `render.yaml` unchanged).
4. Render environment-variable/backend configuration verification (BLOCKED — no Render access).
5. Persistent SQLite disk and mount-path verification, including `/opt/render/project/src/phytostress.db` vs `/var/data/phytostress.db` reconciliation (BLOCKED — no Render access).
6. Authorized production backup, integrity verification, isolated restore, read-only smoke, and rollback rehearsal (BLOCKED — no authorization/access).
7. Backend ingress restriction and trusted proxy/client-IP verification (BLOCKED — no live access).
8. Fourteen-scenario staging E2E (BLOCKED/NOT RUN — no staging infrastructure/credentials).
9. Separate authorization for Q8LFV3/448 regeneration (BLOCKED — no authorization/source data).
10. Explicit production deployment authorization (NOT PROVIDED; no deployment).

---

## 11. Required owner actions

1. Provide isolated non-production Redis with auth/TLS, `noeviction`/sufficient memory, a nonce namespace, and `HMAC_NONCE_STORE_URL` via secret; authorize real-client testing.
2. Provide explicit staging Worker deployment authorization, Cloudflare/Wrangler or approved CI access, staging-only secrets, an isolated route, and non-production verification; confirm backend origin connectivity and no-secret logging.
3. Provide explicit authorization for the exact `render.yaml` one-line change and Render access to apply/verify it; verify liveness unauthenticated 200 and protected health/readiness 401/200 signed.
4. Provide Render staging access, environment-variable secrets, persistent-disk/mount-path information, single-instance confirmation, and ingress/trusted-proxy guidance.
5. Provide explicit production read-backup authorization and shell/disk access; execute the recovery checklist and rollback rehearsal without production replacement.
6. Provide explicit Q8LFV3/448 regeneration authorization and valid source/compute data if clearing the historical failures is desired.
7. Provide explicit production deployment authorization only after all prerequisites and evidence are complete.

---

## 12. Staging acceptance verdict

**B — PARTIALLY READY: one or more external dependencies or approvals remain missing.**

Source implementation and local tests are complete: 276 backend passed / 1 skipped / 2 known historical failures; 16/16 Worker tests with static canonical/HMAC compatibility; 17/17 frontend; successful build; protected files preserved; 0 staged; no production/infrastructure action. A is not awarded because no mandatory external item was independently verified and the 14 E2E scenarios were not run. C is not awarded because no critical defect, security failure, data-integrity problem, or new regression was found; the two failures are pre-existing CDF3/AlphaFold issues requiring separate authorization.

---

## 13. Separate production approval requirements

Production acceptance is not part of this staging gate and is not granted. Before any production deployment or production-data action, the owner must separately authorize and provide:

1. Explicit production deployment authorization and a verified production target/host.
2. A fresh production database read-backup authorization, approved access method, maintenance window, and rollback/replacement approval.
3. Confirmation that production environment variables, secrets, DNS, Tunnel, ingress, and infrastructure remain untouched unless explicitly changed.
4. Successful staging E2E (all 14 scenarios) and verified isolated Redis/Cloudflare/Render dependencies.
5. Resolution or explicit documented acceptance of the two historical CDF3/448 failures.
6. A separate production verification plan covering ingress, trusted proxy/client IP, rate limits, body limits, nonce/Redis behavior, and rollback.

Production deployment was not requested, authorized, or performed. No production credentials, services, data, or infrastructure were accessed.

---

## What was not done or verified

- No real Redis verification; no Worker deployment; no Render configuration change; no staging E2E; no production database backup/restore/rollback; no AlphaFold regeneration; no production deployment.
- No credentials or secret values were printed or accessed.
- No unavailable external service was represented as verified.
- No existing source, protected frontend, or untracked file was deleted or overwritten; no changes were staged, committed, or pushed.