# Phase 8F — Pre-deployment Security, Dependency and Source-Isolation Audit

## Scope and outcome

This is a read-only pre-deployment audit. The only Phase 8F repository change
is this report. No database, biological asset, application behavior,
dependency declaration, Git tracking, or deployment configuration was changed.
No provider, external repository, or deployment service was connected.

The proposed Render architecture is conditionally compatible with the
application, but **deployment is not ready**. The principal blockers are
source/data isolation and unresolved redistribution rights, an unpinned
Python dependency set, health-check information disclosure and false readiness
for an empty database, and no agreed public-API abuse limits or operations
plan.

Findings below are marked **Verified** when confirmed in current files or
read-only checks, **Prior verification** when relying on a cited earlier phase
report, and **Recommendation / unresolved** when proposing future work.

## Repository and Git baseline

- **Verified:** Repository `anudhritibhattacharjee-png/plant-stress-tf-database`,
  branch `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`.
- Before this report, Git status had 150 entries: 62 staged, 50 unstaged and
  38 untracked. The SHA-256 of raw `git status --porcelain=v1 -z` output was
  `c5d18ea04db6fd5f3236280ac02dc6e049390dd37357588132729c0a3969e3ae`.
- `git diff --check` and `git diff --cached --check` both passed at the
  pre-report baseline. Existing changes include the previously approved
  Phase 8C index-only removals; they were not altered in this audit.
- **Verified:** 966 paths are currently tracked. The index contains seven
  SQLite databases: canonical `phytostress.db` and six historical snapshots.
  The three Phase 8C untracked local copies remain outside the index.
- **Verified:** The four original biological source roots still have all 864
  tracked files (207,905,575 bytes). They are not excluded by `.gitignore`.
  The ignore rules do not protect already-tracked files or remove data from
  Git history.

## Deployment-source allowlist and denylist

The application needs a small code/build source, but it does **not** need the
research archives or a database file inside that source. The production API
does need approved database records; provision the one approved database copy
separately onto the persistent data disk, not into the Git-connected source
or frontend bundle.

### Proposed allowlist for a future, fresh deployment source

This is a proposed selection, not an instruction to copy or create it now:

| Path | Deployment purpose |
|---|---|
| `backend/__init__.py` and `backend/app/**` | FastAPI entry point, configuration, database session, all SQLAlchemy models, routers, shared dependencies and response schemas. |
| `backend/requirements.txt` or its future pinned runtime replacement | Python runtime dependencies. The current file needs to be split/pinned before production use. |
| `frontend/index.html`, `frontend/src/**` | React application and source assets. |
| `frontend/package.json`, `frontend/package-lock.json`, `frontend/vite.config.js` | Reproducible npm install/build and Vite configuration. |
| `README.md` | Optional, if reduced or reviewed for deployment-only instructions. |
| `alembic.ini`, `migrations/**` | Optional maintenance source only if a separately approved migration workflow needs it. Do not run migrations automatically at deployment. |

Build and publish only `frontend/dist/**` for the static service. Do not include
the frontend prototype, test fixtures or local dependency/build output in the
published static bundle. Tests can be kept in a separate CI/test source after
the backend fixture no longer depends on the canonical DB.

### Proposed denylist

- Every root-level SQLite database and backup: `*.db`, `*.sqlite`, `*.sqlite3`,
  including the canonical database, historical snapshots and local placeholder
  files. Keep the approved runtime database on the persistent disk only.
- The four original source roots:
  `AlphaFold -20261008T053401Z-1-001/**`,
  `Cytoscape protein interactions-20261008T053406Z-1-001/**`,
  `FASTA sequence of TFs-20261008T053415Z-1-001/**`, and
  `STRING database information-20261008T053421Z-1-001/**`.
- `Transcription factors regulating plant stress (1).xlsm`,
  `data/raw/**`, `data/test/**`, `reference/**`, and the copied
  `frontend/prototype-reference/**`.
- Import/validation code and local data workflows under `scripts/**`; they
  are not needed to serve the production API.
- `.env` and all real environment files, credentials, local caches,
  `node_modules/**`, Python environments/caches, test databases, and generated
  build/test output. A reviewed `.env.example` may be included only if useful;
  it is not a production configuration source.
- `.git/**` and source history from the existing repository. The backend
  `.env` was tracked historically and is currently deleted in the index;
  excluding its current working-tree path alone does not remove historical
  blobs.

### Source-isolation assessment

**Verified:** The source tree currently includes 864 tracked research files
and seven tracked databases. Phase 8A inventoried ten database paths before
the three Phase 8C untracking operations. The worktree also contains the three
approved local copies of those untracked paths. The current tracked source
roots contain 303 AlphaFold files, 32 Cytoscape images, 41 FASTA source files,
and 488 STRING/FunCoup files. This is about 198.2 MiB of scientific inputs,
outputs and provenance material. The duplicate AlphaFold archive
`out.tar(1).gz` remains part of that tracked inventory; this audit does not
recommend removing it.

**Recommendation:** Prefer a fresh, minimal deployment-only source assembled
from an explicit allowlist, with no inherited `.git` history, and publish
only reviewed build artifacts. A separate minimal repository provides a
clear boundary and avoids relying on `.gitignore` or a frontend subdirectory
as a source-transfer control. Risks are code drift, duplicated maintenance,
and the need to rebuild/retest the app from that exact source. A CI-produced
allowlisted artifact can reduce drift but requires an independently reviewed
packaging workflow. Neither approach is configured or created here.

Do not connect the existing repository to a provider until the owner has
approved the data transfer and history implications. A public/private
visibility choice does not itself settle redistribution rights. No licenses
or research-data permissions were verified in this audit.

## Dependency audit

### Python

**Verified:** `backend/requirements.txt` lists only minimum versions:
`fastapi>=0.110.0`, `uvicorn>=0.28.0`, `sqlalchemy>=2.0.0`,
`pydantic>=2.7.0`, `pydantic-settings>=2.0.0`,
`python-dotenv>=1.0.0`, `alembic>=1.13.0`, `openpyxl>=3.1.0`,
`pytest>=8.0.0`, and `httpx>=0.27.0`. There is no Python lockfile,
constraints file or explicit Python runtime version in the repository.
Unbounded transitive resolution means the same build command can install
different dependency versions over time.

- FastAPI, Uvicorn, SQLAlchemy, Pydantic and `pydantic-settings` are used by
  the API runtime.
- Alembic is for controlled schema maintenance; it is not needed for serving
  requests if migrations are not run by the service.
- `pytest` and `httpx` are test dependencies. `openpyxl` supports workbook
  import workflows, not ordinary API requests. The current single requirements
  file therefore includes test/import/migration packages in the production
  install command.
- No direct incompatibility is established from the declared ranges, but
  without a resolved lock and supported Python version it is not possible to
  certify future resolution compatibility. The prior 104-test pass is a
  tested snapshot, not a reproducible dependency lock.

**Recommendation:** Establish a supported Python version and resolve an
exact, transitive runtime lock/constraints set from the tested code; separate
test/import/migration tools into development or maintenance dependencies.
Build a clean environment from that lock and rerun the complete test suite
before deployment. Add a repeatable Python advisory scan. No Python
vulnerability scanner was run in Phase 8F.

### Frontend

**Verified:** `frontend/package-lock.json` is lockfile version 3 and pins
resolved package versions with registry integrity hashes. The direct locked
versions are React 18.3.1, React DOM 18.3.1, React Router DOM 7.18.5,
Vite 8.3.5, and `@vitejs/plugin-react` 6.1.2. Vite and its React plugin
require Node `^20.19.0 || >=22.12.0`; React Router DOM requires Node 20+.
These requirements are mutually consistent with the previously verified
Node 22.16.0 / npm 10.9.2 toolchain.

**Prior verification:** Phase 8D.1 successfully ran `npm ci`, the frontend
test, and production build with Node 22.16.0/npm 10.9.2. The current audit
shell does not have `node` or `npm` on `PATH`. The lockfile makes package
resolution reproducible with `npm ci`, but the repository does not pin the
Node/npm toolchain itself. No fresh npm advisory scan was run in Phase 8F.

**Recommendation:** Pin the Node major/minimum toolchain used by CI and
deployment, retain `npm ci`, and run npm advisory checks as part of release
verification. Do not upgrade packages merely to address this audit.

## Health endpoint security findings

**Verified:** `GET /api/health` in `backend/app/routers/health.py` executes
`SELECT 1`. Success returns `{"status":"ok","database":"connected"}`. If the
query raises, the HTTP 503 body embeds `str(e)` in its `detail`. Depending on
the driver/operating-system error, that message can reveal database,
filesystem-path or internal driver details. The handler does not itself
return environment-variable values or a stack trace.

The route tests only database connectivity, not the expected schema or
seeded dataset. A missing SQLite file on a writable mounted directory can be
created as an empty database by SQLite; `SELECT 1` still succeeds. The health
route can therefore say `ok` even though all data routes will fail because
the required tables/data are absent. Production `DEBUG=false` is required by
settings and is passed to the FastAPI constructor; this does not suppress the
explicit raw exception detail in the health handler.

**Recommendation:** Return a stable generic 503 response without the caught
exception text, and send diagnostic details only to controlled server logs.
Design a separate readiness check for expected schema/data, or validate the
seeded database before marking a release ready. Add tests proving public
errors contain no path/driver detail and that an empty database is not
reported as data-ready. Keep health and readiness semantics explicit.

## API exposure and rate-limiting findings

**Verified:** The routers expose GET-only scientific data for transcription
factors, plants, families, stress conditions, papers, pathways, targets,
protein sequences, AlphaFold structure metadata, interactions and global
search. The root redirects to interactive API documentation; `/docs`,
`/redoc` and `/openapi.json` are enabled. No authentication dependency,
rate-limiting middleware or API key requirement was found. All data routes
are therefore publicly callable by clients that can reach the service;
browser CORS policy is not authentication and does not prevent non-browser
clients from calling the API.

Returned data include curated biological descriptions/evidence, identifiers,
literature metadata, full amino-acid sequences, and STRING/FunCoup interaction
scores. Structure and interaction response schemas omit the local PDB/image
paths. Sequence responses include sequence metadata such as filename and
provenance, but no arbitrary filesystem-file serving route was found. The
database-backed data still require a redistribution decision before public
exposure.

Existing limits are partial:

- Shared pagination defaults to 20 items and caps `page_size` at 100. `page`
  has a lower bound but no upper bound, so large offsets are possible.
- Global search requires a non-empty term and caps matches at 100 **per
  entity category**; its query length has no explicit maximum.
- Other text filters also lack explicit maximum lengths.
- Full TF and related-entity detail endpoints can return nested collections
  without pagination. The current dataset is modest (63 TFs, 489 interactions),
  but response size and query work can grow with data.
- GET endpoints accept no application payload bodies. No application-level
  request-line/query-size limit was found; any platform/server default was
  not verified.

**Recommendation / decision required:** If public anonymous access is
approved and the data are distributable, keep the scientific read API
unauthenticated but add proportionate edge-level per-client rate limiting,
monitoring, and bounded request/query parameters. Set thresholds from measured
traffic and capacity rather than guessing them; return an appropriate
throttling response such as 429 with retry guidance. Consider a page ceiling
and response-size limits for nested details. If the dataset is not approved
for unrestricted redistribution, decide the access policy before launch;
CORS must not be used as a substitute for authorization.

## Render compatibility review

### Configuration and startup

**Verified:** The production settings validator requires
`ENVIRONMENT=production`, `DEBUG=false`, an explicit `DATABASE_URL`, and
non-empty exact `CORS_ORIGINS`; wildcard and malformed origins are rejected.
`backend/app/main.py` wires the validated origins into CORS with credentials
disabled, methods limited to GET, and request headers limited to `Accept` and
`Content-Type`. The frontend API client uses `credentials: "omit"`.
Phase 8D.1 previously verified allowed development-origin preflight, denial
of an untrusted origin, no credential header, the `/api` Vite proxy and real
proxy requests.

The proposed production values are structurally compatible when actual
approved hosts are substituted:

```text
ENVIRONMENT=production
DEBUG=false
DATABASE_URL=sqlite:////var/data/phytostress.db
CORS_ORIGINS=https://<approved-frontend-host>
VITE_API_BASE_URL=https://<approved-api-host>/api
```

`VITE_API_BASE_URL` is public build-time configuration and must contain no
secret. Render's proposed start command,
`uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`, is appropriate
for the Linux web-service shell and avoids the development `--reload` option.
The frontend build is `npm ci && npm run build` from `frontend/`, publishing
`dist`. No Render manifest or production reverse-proxy configuration is
currently present.

### Storage and source handling

The persistent disk mounted at `/var/data` and a single API instance are
required by the proposed SQLite design. SQLite on one durable disk is
conditionally suitable for the current read-mostly service; it is not a
multi-instance/shared-storage design. Provision the approved database copy
onto that disk, verify it before launch, and maintain tested off-host backups.
The current checkout's root `phytostress.db` must not be used as a substitute
for source isolation or quietly bundled into the service image. Do not run
migrations or imports against production without a separately approved
procedure.

**Blocker:** Health does not detect an empty/missing-schema database, so a
successful `/api/health` response is insufficient as the only deployment
acceptance gate. Actual domain names, service plan/cost, disk, environment
secrets/configuration, backup destination and operational alerting remain
unselected. Phase 8E identified that the persistent disk requires a paid
Render service; no account or current price quote was checked in this audit.

## Remaining deployment blockers

1. **Source and data release:** the current Git source and history include
   research assets and database snapshots. Redistribution/provenance
   permissions are unresolved. Do not connect this repository to a provider
   before an owner-approved source package and transfer boundary exist.
2. **Historical secret exposure:** `backend/.env` was tracked historically
   and is staged for deletion now. Its content was not read; no conclusion
   about whether it held live credentials is made. Perform an authorized
   secret-history review and rotate any exposed credential. Current ignore
   rules cannot remove prior Git blobs.
3. **Database readiness:** provision the approved canonical data onto durable
   storage and verify schema/counts; connectivity-only health can pass with
   an empty SQLite file.
4. **Health error detail:** public 503 responses can include raw database
   exception text.
5. **Python reproducibility:** Python dependencies are minimum-version ranges
   in one file with no Python runtime pin, production lock, or split between
   runtime and import/test tooling.
6. **Public API policy:** anonymous access is currently enabled, with no rate
   limiting. Confirm that data rights and public access are intended; decide
   reasonable request/response protections and monitoring.
7. **Production operations:** actual hostnames and exact CORS origins, paid
   plan/disk sizing, one-instance setting, database transfer, off-host
   backup/restore, log retention, alerts and rollback remain open.
8. **Clean-source tests:** Phase 8A found `backend/tests/conftest.py` copies
   the canonical database as a test seed. A minimal source that excludes all
   databases cannot use that fixture unchanged. Make tests independent of the
   production database before relying on them from a clean deployment source.
9. **Toolchain pinning:** the npm lock is present and was previously verified,
   but the Node/npm version is not pinned in repository configuration.

## Recommended remediation sequence

1. Approve public/private visibility, database-derived data redistribution,
   research-asset retention, and any provider-source transfer. Review
   historical `.env` exposure without printing secret values; rotate any
   credentials found.
2. Choose a fresh minimal deployment-source approach and apply the explicit
   allowlist/denylist above. Keep the scientific archive and canonical
   development database separately preserved. Do not rewrite history unless
   separately approved.
3. Decouple backend test fixtures from the canonical production database and
   prove the complete suite passes with no production DB or research assets in
   a clean source checkout.
4. Approve and implement generic health errors plus schema/data readiness
   validation, with regression tests.
5. Resolve and pin a production-only Python dependency set and supported
   runtime; pin the Node/npm toolchain; run clean installs, advisory scans,
   frontend build and backend tests.
6. Decide anonymous API policy and add measured request/resource limits,
   rate protection and monitoring if approved.
7. Only then finalize Render hostnames, CORS origins, durable disk and DB
   provisioning, backups/restore, health acceptance, log/alert policy and
   deployment rollback. Test a staging release before public launch.

## Exact files/surfaces for a future approved phase

No changes to these files are authorized by this audit.

| Future work | Likely files/surfaces |
|---|---|
| Generic health failure and data-readiness behavior | `backend/app/routers/health.py`, possibly `backend/app/main.py` for startup/readiness wiring, and `backend/tests/test_api.py` or new health-specific tests. |
| Rate/query/page/response bounds | `backend/app/main.py` for middleware if implemented in-app; `backend/app/routers/dependencies.py`, `backend/app/routers/search.py`, affected route modules, and `backend/tests/test_api.py` or new tests. Edge limits would instead require approved provider/proxy configuration, which does not currently exist. |
| Python dependency/runtime lock and development split | `backend/requirements.txt`, a new pinned lock/constraints file, possibly a Python-version declaration, and `README.md` / `docs/phase8E_deployment_plan.md`. |
| Node/npm runtime pin | `frontend/package.json` and/or a new Node version declaration, plus deployment/CI settings and the relevant README guidance. No package version change is implied. |
| Tests independent of the canonical DB | `backend/tests/conftest.py`, related tests under `backend/tests/`, and possibly a small approved test fixture plus README instructions. Avoid depending on `data/raw/**` or the root SQLite file. |
| Deployment source isolation | A newly approved deployment-only repository/artifact allowlist and its CI/provider source settings; no current repository file can make already-tracked Git content disappear from a provider checkout. |
| Render setup and operations | Provider dashboard configuration or a separately approved new deployment manifest, plus `README.md` / deployment runbooks. No manifest exists now. |

## Integrity and Git preservation verification

### Canonical database

Read-only SHA-256 is
`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`
(786,432 bytes), matching the established canonical hash. SQLite
`PRAGMA integrity_check` returned `ok`; the 17 table counts match the known
baseline:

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

### Research and prototype files

- All 864 tracked files across the four biological-source roots are present;
  their read-only path/content manifest SHA-256 is
  `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`
  (207,905,575 bytes). This matches the established Phase 8A/8E baseline.
- `reference/PhytoStress_TF_Atlas.html` and
  `frontend/prototype-reference/index.html` each remain 78,038 bytes with
  SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.
- Additional source fingerprints: workbook
  `data/raw/Transcription factors regulating plant stress (1).xlsm`:
  27,923 bytes, SHA-256
  `9c128717a4a6aad9f9c2abf992f620cd0c69120cf4e0e3745e4fb1059cc39c6d`;
  `data/raw/prototype_63_records.json`: 67,975 bytes, SHA-256
  `5ba11e541a405acc3ecff2283079598adeee26afc7619779c8106ef51ed7e9d9`;
  `data/test/test_records.json`: 5,122 bytes, SHA-256
  `7a9be95e2950f821f0d9437ebf58a9d5edb4ea282335f81a2bd33b15667528a6`.

### Git and scope

- The pre-report status fingerprint and counts are recorded above. Expected
  final status is the same 62 staged and 50 unstaged entries, with exactly
  one additional untracked path: this report. No other staged, unstaged or
  untracked change is part of Phase 8F.
- `git diff --check` and `git diff --cached --check` passed before report
  creation; they must remain clean after adding this untracked report.
- No database, source asset, prototype, dependency file, API, migration,
  `.gitignore` rule, or Git index entry was changed by Phase 8F.

## Decisions requiring owner approval

- Public or private release and which database-derived scientific records
  and research assets may be redistributed.
- Fresh deployment-source repository versus allowlisted build artifact, and
  whether any Git-history secret/data remediation is required.
- Whether anonymous API access is intended, plus acceptable rate/resource
  limits and monitoring.
- Health/readiness behavior changes and a pinned Python/Node toolchain.
- Render service plan, real domains/origins, persistent-disk provisioning,
  database transfer, backups, logs, alerts and rollback.

**Stop condition:** This is the complete Phase 8F audit. No Phase 8G or
deployment work has been started.
