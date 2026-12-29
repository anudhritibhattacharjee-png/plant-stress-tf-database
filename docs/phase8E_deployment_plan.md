# Phase 8E — Production Deployment Planning and Configuration

**Assessment date:** 2026-11-02  
**Status:** Planning only. No account, external service, deployment manifest,
domain, production database, or hosted resource was created or changed.

## Executive recommendation

Subject to the approval gates below, use **Render Static Site + one paid Render
Python Web Service with one persistent disk**. Build and serve the React/Vite
site from `frontend/dist`; run the existing FastAPI application as
`backend.app.main:app`; mount a persistent volume at `/var/data`; and point
`DATABASE_URL` to `/var/data/phytostress.db`. Configure the frontend with the
exact HTTPS API URL and the backend with the exact HTTPS frontend origin.

This is the smallest conventional architecture that preserves SQLite on
durable storage, runs FastAPI without porting the backend to another runtime,
and uses the existing GET-only API. Render's disk constraints make it a
**single-instance, read-mostly, maintenance-window** design: disks are not
shared, disk-backed services cannot scale to multiple instances, and deploys
have a brief interruption. It is not a high-availability design.

**Deployment is not authorized by this plan.** Before connecting the current
repository to any provider, the owner must resolve data distribution. The
tracked checkout contains the canonical database and 864 files (about 198.2
MiB) of original biological research assets. A Git-connected build sends the
repository contents to the provider even if the build does not publish those
files as website assets. No external upload is permitted by this phase.

## Current project facts

- Frontend: React 18, React Router 7, Vite 8.3.5; `frontend/package-lock.json`
  is lockfile version 3. `npm ci` and `npm run build` have been verified with
  Node.js 22.16.0 and npm 10.9.2.
- Backend: FastAPI/SQLAlchemy/Pydantic with Uvicorn. The FastAPI entry point is
  `backend.app.main:app`; `backend.api.main:app` is a compatibility entry
  point. Backend dependencies are listed as minimum-version ranges in
  `backend/requirements.txt`; there is no pinned Python lockfile.
- Current backend startup: `uvicorn backend.app.main:app --reload` is for
  development. Production must not use `--reload`.
- Production CORS policy from Phase 8D: exact origin allowlist, wildcard
  rejection, `allow_credentials=False`, GET-only methods, and production
  validation requiring `ENVIRONMENT=production`, `DEBUG=false`, explicit
  `DATABASE_URL`, and `CORS_ORIGINS`.
- The existing health route is `GET /api/health`; it performs a database
  connectivity query. It does not validate all required tables or expected
  seed counts. Phase 8A also identified that a failed health check returns
  raw database exception text to clients; that remains a pre-launch security
  issue.
- The frontend calls `GET /api/health`, `/api/transcription-factors` (with
  pagination and catalogue filters), `/api/plants`, `/api/families`,
  `/api/stress-conditions`, `/api/papers`, `/api/sequences`, `/api/structures`,
  `/api/interactions`, and `/api/transcription-factors/{tf_id}/full`.
  Pagination uses `page` and `page_size`; the catalogue also uses API
  filtering/search parameters. The frontend's query client uses JSON GET
  requests and `credentials: "omit"`. Pathway/target detail and global search
  routes exist in the backend but are not used by the current UI.
- No PDB file, Cytoscape image, source archive, or arbitrary local path is
  served through a static-media endpoint. The running site obtains sequence
  records and structure/interactions metadata from SQLite.
- README documents local development only; no deployment or reverse-proxy
  configuration exists.

## Hosting comparison

Provider details below were checked against official documentation on
2026-11-02. Prices are indicative USD amounts where the official source
provided them; they are not quotes, guarantees of a free production deployment,
or inclusive of taxes, usage overages, bandwidth, domains, or all account
requirements.

| Provider | Frontend | FastAPI | Persistent SQLite | Cost and operational notes |
|---|---|---|---|---|
| **Render** | Static Sites support React/Vite, CDN, TLS, custom domains, and rewrite rules. Static sites are described as free to deploy. | Native Python Web Services support FastAPI and Uvicorn. Bind to `0.0.0.0` and the injected `PORT`. | Persistent disks are available only on paid web/private/worker services. A disk is attached to one service instance; it is unavailable in build/pre-deploy commands; disk-backed deploys have downtime. Daily snapshots are retained for seven days, but should not be the only database backup. | Recommended for the straightforward deployment. The exact current service/disk price was not verifiable from the public pricing page content retrieved in this review; obtain a dashboard quote before approval. Static-site free availability does not make the disk-backed backend free. |
| **Railway** | Can serve static build output as a service; Git-connected project deployment supported. | Supports application containers/services; configure the existing Python command and platform port as appropriate. | Volumes support persistent files and scheduled/manual backups. A service can use one volume; replicas cannot use volumes, and deployments have a short interruption. | Official pricing lists Free with $1/month usage credit and 0.5 GB volume, Hobby at $5/month including $5 usage and up to 5 GB volume; volume rate is $0.15/GB-month and excess compute/egress is usage-billed. Do not treat the small free credit as a guaranteed always-on production tier. |
| **Fly.io** | Static files can be served by a Machine or use a separate static host. | Runs containerized Python/FastAPI services. | Fly Volumes are persistent local NVMe, one volume per Machine, not shared or replicated automatically. A single-volume instance has a single-host failure risk; snapshots are not a complete backup strategy. | Official pricing lists no free tier. Example: a continuously running shared-cpu-1x 1 GB Machine in the lowest-priced listed regions costs $6.70 per 30 days; a 1 GB volume costs $0.15/month. That is approximately $6.85 before egress, snapshots, region changes, and other usage; actual regions and service sizing must be priced. |
| **Cloudflare Pages** | A good fit for static Vite output; React SPA fallback is automatic if there is no top-level `404.html`. Free-plan docs list 500 builds/month and a 20,000-file/25 MiB-per-file limit. | Pages is not a conventional Python ASGI host. A Worker/Function rewrite would be a separate architecture and does not provide a persistent local SQLite file. | Not suitable for the existing SQLite-backed FastAPI process without another backend/managed database. | Potential free static frontend, but requires a separate API host and cross-origin CORS. Pages static-file limits apply to output assets, not the repository source archive itself. |
| **Vercel** | Supports Vite deployment and SPA rewrites; static frontend is viable. | Python Functions can run ASGI apps, but function filesystems are read-only apart from temporary `/tmp` scratch space. | Not suitable for this SQLite file as the API's durable local database. A separate persistent backend/storage architecture would be needed. | Official plan page lists Hobby $0/month and Pro $20/month, with metered limits/usage. Confirm plan eligibility and current usage pricing before selecting. |

### Official references

- Render: [FastAPI deployment](https://render.com/docs/deploy-fastapi),
  [web services and port binding](https://render.com/docs/web-services),
  [static sites](https://render.com/docs/static-sites),
  [persistent disks, snapshots, and limitations](https://render.com/docs/disks),
  [health checks](https://render.com/docs/health-checks),
  [environment variables](https://render.com/docs/configure-environment-variables),
  [pricing](https://render.com/pricing).
- Railway: [volumes](https://docs.railway.com/volumes/reference),
  [volume backups](https://docs.railway.com/volumes/backups),
  [plans and resource pricing](https://railway.com/pricing).
- Fly.io: [volume behavior and snapshots](https://docs.fly.io/volumes/overview),
  [resource pricing](https://docs.fly.io/about/pricing).
- Cloudflare: [Vite/Pages framework guidance](https://developers.cloudflare.com/pages/framework-guides/),
  [Pages limits](https://developers.cloudflare.com/pages/platform/limits/),
  [SPA and route behavior](https://developers.cloudflare.com/pages/configuration/serving-pages/).
- Vercel: [Vite deployment](https://vercel.com/docs/frameworks/frontend/vite),
  [function runtimes and filesystem support](https://vercel.com/docs/functions/runtimes),
  [pricing](https://vercel.com/pricing).

## Recommended architecture

The following is a target proposal only; domains are placeholders and must not
be copied as actual settings.

```mermaid
flowchart LR
    Browser[Researcher browser]
    Static[Render Static Site<br/>React/Vite frontend]
    API[Render Python Web Service<br/>FastAPI, one instance]
    Disk[(Persistent disk<br/>/var/data/phytostress.db)]
    Backup[(Separate encrypted<br/>off-host backups)]

    Browser -->|HTTPS: HTML, JS, CSS| Static
    Browser -->|HTTPS GET /api/*<br/>exact CORS origin| API
    API -->|SQLite reads| Disk
    Disk -. scheduled, verified backup .-> Backup
```

The static site and API have different origins. Configure one exact frontend
origin in backend `CORS_ORIGINS`; do not use a wildcard or credentialed CORS.
The Vite development proxy does not run in production. Production frontend
requests go directly to the API's HTTPS URL through `VITE_API_BASE_URL`.

An alternate same-origin reverse proxy could avoid browser CORS, but it adds
proxy configuration and is not required for this small read-only application.
Do not introduce a Worker, container orchestrator, object storage, or managed
database solely to host the current UI/API.

## SQLite suitability and persistence

SQLite is conditionally suitable for the current application's small,
read-mostly workload **only as a single API instance on durable storage**.
Current API routes are GET-only, reducing concurrent-write pressure. SQLite
still serializes writes; any later import or administrative write must be a
controlled maintenance operation. Do not scale the API horizontally while
using one local SQLite file.

For the recommended Render layout:

- Attach a paid persistent disk mounted at `/var/data`; start with at least
  1 GB capacity for the current 786,432-byte database and reasonable headroom.
  Verify actual usage before selecting size. Render disks preserve only data
  under the mount path and are accessible to one running service instance.
- Set `DATABASE_URL=sqlite:////var/data/phytostress.db`. This is an absolute
  Linux SQLite path and satisfies the production explicit-configuration
  requirement.
- Copy only the approved canonical DB into the mounted path through an
  owner-approved secure procedure after data-distribution approval. Do not
  bake the database into the frontend build or rely on the service checkout's
  root database.
- Do not assume Render's daily disk snapshot is a database backup. Take
  consistent SQLite online backups to a separately controlled encrypted
  location, retain a checksum/manifest, and periodically test restoration to
  a separate database path. Store no sole backup on the same host/disk.
- Before a restore, stop API writes, preserve a rollback copy, restore to a
  separate path, verify SHA-256 where applicable, run SQLite
  `PRAGMA integrity_check`, compare all 17 expected table counts, then switch
  the configured DB only after explicit operator approval. Do not run imports
  or Alembic migrations during initial deployment without a separately
  approved migration plan.
- Configure `/api/health` as the HTTP health-check path. It confirms a DB
  query succeeds but not that schema/data are complete; an operator must
  separately verify the expected schema and row counts before accepting a
  release.

If requirements later include multiple API instances, high availability,
concurrent data imports/writes, or no-downtime deployments, SQLite-on-local
disk is no longer a suitable architecture. Reassess storage separately; this
plan does not authorize or propose a PostgreSQL migration.

## Biological assets and release-package policy

The current verified inventory is 864 tracked source files (207,905,575
bytes) across AlphaFold (303), Cytoscape (32), FASTA (41), and STRING/FunCoup
(488), plus the canonical and historical SQLite files. The source manifest
SHA-256 is
`a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`.

| Asset category | Needed by normal API runtime? | Deployment treatment |
|---|---|---|
| Canonical SQLite database | **Yes**; it supplies the API records. | Provision one approved copy on the persistent data disk. It is currently tracked in Git; do not make a public release or send the current checkout to a provider until the distribution decision is resolved. |
| Historical SQLite backups | No. | Keep in the approved research archive; do not deploy with the service or copy them onto the production volume. |
| FASTA source trees, PDB files, STRING/FunCoup packages, Cytoscape images, and source archives | No for ordinary API/UI requests; importers and validators use these for research workflows. | Preserve source provenance in an approved controlled archive. Do not copy to `frontend/public`, publish as static content, or upload to a provider as part of this phase. |
| Sequence records and structure/interactions metadata in the DB | Yes, for current API responses. | Their redistribution permissions must be approved independently of raw-file hosting; the API currently has no authentication. |
| PDB/Cytoscape media | No current delivery path. | Not served. Do not infer a viewer or media endpoint exists. A future record-keyed, allowlisted delivery feature needs separate design and approval. |

The React/Vite production build publishes `frontend/dist`, not arbitrary
repository-root files; do not place the database or research archives under
the frontend's public asset directory. However, the existing Git-connected
source checkout still contains the tracked archives and database. Provider
builds will receive the connected repository contents even if the frontend
bundle excludes them. Before any external connection, the owner must either
approve that transfer or approve a sanitized deployment source/artifact and
its preservation/test implications. No path is removed or moved by this plan.

## Deployment configuration assessment

No deployment manifest is required for this plan: the recommended Render
services can be configured through the provider dashboard. No `render.yaml`,
Dockerfile, CI workflow, or other deployment configuration file was created.
If the owner later requests infrastructure-as-code, document and approve its
exact contents in a separate step before creating it.

### Frontend

Configure the static service with repository root `frontend`, install/build
from the existing npm lockfile, and publish `dist`:

```sh
npm ci
npm run build
```

Build command from the `frontend/` root: `npm ci && npm run build`  
Publish directory: `dist`

Set at build time:

```text
VITE_API_BASE_URL=https://<approved-api-host>/api
```

Replace the placeholder with the actual HTTPS API base URL after the API
service exists. This value is compiled into public JavaScript; it must contain
no credentials or secrets. Preserve `/api` in the path. Do not add a trailing
slash to the `CORS_ORIGINS` value.

If selecting Cloudflare Pages or Vercel instead, set the project root to
`frontend`, build with the same commands, publish `dist`, and verify SPA
fallback for direct visits to `/transcription-factors` and
`/transcription-factors/:tfId`.

### Backend

From the repository root, the recommended Render build command is:

```sh
python -m pip install -r backend/requirements.txt
```

Recommended production start command (no reload):

```sh
uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT
```

Render requires binding to `0.0.0.0` and recommends its injected `PORT`.
Configure HTTP health check path `/api/health`. Keep the service at one
instance while SQLite is on a local persistent disk.

### Environment variables

Set these in the provider's backend service environment, not in Git or the
frontend build:

| Variable | Required value/handling |
|---|---|
| `ENVIRONMENT` | `production` |
| `DEBUG` | `false` |
| `DATABASE_URL` | `sqlite:////var/data/phytostress.db` after the persistent disk is mounted and the approved database is provisioned. |
| `CORS_ORIGINS` | One or more exact approved frontend origins, comma-separated, e.g. `https://<approved-frontend-host>`; no path, trailing slash, wildcard, or credentials. |
| `API_V1_PREFIX` | Optional; defaults to `/api`. Keep it consistent with the frontend API base URL and provider routing. |
| `PORT` | Provider-injected port; do not hardcode a public service port. |
| `VITE_API_BASE_URL` | Frontend build-time variable only: `https://<approved-api-host>/api`. It is public, not a secret. |

No current runtime API secret is required by the inspected code. Do not set
production origins to `*`, enable credentials, add non-GET methods, set
`DEBUG=true`, or place a backend `.env` file in the frontend.

### Dependency reproducibility

`frontend/package-lock.json` supports deterministic `npm ci`; the production
build was verified with the current Vite-compatible Node version. Backend
requirements use open-ended `>=` ranges and do not lock transitive versions.
That makes a future deployment build less reproducible. Before production,
approve and generate a pinned Python dependency lock/constraints set from the
tested environment, then validate a clean install and rerun pytest. No Python
dependency versions or manifests were changed in this planning phase.

## Security and operations checklist

- [ ] Resolve public/private repository visibility and approve all data
  distribution/provenance and provider-transfer questions before connecting
  Git or uploading any DB/source file.
- [ ] Review the history of the previously tracked `backend/.env` without
  displaying secret values; rotate any credential found. Its staged deletion
  does not erase historical Git blobs.
- [ ] Decide whether the unauthenticated, read-only API is intentionally
  public. CORS is not authentication. Choose acceptable request/resource
  limits and monitoring before public exposure.
- [ ] Fix or explicitly accept the existing health endpoint's raw exception
  detail exposure before launch; return a generic public error and keep
  diagnostics in controlled logs in a separately approved implementation.
- [ ] Use only HTTPS frontend/API URLs; verify HTTP redirects to HTTPS and
  certificate coverage after actual domains are approved.
- [ ] Set the exact production origin allowlist. Verify allowed and denied
  preflights, no `Access-Control-Allow-Credentials`, and GET-only behavior.
- [ ] Set `DEBUG=false`; keep secrets in host environment/secret storage and
  never print them in logs.
- [ ] Keep the API on one instance with persistent SQLite storage. Do not
  enable replica/auto-scaling settings that can mount or write the database
  concurrently.
- [ ] Configure platform log retention, alerting, and database health checks;
  verify logs contain no secrets, full filesystem paths, or unnecessary raw
  biological content.
- [ ] Use separate encrypted off-host DB backups; test restore and integrity.
- [ ] Do not serve the source repository, Git metadata, database files, or
  arbitrary filesystem paths over HTTP.
- [ ] Pin backend dependencies and run both backend tests and frontend lockfile
  build before release.

## Approval-gated deployment sequence

1. **Approve the data and visibility policy.** Decide whether the project/API
   is public or private, which database-derived records may be redistributed,
   how source archives and backups are preserved, and whether a sanitized
   deployment source is required. Do not connect a provider before this.
2. **Approve provider and plan.** Confirm Render (or select another option),
   service region, paid backend plan/disk cost, usage limits, and account
   owner. Creating provider accounts or connecting Git requires the owner's
   account access and explicit approval.
3. **Approve source packaging.** Preserve local scientific files and database
   copies; define a clean deployment artifact/repository that does not
   accidentally upload unapproved archives. Existing tracked data removal,
   archive movement, and history changes are separate approvals.
4. **Approve domain topology.** Select actual frontend/API hostnames. No real
   domain is assumed here. Configure HTTPS and exact CORS only after those
   origins are known.
5. **Prepare reproducible builds.** Pin backend dependencies; test a clean
   install. Configure the frontend with `npm ci`, `npm run build`, and output
   `dist`. Do not commit any host credentials.
6. **Create the approved service resources.** In Render, create a static site
   rooted at `frontend` and a single Python web service rooted at repository
   root. Use the commands above. Choose the paid backend service and attach a
   persistent disk at `/var/data`. This step creates external resources and is
   not authorized by Phase 8E.
7. **Provision the DB with explicit permission.** Using an owner-approved
   secure transfer path, put the canonical DB on the disk. Verify the approved
   hash, SQLite integrity, and all 17 expected counts. Do not run imports or
   migrations against it during provisioning.
8. **Set environment variables.** Set `ENVIRONMENT`, `DEBUG`, `DATABASE_URL`,
   `CORS_ORIGINS`, and `VITE_API_BASE_URL` as described above; verify the
   actual resulting settings without logging sensitive values.
9. **Deploy to staging/review first.** Confirm `/api/health`, OpenAPI and
   representative GET endpoints; test untrusted CORS denial, no credential
   headers, GET-only restrictions, and API responses. Check direct SPA route
   loads and browser console.
10. **Verify persistence.** Restart/redeploy the backend and confirm database
    integrity, row counts, and representative data remain unchanged on the
    mounted path.
11. **Exercise backup and recovery.** Create an off-host backup, restore to a
    separate test path, validate integrity/counts/hashes, and document
    rollback. Do not overwrite the live DB during a rehearsal.
12. **Review public exposure and authorize launch.** Confirm HTTPS, approved
    data rights, access policy, abuse limits, observability, recovery drill,
    and final owner sign-off. No deployment or launch occurs automatically
    from completion of this checklist.

## Remaining blockers and manual decisions

1. **Data distribution and provider transfer:** the current repo includes
   sensitive-to-distribution research artifacts and databases. No license or
   redistribution review is complete. A provider checkout uploads that source
   to an external provider; explicit approval and a safe deployment source
   are prerequisites.
2. **Git history:** tracked `.env` and scientific data have historical
   versions. The current staged deletion does not purge history. Do not
   rewrite history without separate authorization.
3. **Production account and payment:** Render's backend disk requires a paid
   web service. Exact cost was not verified from the accessible Render
   pricing page; the owner must review the account/dashboard quote, limits,
   billing, and region. No account was created.
4. **Real domains/origins:** no approved frontend/API hostname is available.
   The production CORS allowlist cannot be finalized until the hostnames are
   selected.
5. **Database provisioning and backup destination:** no production disk or
   external backup store has been selected. Secure copy, encryption, retention,
   and restore ownership require approval.
6. **Public API protection:** the service has no authentication or rate
   limiting. Confirm that anonymous public read access is intended and
   establish abuse/availability protections.
7. **Health error disclosure:** current health failure responses may expose
   database exception details. Remediate and test before public launch.
8. **Dependency lock:** backend package versions are not pinned. Approve a
   lock/constraints implementation and test before production release.
9. **Operational readiness:** monitoring, logging retention, deployment
   rollback, and tested backup/restore runbooks are not configured.
10. **SQLite scale:** the recommended local-disk approach is single-instance
    and may have deploy downtime. Reconsider only if availability or write
    concurrency requirements exceed it.

## Final preservation verification

Read-only checks performed for this planning phase:

- Canonical `phytostress.db`: 786,432 bytes; SHA-256
  `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`
  (matches the verified baseline). SQLite `PRAGMA integrity_check` returned
  `ok`.
- All 17 canonical table counts match the Phase 8C/8D baseline:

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

- Four source directories: 864 files, 207,905,575 bytes; manifest hash
  `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`.
  Git status showed no changes under those source paths.
- `reference/PhytoStress_TF_Atlas.html` and
  `frontend/prototype-reference/index.html`: each 78,038 bytes and SHA-256
  `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.
  The pre-existing root HTML deletion was not changed.
- At inspection start, the branch was
  `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`; Git status had 149
  entries (62 staged, 50 unstaged, 37 untracked). Existing work was
  preserved. This report is the only file created for Phase 8E and remains
  untracked.
- `git diff --check` and `git diff --cached --check` pass.

## Stop condition

This document is the complete Phase 8E planning deliverable. No service,
account, domain, manifest, database copy, migration, import, or deployment
was created or changed. Stop here and wait for explicit owner approval.
