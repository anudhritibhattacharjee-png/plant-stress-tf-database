# Phase 8A — Deployment Blocker Audit and Remediation Plan

**Audit date:** 2026-11-02  
**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`  
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`

## 1. Executive summary

This was a read-only audit; this report is the only file created. No database,
research asset, backend/frontend source, configuration, ignore rule, Git index,
or history was changed. No service was started, migration or import run, file
removed from tracking, or deployment attempted.

The two previously identified release blockers are real:

1. **Data-distribution decision required before publication.** Ten SQLite
   databases are tracked, including the canonical populated database, eight
   historical snapshots, and one empty database file. There are also 864
   tracked files in the four original research-source directories (about
   207.9 MB); this includes the 117 `.fa`/`.pdb`/`.gz` files cited in Phase 7G,
   plus 41 original FASTA `.txt` files and extensive model, evidence, and
   network artifacts. Git history contains the tracked data; deleting or
   ignoring it in a future commit would not remove it from previous commits.
2. **CORS must be constrained for production.** `backend/app/config.py`
   defaults origins to `["*"]`; `.env.example` also sets wildcard. The
   middleware always adds localhost development origins and enables
   credentials, all methods, and all headers. Production does not currently
   have a separate fail-closed configuration path.

The canonical database passes SQLite `integrity_check`, has 17 tables, and
matches the supplied SHA-256. Its observed table counts match the latest
recorded baseline. Exact duplicates exist among two database pairs and one
AlphaFold archive pair. These are inventory findings, **not deletion
authorization**.

The appropriate next step is a user-approved data-release decision and
preservation plan. Do not remove repository data or rewrite history until
research provenance, redistribution terms, required local workflows, and
retention copies are decided.

## 2. Scope and repository state

The required Phase 7A–7G documents and `README.md` were inspected. The current
worktree already contains substantial prior staged, unstaged, and untracked
work. Before this report was created, the status contained 139 entries:

- 59 staged changes, including staged deletion of `backend/.env` and 58
  tracked Python bytecode files.
- 50 unstaged changes.
- 30 untracked paths, including the existing Phase 6.5–7G work and a root
  `.vite/` cache.

The baseline `git status --porcelain=v1 -z` SHA-256 was
`e291df13a5c632db53b41e6ad0e26ecb9e30f5fb17f713207e89bd6b91882c3b`.
All four biological-source directories were clean in Git at audit time. The
report does not try to reconcile or reinterpret the pre-existing changes.

The existing root `.gitignore` ignores `.env` and `.env.*` except
`.env.example`, Python caches/virtual environments, logs, SQLite transient
sidecars, and common editor/OS files. It does **not** ignore `.db`, `.sqlite`,
source-data directories, or research asset extensions. The frontend ignore
file excludes its generated `node_modules/` and `dist/`. The root `.vite/`
cache is currently untracked and not covered by the root ignore rules.

No tracked Docker/Compose, Procfile, or common platform deployment manifest
was found. README documents local Uvicorn/Vite commands and says that no
production host/deployment configuration is included.

## 3. Complete tracked SQLite database inventory

File sizes and SHA-256 values below are from the current worktree. SQLite
integrity checks were run read-only. “Total rows” sums the 17 application
tables shown by SQLite (including `alembic_version` and `import_audits`).
The main biological counts are shown to distinguish snapshots; historical
files were not opened through application import code or modified.

| Relative path | Bytes | SHA-256 | Classification and observed content | Runtime requirement and recommendation |
|---|---:|---|---|---|
| `phytostress.db` | 786,432 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | Canonical populated database; integrity `ok`; 17 tables, 1,420 rows total; 63 TFs, 46 sequences, 60 structures, 489 interactions. | **Required by the current default API configuration** at the repository root. Preserve the canonical local copy. For production, provide a controlled persistent database artifact/volume; do not bundle it into a public frontend. |
| `phytostress_backup_phase4_5records.db` | 335,872 | `b22084229163bb374a380c4d10416f6bc763c5d9614333fff45fec8f0c2189f8` | Historical phase snapshot; integrity `ok`; 17 tables, 87 rows total, 5 TFs, no sequence/structure/interaction rows. | Not used by current API configuration. Preserve as a historical snapshot in the research archive; no deletion inferred. |
| `phytostress_backup_phase5a_63records.db` | 421,888 | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | Historical phase snapshot; integrity `ok`; 17 tables, 825 rows total, 63 TFs, no sequence/structure/interaction rows. | Not used at runtime. Preserve in the research archive. Byte-identical to `phytostress_backup_pre_fasta_import.db`. |
| `phytostress_backup_pre_alphafold_import.db` | 462,848 | `874b4cb0fbbdf056279deb45e78915868d51985eed32e96033242ed6620227cc` | Pre-AlphaFold snapshot; integrity `ok`; 17 tables, 871 rows total, 63 TFs, 46 sequences, no structures/interactions. | Not used at runtime. Preserve in the historical archive. |
| `phytostress_backup_pre_fasta_import.db` | 421,888 | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | Historical pre-FASTA snapshot; integrity `ok`; same bytes and observed content as `phytostress_backup_phase5a_63records.db`. | Not used at runtime. Retain at least one verified archival copy; any deduplication/removal requires explicit approval and an external preservation copy. |
| `phytostress_backup_pre_full_import.db` | 335,872 | `784b8246bd7d6ead1f0c8c722986757854dab0a09ce39f755518af4c94b8c6c9` | Historical pre-full-import snapshot; integrity `ok`; 17 tables, 88 rows total, 5 TFs. | Not used at runtime. Preserve historically; no deletion inferred. |
| `phytostress_backup_pre_phase6_api.db` | 786,432 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | Snapshot identical to the canonical DB; integrity `ok`; same 17 tables and records. | Not used by current API configuration. Preserve until archive policy is approved; exact duplicate of `phytostress.db`. |
| `phytostress_backup_pre_string_import.db` | 499,712 | `a6c06b23798dbb1a49fe6fa77237d452d6a5b985f8a6ece91f5bb8a76293377f` | Pre-STRING snapshot; integrity `ok`; 17 tables, 931 rows total, 63 TFs, 46 sequences, 60 structures, no interactions. | Not used at runtime. Preserve historically. |
| `phytostress_backup_pre_test_import.db` | 335,872 | `95210d7fcd4ea7ecab2cfc202a351a9acb56f214b869e3aa0f9ffe188b54e68e` | Pre-test-import snapshot; integrity `ok`; 17 tables and 1 total row. | Not used at runtime. Preserve as historical evidence until retention is approved. |
| `scripts/phytostress.db` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Empty, zero-byte SQLite placeholder; opens as an empty database with no tables. | Current application config resolves the repository-root database, not this file. It appears obsolete/placeholder-like but remains a deletion/tracking candidate only; **do not remove without approval**. |

All ten database paths are tracked in Git. Exact duplicate database pairs:

- `phytostress.db` and `phytostress_backup_pre_phase6_api.db`.
- `phytostress_backup_phase5a_63records.db` and
  `phytostress_backup_pre_fasta_import.db`.

The audit does not prove that these historical snapshots are scientifically
disposable; matching bytes only establishes identical content at audit time.

## 4. Canonical database verification

The canonical `phytostress.db` is 786,432 bytes. Its read-only SHA-256 is
`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`, matching
the supplied baseline. `PRAGMA integrity_check` returned `ok`. Counts:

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

The API config computes the default absolute database path from the backend
module/repository root, rather than the process working directory. The pytest
fixture copies this canonical file to a temporary path and asserts that the
application engine does not point at the canonical file; individual tests
also use in-memory databases. However, the fixture **requires the canonical
file to exist** as its starting seed. If the file is removed from Git tracking,
test fixtures must be decoupled from that production database or provided a
separately approved test seed before a clean clone can run the suite.

### Recommended database lifecycle

- **Local development:** keep a developer-controlled canonical DB outside
  public static assets; use a documented local path or ignored local data
  directory only after a separately approved configuration change. Maintain
  a checksum and known seed provenance.
- **Testing:** use isolated temporary/in-memory databases and a sanitized,
  versioned fixture if representative seed rows are required. Tests must never
  write to the canonical file.
- **Production:** for a small, read-mostly single-instance deployment, SQLite
  can be suitable on durable persistent storage with one API instance and
  controlled writes/import windows. The current app's GET API fits that shape
  more closely than a horizontally scaled writer service, but the host must
  preserve the file across restarts and deploys. A missing SQLite path can be
  created by SQLite on first connection; startup/readiness should validate
  required schema/content rather than treat connectivity alone as a usable
  seeded database.
- **Backups/restores:** use SQLite's online backup facility or another
  consistent snapshot procedure, retain dated immutable copies away from the
  application host, record hashes, and exercise a restore into a separate
  location. Do not copy a live DB file blindly while writes are occurring.
- **Historical snapshots:** retain the existing named phase backups in a
  controlled research archive with provenance and a manifest. This phase
  does not recommend deleting or rewriting any of them.
- **Scaling:** do not migrate database technology in this phase. Revisit a
  server database only if multiple API instances, concurrent writes,
  availability, or operational requirements exceed a durable single-file
  SQLite architecture.

## 5. Biological assets and source-directory inventory

The 864 Git-tracked files under the four source roots total 207,905,575 bytes
(about 198.2 MiB). Directory totals and file types:

| Relative source directory | Files | Bytes | Tracked extensions / counts | Classification |
|---|---:|---:|---|---|
| `AlphaFold -20261008T053401Z-1-001/` | 303 | 156,440,899 | 60 `.pdb`, 13 `.gz`, 38 `.a3m`, 12 `.m8`, 12 `.bibtex`, 12 `.csv`, 84 `.json`, 36 `.png`, 12 `.sh`, 24 `.txt` | Original model inputs, alignment/intermediate files, predicted structures, diagnostics, metadata, scripts and archives. Keep for scientific provenance/reproducibility; do not call any generated file disposable without review. |
| `Cytoscape protein interactions-20261008T053406Z-1-001/` | 32 | 3,254,043 | 32 `.png` | Existing interaction-network image outputs. Not required by the current API/frontend runtime; preserve as research artifacts. The app does not infer network data from them. |
| `FASTA sequence of TFs-20261008T053415Z-1-001/` | 41 | 24,583 | 41 `.txt` | Original transcription-factor FASTA source records. Required by the FASTA importer/validator at their current default paths; not required by the running API after records have been imported. |
| `STRING database information-20261008T053421Z-1-001/` | 488 | 48,186,050 | 44 `.fa`, 90 `.png`, 44 `.svg`, 266 `.tsv`, 44 `.xml` | STRING package sequences, source tables, network/evidence images, vector assets and metadata. Required by current STRING import/validation workflows; not read by ordinary API requests or the React UI. |

The Phase 7G count of 117 means the 44 STRING-derived `.fa` files, 60
AlphaFold `.pdb` files, and 13 AlphaFold `.gz` archives. It did **not** include
the 41 original FASTA `.txt` files, 158 `.png` files, 44 `.svg` files, or
other import/intermediate records. Thus 117 is a useful file-type subset, not
the complete research archive size.

For path-level identification, the tracked inventory is reproducible with
`git ls-files` scoped to the four directory paths above; their current path
and content manifest is SHA-256
`a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`.
The manifest is computed in sorted relative-path order over every tracked file
in those four source roots, hashing each file and then hashing the sequence
`relative_path NUL byte_length NUL file_SHA256 LF`. All 864 paths were present
in the worktree and none had a Git status change.

Additional exact duplicate-content observations in the source roots:

- `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/out.tar.gz`
  and `out.tar(1).gz` are byte-identical (SHA-256
  `4b84e50b5ea7732e50ce05c5225e1cb6d5888a45fc686d26214009916267b518`).
- Twelve AlphaFold `*.done.txt` marker files are zero bytes and therefore
  identical in content; their distinct paths may still encode per-run
  provenance.

Other tracked research-adjacent files include
`data/raw/Transcription factors regulating plant stress (1).xlsm` (source
workbook), `data/raw/prototype_63_records.json` (input used by the general
data importer), `data/test/test_records.json` (input to the test-data
importer), `reference/PhytoStress_TF_Atlas.html`, and the copied
`frontend/prototype-reference/index.html`. The latter two HTML files are
byte-identical: 78,038 bytes and SHA-256
`63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.
The separate root `PhytoStress_TF_Atlas.html` remains a pre-existing
unstaged deletion in the worktree; it was not restored or altered by this
audit.

### Runtime, provenance and storage classification

- **Required for current API runtime:** the configured canonical SQLite
  database. API responses contain sequence records and structure metadata
  from that database. No PDB, source archive, PNG, or arbitrary path is
  delivered by a current backend static-media route.
- **Required for current import/revalidation workflows:** workbook/JSON
  inputs and the FASTA, AlphaFold, STRING, and Cytoscape source trees at their
  current default locations. Importers/validators hard-code or default these
  repository-relative paths; moving them requires a separately approved
  configuration/path update.
- **Research provenance/reproducibility:** historical DB snapshots, original
  FASTA and STRING source tables/sequences, AlphaFold inputs and result
  metadata, model PDBs, diagnostics, network images, and source archives.
  Their exact redistributability has not been reviewed.
- **Generated/intermediate or temporary-looking, but retained:** AlphaFold
  rank outputs, diagnostic PNGs, alignment files, `.done.txt` markers, and
  duplicate-named archive. Their origin does not imply they can be discarded.
  Confirm provenance and restore/recompute requirements before any retention
  decision.
- **Future deployment storage:** keep research-only inputs and historical
  snapshots outside the deployable application package, in an access-controlled
  archive with a versioned checksum manifest. If approved user-facing PDB or
  image delivery is added later, use a record-keyed API/object-storage design
  with allowlisted assets and no browser-controlled filesystem paths. No
  external service was selected or contacted.

## 6. Git tracking and history assessment

All ten `.db` files are tracked. The root ignore file does not prevent tracking
of these files or biological data. The 864 research-source files listed above
are also tracked. Git history shows the biological source trees were added in
the initial project setup commit dated 2026-10-23. The canonical database has
an additional modification dated 2026-10-26; the pre-Phase-6 snapshot was
added in a later 2026-10-30 commit.

`backend/.env` is currently deleted in the index, but `git log --all` shows it
was tracked from the initial project setup and appears in subsequent commit
history. Its values were **not read** during this audit. The staged deletion
does not purge its bytes from earlier commits. If it ever contained a live
credential, history readers/clones may still have it; arrange a secret-history
review and rotate any exposed credentials before publication. Do not paste
secret values into an issue, report, or support request.

### Recommended repository/data separation

1. Preserve an authoritative, access-controlled research archive containing
   the original inputs, outputs, historical database snapshots, and a
   checksum/provenance manifest.
2. Decide which derived records/assets have permission for public
   redistribution. A lean application repository should contain code,
   migrations, tests, documentation, lockfiles, and small non-sensitive
   fixtures—not historical databases or raw research archives by default.
3. Keep the canonical development database available locally through an
   explicitly configured ignored path or separately obtained approved data
   package. Preserve the existing repository-root path until its replacement
   is implemented and tested.
4. Make tests independent of the production database before removing it from
   the repository. Supply a clearly labelled test fixture only if its data
   distribution is approved.
5. After approval, update `.gitignore` and use index-only removal for chosen
   tracked data while keeping local copies. Verify the local hashes and run
   import/test workflows before any final commit. This changes future history
   and clean-clone behavior, even if local files remain.
6. Preserve backups in the research archive, not as redundant production
   deployment files. The two byte-identical backup pairs may be deduplicated
   only after explicit retention approval and a verified external copy.

Git LFS is not a blanket remedy: LFS pointers still distribute the asset to
authorized repository users, consume storage/bandwidth, require LFS support
for clones/CI, and do not rewrite ordinary Git history already containing
the bytes. It may be appropriate for a small, approved, versioned set of
redistributable binary assets that must remain tied to code history. It is not
the default recommendation for mutable SQLite databases, backups, or the full
research archive.

Removing data from a new commit does not erase it from prior Git commits,
clones, forks, caches, or already-downloaded bundles. This phase did not
rewrite history or force-push. If a separate privacy/license/secret decision
requires history purging, obtain explicit approval, coordinate all branches
and collaborators, preserve a controlled pre-rewrite backup, rewrite
references, force-update the remote, and require clones to be refreshed. That
action can invalidate existing clone histories and is outside this plan's
authorization.

## 7. CORS security findings and proposed design

### Current implementation

| Setting | Observed behavior |
|---|---|
| Origin source | `CORS_ORIGINS` is read by Pydantic settings from `backend/.env` or process environment. |
| Default | `["*"]` in `backend/app/config.py`; `backend/.env.example` also contains `CORS_ORIGINS=["*"]`. |
| Parsing | Comma-separated strings are split; list values are retained. For an unrecognized/empty value, the validator returns `["*"]`. This is a permissive fallback rather than a production validation error. |
| Additional origins | `backend/app/main.py` unconditionally includes `localhost` and `127.0.0.1` at ports 3000 and 5173, then appends configured origins. The actual Vite development port is 4173; wildcard currently masks this difference. |
| Credentials | `allow_credentials=True` for all environments. |
| Methods/headers | `allow_methods=["*"]` and `allow_headers=["*"]`. The app currently exposes GET API operations. |
| Middleware | FastAPI `CORSMiddleware`; no environment-specific production branch or startup guard. CORS is not authentication or authorization. |

The combination of wildcard origins, credential support, permissive fallback,
and unconditional development origins is not an appropriate production
allowlist. The frontend API client uses `fetch` without setting credential
inclusion; the current read-only API has no documented cookie-based
authentication requirement.

### Proposed environment-based design (not implemented)

- Use `ENVIRONMENT` to select explicit development vs production validation.
- For development, permit known local frontend origins explicitly, including
  the configured Vite origin `http://127.0.0.1:4173` and/or
  `http://localhost:4173`; retain ports 5173/3000 only if a developer workflow
  actually needs them. Do not rely on `"*"` as the development shortcut.
- For production, require `CORS_ORIGINS` to be present, non-empty, and composed
  of exact trusted origins configured by the operator. Reject `"*"`, malformed
  origin strings, URL paths, and wildcard subdomains at application startup
  with a clear configuration error. Do not embed deployment-specific
  domains in source code.
- Set `allow_credentials=False` unless an approved authentication design
  actually requires cross-origin cookies/credentials. If credentials are
  required later, require explicit origins and verify that wildcard is
  impossible in every configuration path.
- Restrict methods to the API's actual need (currently GET; preflight handling
  remains middleware behavior) and headers to required values such as
  `Accept`/`Content-Type`. Add authorization headers only if a future approved
  auth feature needs them.
- Use a same-origin reverse proxy for the deployed UI/API where feasible; CORS
  is then not needed for browser calls across origins. Retain the origin
  allowlist for any supported separate-origin deployment.
- Add unit tests for development defaults, missing production configuration,
  empty/malformed values, wildcard rejection, credential/wildcard invariants,
  exact origin matching, and allowed/denied preflight requests.

The final production origins, credential policy, and hosting topology require
operator/user approval; none is inferred here.

## 8. Additional production configuration findings

- **Database configuration and startup:** `DATABASE_URL` can override the
  repository-root SQLite path; relative SQLite paths resolve from the
  repository root. The current API is started with
  `uvicorn backend.app.main:app --reload` for development (the README also
  documents a legacy import path). Production should omit `--reload`, set
  `DEBUG=false`, set the database path to durable storage, and verify schema
  and required seed data at readiness/startup. A successful SQLite
  connectivity health check alone does not prove the expected schema/data is
  present.
- **Tests/data coupling:** `backend/tests/conftest.py` copies the canonical
  database before setting the application `DATABASE_URL` to a temporary DB.
  This protects the canonical file during tests, but a clean clone without
  that file cannot collect/run that fixture as written. Decouple tests before
  removing the DB from repository distribution.
- **Frontend build/API URL:** `frontend/package.json` has `dev`, `build`, and
  `preview` scripts. Vite dev proxies `/api` to local port 8000 without
  rewriting the prefix. `VITE_API_BASE_URL` is compiled into the public
  frontend bundle; it is a URL, not a secret. The default `/api` suits a
  same-origin reverse proxy. Production needs SPA fallback for React routes
  and a `/api/*` proxy to FastAPI. No production proxy/hosting manifest is
  present.
- **Debug default:** `DEBUG=True` is the settings default. The current
  `FastAPI` constructor does not pass this setting as its `debug` argument, so
  its effective behavior should be confirmed; nevertheless production
  configuration should set `DEBUG=false` and tests should assert the intended
  production behavior.
- **Health error detail:** `backend/app/routers/health.py` returns the raw
  exception string in its HTTP 503 detail. That may expose database path or
  driver diagnostics. Prefer a generic client response and server-side
  structured logging with a request/correlation identifier; test that the
  public body does not reveal the underlying exception.
- **Logging/monitoring:** no application logging configuration was found in
  the inspected app/router setup. Uvicorn's process output is not a full
  operational logging/monitoring strategy. Define access/error log retention,
  health/readiness monitoring, and alerting for deployment. Do not log
  secrets or raw biological data unnecessarily.
- **Secrets:** the `.env` file is tracked in Git history despite the current
  staged deletion and ignore pattern. `.env.example` is the safe template;
  verify it contains placeholders only. Use deployment-native secret
  injection after a host is selected; do not commit runtime `.env` files.
- **Dependency/security maintenance:** the README notes no production host.
  Prior Phase 7G npm audit reported no frontend advisories at that time, but
  there is no equivalent Python advisory result in this audit. Add repeatable
  dependency checks for both ecosystems before public release.
- **Current UI/API limits:** the frontend does not serve PDB or PNG assets,
  has no 3D viewer or network reconstruction, and omits distinct plant/family/
  stress/paper/target/pathway catalogues. These are known product limits, not
  database corruption or reasons to expose research paths.

## 9. Risk classification

| ID | Severity | Finding and impact | Scope | Recommended change | Approval/data/history impact |
|---|---|---|---|---|---|
| R1 | **High** | The canonical DB, historical snapshots, and source archives are tracked. A public repository/release would distribute them, potentially contrary to data/license/provenance expectations; prior commits retain them. | Publication/deployment; all clones already have tracked content. | Decide distribution rights; keep an authoritative private archive; exclude unapproved data from future release packaging and then remove selected paths from tracking while retaining local copies. Consider history purging only if separately required. | Requires explicit data-publication and retention approval. Index removal changes clone/CI behavior; history rewrite is high-impact and separately approved. |
| R2 | **High** | Wildcard CORS configuration and `allow_credentials=True`, plus development origins always included, expand cross-origin browser access. CORS is not authentication. | Production; development configuration is also overly permissive. | Fail closed in production with exact origins, reject wildcard, disable credentials unless explicitly required, narrow methods/headers. | Requires approval of trusted origin list and credential policy; changes backend config and CORS tests, not biological records. |
| R3 | **Medium** | `backend/.env` was tracked through multiple commits and is now staged for deletion. Its contents were deliberately not read; any real credential in history may remain exposed. | Git history/clones and any publication. | Conduct an authorized secret-history scan without printing values; rotate any live/exposed credentials; decide separately whether history rewrite is necessary. | User/security-owner approval for scanning/remediation; rotation affects external credentials; history rewrite affects all clones. |
| R4 | **Medium** | Test fixture requires and copies the canonical database; clean clones cannot run that fixture if the DB is externalized. | Development/CI and future repository cleanup. | Replace with isolated schema-built/sanitized test fixtures or an approved test-data artifact before untracking canonical DB. Keep explicit guard against production DB connections. | Requires code/test changes after approval; biological production data need not be changed. |
| R5 | **Medium** | SQLite path is a repository-relative local file. Ephemeral storage can lose it; a missing file can become an empty SQLite DB on first connect, while health currently tests connectivity only. | Production. | Provide durable persistent storage; validate schema and required data; implement verified backups/restores and readiness checks. | Host/storage and retention decisions require approval; no schema migration necessarily required. |
| R6 | **Medium** | Health endpoint returns the raw database exception string to clients. | Public API/deployment. | Return stable generic 503 detail and log diagnostics server-side without secrets/paths. | Backend and test changes require approval; no database impact. |
| R7 | **Medium** | `DEBUG=True` is default, though not wired into the visible FastAPI constructor; effective debug behavior is not established by this inspection. | Production configuration. | Set explicit production value and test effective app settings before launch. | Configuration/test change requires approval; no data/history effect. |
| R8 | **Medium** | No production host, reverse proxy, SPA fallback, backup procedure, monitoring, rate limit, or Python dependency audit is configured/reported. The API is read-only by route but unauthenticated. | Production. | Select deployment topology; configure HTTPS, same-origin API proxy where possible, durable storage, limits, monitoring, Python audit and operational runbooks. | Hosting/security policy choices require approval; no credentials/domains/services are assumed. |
| R9 | **Low** | Exact duplicate DB/AlphaFold archive copies and 12 zero-byte per-model markers add redundant tracked content; the 0-byte `scripts/phytostress.db` is not the configured runtime database. | Repository maintenance. | Preserve until external archive/provenance policy is agreed; then consider deduplication or index-only removal where justified. | Explicit retention approval required before removing any path; local data must be preserved. |
| R10 | **Informational** | Asset history remains in commits even if files are ignored or removed from the latest tree; clones/forks may retain it. | Git hosting and collaborators. | Explain this in release procedure; if purge is required, handle as a separately approved coordinated history operation. | History rewrite and force-push are high-impact and not authorized by this phase. |

No Critical finding was substantiated by this read-only scope.

## 10. Recommended repository organization

Keep application code and data lifecycle distinct:

```text
repository/
  backend/                 API code, models, routers, tests
  frontend/                React/Vite source and static app assets only
  migrations/              schema history
  scripts/                 import and validation programs
  docs/                     architecture, provenance, operations and runbooks
  data/                     small approved test fixtures only (if needed)

outside deployable repo:
  development database     retained local canonical SQLite copy
  research archive         source inputs, outputs, historical snapshots
  production database      durable managed file/volume with backup policy
  public media             only if later approved, allowlisted and served safely
```

This is a target proposal, not a request to move files now. The database and
source trees currently live at root and importer/validator paths assume that
layout; any relocation requires preserving local copies and updating those
path contracts with tests.

## 11. Remediation sequence and expected file impact

All steps below require separate approval before implementation.

| Order | Action | Expected files/surfaces | Required verification |
|---:|---|---|---|
| 1 | Decide repository visibility, data rights, release scope, database distribution, archival retention and whether history cleanup is needed. | Decision record/docs only; no data file changes in the decision step. | Confirm every dataset's provenance/license and intended audience; define the exact approved asset manifest. |
| 2 | Preserve canonical DB, snapshots and source archives in a controlled archive; produce a signed/checked manifest and verify a restore/copy before any Git tracking change. | External archive/operations documentation; optionally a manifest document if approved. | Compare hashes; open DB copies read-only; verify 17 table counts; prove source file count and recovery access. |
| 3 | Make testing independent from the canonical production DB. | `backend/tests/conftest.py`, related backend tests, test fixture data, possibly README. | Full pytest suite on a clean clone with no production DB; assert test engine never resolves to production path; production DB hash unchanged. |
| 4 | After data approval, add precise ignore rules and remove only approved data paths from Git tracking while retaining local files. | Root `.gitignore`; selected `.db`/research paths in the index; README and data instructions. Possibly importer/validator tests. | Verify files still exist locally and match archive hashes; clean clone excludes them; app/test/import setup reports missing data clearly; ensure no accidental file deletions. |
| 5 | Update source-path configuration only if selected research directories leave the repository. | `scripts/importers/`, `scripts/validators/`, relevant `backend/tests/`, possibly `backend/app/config.py` if DB path changes. | Run import/validator tests against a safe isolated copy and external source fixture; no production DB writes. |
| 6 | Harden CORS by environment with strict production validation and tests. | `backend/app/config.py`, `backend/app/main.py`, `backend/.env.example`, CORS-specific tests, README. | Test explicit local origins, exact production origins, missing/malformed/wildcard rejection, preflight allow/deny, credential policy and normal API requests. |
| 7 | Harden readiness/error reporting and explicit production defaults; add logging without leaking secrets. | `backend/app/routers/health.py`, `backend/app/main.py`, `backend/app/config.py`, tests, deployment docs. | Startup/readiness against valid and missing-schema DBs; ensure public errors omit filesystem/driver details; verify logs omit secrets; `DEBUG=false` behavior. |
| 8 | Select and configure production hosting, persistent storage, HTTPS, proxy/SPA fallback, request limits, monitoring, Python dependency scans, and backup/restore. | Deployment-specific files/workflows, README/runbooks, possibly frontend `.env.example` or Vite configuration if topology requires it. | Deploy to an approved staging environment; direct-route refresh, `/api` forwarding, CORS, persistence, restore drill, security/config checks. |
| 9 | If separately required, coordinate a Git-history purge for sensitive data/credentials. | Git refs/history and remote repository maintenance; no source-code-only solution. | Verify rewritten refs, remote state, secret revocation, clone refresh instructions and collaborators' access. Do not force-push without explicit approval. |

Do not implement every row as one large cleanup. Data retention, testing
decoupling, CORS policy, hosting, and optional history rewrite are separate
decisions and should be approved individually.

## 12. Actions requiring explicit user approval

- Whether the GitHub repository will be public/private and which biological
  data may be distributed.
- Which canonical database and historical backups remain in Git, move to a
  controlled archive, or are supplied by another approved mechanism.
- Any removal from Git tracking, even if the local data file is preserved.
- Any deduplication or deletion of historical/research files.
- Changes to test fixtures and importer/validator source-path behavior.
- Exact CORS production origins, whether credentials are needed, and API
  exposure/rate-limit/authentication policy.
- Health/logging/configuration changes.
- Production hosting provider, domain/origins, persistent storage,
  backup-retention and restore procedures, or external object storage.
- Secret scanning/history review and credential rotation if a real secret is
  discovered.
- Any Git history rewrite, force-push, or clone refresh.
- Deployment or publication of any artifact.

## 13. Verification performed for this phase

- Canonical DB SHA-256 is unchanged from the supplied baseline:
  `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`.
- Canonical DB `PRAGMA integrity_check` returned `ok`; all 17 table counts
  above were read from a read-only SQLite connection.
- All ten tracked database file hashes, sizes and SQLite integrity statuses
  were inventoried. Historical DBs and biological source assets were not
  written.
- All 864 tracked files in the four source roots were present, had no Git
  status changes, and produced the source manifest hash listed above.
- The reference prototype and `frontend/prototype-reference/index.html` have
  matching size and SHA-256. The root prototype remains a pre-existing
  unstaged deletion and was not restored.
- No application code or configuration was changed by this phase; only this
  report was added.
- `git diff --check` and `git diff --cached --check` both passed before the
  report was created.
- The pre-report Git status fingerprint and counts are recorded above. After
  report creation, the expected status difference is this one new untracked
  report; all previous staged, unstaged, and untracked work must remain
  unchanged.

## 14. Stop condition

This report is the complete Phase 8A deliverable. No remediation has been
implemented. Stop here and wait for explicit approval before changing data
tracking, source paths, database configuration, CORS, backend behavior,
deployment configuration, or Git history.
