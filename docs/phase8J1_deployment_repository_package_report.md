# Phase 8J.1 — Deployment Repository Package Report

**Status:** Local-only package prepared for owner inspection. No GitHub repository, remote, deployment, or public data release was created.

## 1. Executive summary

The application-only package is at `..\phytostress-github-release-candidate\` relative to the original worktree:

`C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\phytostress-github-release-candidate`

It contains 72 files: 71 application files from the verified Phase 8H allowlist, plus a deployment-oriented README in place of the old candidate README. During final verification, the existing candidate's `source/` directory had 71 files and was missing `backend/requirements.txt`. That approved file was restored to this package from the original worktree only after verifying its SHA-256 matched the Phase 8H manifest (`1723e86477c09614dc6afb02418fb26392f1f74c2bdba2ffd80b91f0822a32bd`). The candidate itself was not changed. The package path set matches the approved 72-file Phase 8H manifest. The package contains no database, research archive, Git history, local environment file, dependency cache, build output, or test data.

The package is not operational for scientific records until a compatible database is provisioned separately through an explicitly owner-approved process. Database redistribution rights and complete attribution remain unresolved. The production trusted-proxy configuration is also unresolved. Linux compatibility, mobile-width verification, and a fresh frontend production build are **NOT VERIFIED**; Node.js/npm were unavailable on PATH.

## 2. Candidate location and contents

The package is a sibling of the original worktree, outside the original Git repository. The 72-file allowlist is from `docs/phase8H_deployment_source_isolation_report.md`. No uncertain source file was added. The new README replaces the earlier candidate README because it documents this source-only package and its current operational blockers. The final candidate-source recheck found its approved `backend/requirements.txt` absent; the package copy was reconstructed from the original worktree file after its checksum matched the allowlist. The candidate was left untouched.

### Complete package manifest

Paths are relative to the package root. SHA-256 values were computed from the current package bytes. Each file is included because it is part of the reviewed application allowlist and is needed for runtime, build, dependency resolution, or deployment operation documentation.

| Relative path | Purpose and inclusion reason | SHA-256 |
|---|---|---|
| `.python-version` | Selects the documented Python runtime version. | `48d0992617133b1e48ec7bbb2b7582a859e50bf1ec472b38611cf0cfee5d3fa5` |
| `backend/app/__init__.py` | Makes the FastAPI application package importable. | `ec890dc3d27c2a5e7bf1a92c9b8dc3271b0238c86e7c88ad5f97b0273de9547c` |
| `backend/app/config.py` | Loads and validates runtime environment configuration. | `9540897ac9d10ff838b6f4d60f3870aa7b27c21448cb1da4667fefd37db4dc4b` |
| `backend/app/database.py` | Configures SQLAlchemy database connectivity and sessions. | `996b516ccc41372593829a0ea4e61de702383e79b60c048c96539365342b6bf8` |
| `backend/app/main.py` | FastAPI application factory, middleware, and route wiring. | `b18831894188160324724a299bab43aac4178fe06c856198884e1b413830aac8` |
| `backend/app/models/__init__.py` | Exposes SQLAlchemy model definitions for application imports. | `1b9c93d3c664a1f042500c4d0aa61587994738dc4c415082d80ad426845a706b` |
| `backend/app/models/audit.py` | Maps import-audit records used by the application schema. | `236839a184ac19692668cfa9b3c8998f9abc6572f9406d52141cf5ff5666bb40` |
| `backend/app/models/family.py` | Maps transcription-factor family records. | `7ec346551bbcf098e4e59738b337b4aa3b3405a7321e68319fecadaf231300b0` |
| `backend/app/models/identifier.py` | Maps external and project TF identifiers. | `eb43c5a810a13adc10e3021a11ddd015b5edda76020500bab96b72413d9c2701` |
| `backend/app/models/interaction.py` | Maps protein interaction records. | `874d3cc65a210ba6159d73568c1df9aba3841978947d15d99681c961460c24dc` |
| `backend/app/models/paper.py` | Maps research paper and citation records. | `95130df43f49ad4a2e9c12d91f3b7e9c9f9d38802a5ed8521f025dfb82c28a8c` |
| `backend/app/models/plant.py` | Maps plant species records. | `79dedf9c46d6411158e215b7772015b4b59e84df101cf6cc9219fa2e31fa0e69` |
| `backend/app/models/sequence.py` | Maps protein sequence records. | `b2719451d31594c9cecea5f5d509594137741377ce6df2bf606402a6899b9c24` |
| `backend/app/models/stress.py` | Maps stress-condition and TF association records. | `bac12670cc4a38ef2c4dc6ae88b4a6ebde9c1d27faeb82ae7f4febcc5e347943` |
| `backend/app/models/structure.py` | Maps protein structure metadata. | `7e6df0cfb5c8d584a4bd411e158cf5696c4bd9eabd7b1491893e72545d59e4ee` |
| `backend/app/models/target.py` | Maps target-gene and TF association records. | `86bdfda402ab8948d461c28c29663fa82b09e8fb4a99093231579d34048def51` |
| `backend/app/models/tf.py` | Maps transcription-factor records. | `e91603b7249c8d678bf4d7e06c113107881b033e8a178733bd7b01f4b963d41f` |
| `backend/app/rate_limit.py` | Provides the existing in-process request limiter and proxy-aware client identification. | `3c427ca77fac9178797f1c676e9a7f2ace0a06c6a745b941e9a0f9756618e37c` |
| `backend/app/routers/__init__.py` | Exposes the FastAPI router package. | `ba8013f31540ecba89c28737bd10a449b448794b89d29fe75fcf783429f61cf3` |
| `backend/app/routers/dependencies.py` | Provides shared API route dependencies. | `176912342e0fe6b621797231263dfc33d0a44ac281534163a0f3dc5b2cc06a3b` |
| `backend/app/routers/families.py` | Implements family API routes. | `03aced2cf53b2f3178f7772da12d3ce069325b0d67f2c82c7db29bb1acbd0123` |
| `backend/app/routers/health.py` | Implements health liveness and database readiness routes. | `0fca1e6271b3c496a9dea1c5b37a0468e2c3efda298a7cc8d03da209d403f9ac` |
| `backend/app/routers/interactions.py` | Implements protein-interaction API routes. | `79cd7330884c2c86ff51ebeac772d1275aa8d24c0ac7b0eacf89debd11366354` |
| `backend/app/routers/papers.py` | Implements research-paper API routes. | `a6e94c31536edf6a0c1cba013d22e321f80c407682e79ccc1ed2f32ab9ac8ada` |
| `backend/app/routers/pathways.py` | Implements pathway API routes. | `5472c889c368e475f2ec9bb66a5e97b7fb59519d41db87af5e340c39e042fd59` |
| `backend/app/routers/plants.py` | Implements plant API routes. | `309408279732d89fb4f1498170c3723357b92c9608e2c9f572b82c65655a8fe0` |
| `backend/app/routers/search.py` | Implements search API routes. | `11276d7beaf71e9647ab65b64a30abfeff4c3df44709d951d3358f05abdd7449` |
| `backend/app/routers/sequences.py` | Implements protein-sequence API routes. | `c288ca295cd7f7fa6939ce28c7e8d4ad70e9ddf78358d5b0ef6307ca8295eb9b` |
| `backend/app/routers/stress_conditions.py` | Implements stress-condition API routes. | `a85e33473f12cb2d5d22b4294d6803a7204e39faa824b1a5199f55ae7d5f3b95` |
| `backend/app/routers/structures.py` | Implements protein-structure metadata API routes. | `f5c4584f0456dea7fb24056d64522ababe315d35571574884e8d06326fcb23c0` |
| `backend/app/routers/targets.py` | Implements target-gene API routes. | `eac00e2bc0e317aad43b51c1d6c8d86cc68a8f1730cffe19f9421614e608bb1c` |
| `backend/app/routers/transcription_factors.py` | Implements transcription-factor catalogue and profile API routes. | `f2188251f7926a1d8c9752445d25e3eb0701f15dbf1494e76449ba9b2c1d3c4c` |
| `backend/app/schemas/__init__.py` | Exposes Pydantic response schemas. | `a31931b3a115f32acc2a3feba08c1d5ef5d0993cb17c413ddb8a4c8ce03a12d6` |
| `backend/app/schemas/families.py` | Defines family API response schemas. | `9d15265131da0c9ce50dfba99bcaf6de984e88850a1ba8338a554beb71751d78` |
| `backend/app/schemas/interactions.py` | Defines interaction API response schemas. | `ce612f99bbb7721f04fa81ed710c94eb7610f17b3a3ecca77655bbf6b60c6cac` |
| `backend/app/schemas/pagination.py` | Defines shared pagination schema. | `437ba67b86567b771451674db951e0aa7f34124815d0ef2a0a1099bebfda49c3` |
| `backend/app/schemas/papers.py` | Defines research-paper response schemas. | `af5e4df6d0adf3f74fe7d95f9eaf9c36e02b04a25384100836099b30f620e7f4` |
| `backend/app/schemas/pathways.py` | Defines pathway response schemas. | `224fbe328931b81fac208470386f3c80327d84cfa4e0231c54e045b2900f355e` |
| `backend/app/schemas/plants.py` | Defines plant response schemas. | `a8d37fab26b672b0ab65ce39a6b53a17acf0b44f2cdfe887944e1e35a3101d81` |
| `backend/app/schemas/search.py` | Defines search response schemas. | `a838b57df316214fd0cdc94962c5635a4bf0f91f6bdc52f8dd715ed24aaeb977` |
| `backend/app/schemas/sequences.py` | Defines sequence response schemas. | `1d28c36ec0f256b54831c417496519a603debd859a7ff3144f967335d404d472` |
| `backend/app/schemas/stress_conditions.py` | Defines stress-condition response schemas. | `a052c24f7598b4856fee09dcabbbaab98a73c388425baa57efdbb6dc57f9c604` |
| `backend/app/schemas/structures.py` | Defines structure-metadata response schemas. | `b0c9f97b7cc139d0b8ffd93131c9885b7dda174c6ee7c044db7be2a686b51144` |
| `backend/app/schemas/targets.py` | Defines target-gene response schemas. | `cb1dd4a13663ef341ef8f74d6ff015751ae9adb6557351042f33c3fb3dc539f1` |
| `backend/app/schemas/transcription_factors.py` | Defines transcription-factor response schemas. | `55a7d36e5e84cd22e6237dcc636f9e56a3696ca990c79bb76b00c9e135f48ce2` |
| `backend/app/services/__init__.py` | Makes the backend services package importable. | `c3670d6bae71a01c767f7d474cbb8911bf86404a0e4b0a46e6d1a5da864d4999` |
| `backend/requirements.txt` | Pins backend runtime dependencies for installation. | `1723e86477c09614dc6afb02418fb26392f1f74c2bdba2ffd80b91f0822a32bd` |
| `frontend/index.html` | Vite HTML entry point for the React application. | `d072d74a27064001d8fdc8919d9b9dcd18f36c647defe5959e09daef6e439fdd` |
| `frontend/package.json` | Declares frontend dependencies and npm build scripts. | `c558e3f62cf19466fad755b95be8bd76b053ac1b83ae2e6722ee2302de2243a2` |
| `frontend/package-lock.json` | Locks the frontend dependency graph for reproducible `npm ci`. | `66ae4a068eccb00c5461153a53d5b712bd4b05ed3d6f98bde028d066e3424324` |
| `frontend/src/App.jsx` | Defines the React application routes and page composition. | `3a5aa900a118d8bbed91922b769e8a1446758bb146c79bb7d5243ee9e1ce4bf1` |
| `frontend/src/components/HealthStatus.jsx` | Renders frontend health status. | `b785381f91257e26c6eac94375792f955aadf847d14d00db6056f126abc9b626` |
| `frontend/src/components/MetricCard.jsx` | Renders dashboard metric cards. | `79bc7f2a9351e4aa2bef5fe7cfd9d135cb1ff226e0887de30acc6dcdff1e125b` |
| `frontend/src/components/PageHeading.jsx` | Renders shared page headings. | `fa0996f13fa38a9b7841843385e8cac8cafe8258eea14180116af5128af35f78` |
| `frontend/src/components/PaginationControls.jsx` | Renders catalogue pagination controls. | `e10ed9f230b691c080a8547f766280fa7161fdc723ccf6415ab346fbb6709277` |
| `frontend/src/components/ProfileSection.jsx` | Renders grouped transcription-factor profile sections. | `d8c7152d5519d99e05ba4cbb592c568fd428c8fcf9101a9e372932be8f395482` |
| `frontend/src/components/RequestStates.jsx` | Renders shared loading, empty, and error states. | `cb6831f45629963aa33612521a0da834fd25995175b42bee3551bdf58eba9c73` |
| `frontend/src/components/TranscriptionFactorCard.jsx` | Renders a transcription-factor catalogue card. | `a64bb1747c9e4cbf981d6e1901abcb2cb84c2381787a6a832c95b29b881286af` |
| `frontend/src/hooks/useApiResource.js` | Provides shared API resource loading state. | `1303d7d3a3db54abfd55b49ab1305f6ee353c7cac31ec77716cd1b6320f684bd` |
| `frontend/src/hooks/useDebouncedValue.js` | Provides debounced search input state. | `628891d5d38c49a2845e8a1986bbfd6cd776cea9e66c479af6bf0ed1761650d5` |
| `frontend/src/hooks/useHealthStatus.js` | Fetches and tracks API health state. | `93e6844d4bbcb67547b28527033f18451603417d0b83c3e6acb97aeb732badc1` |
| `frontend/src/main.jsx` | Mounts the React application in the Vite entry document. | `7f48c735c1f754f56efb133004dac948379af8f6b9456eb8f32cd895796b5aab` |
| `frontend/src/pages/DashboardPage.jsx` | Implements the dashboard view. | `046639802200b8c2c8d64e31be240af15f36d35047f28a22720569d6c30ff21b` |
| `frontend/src/pages/ExplorerPlaceholder.jsx` | Provides the existing placeholder explorer route. | `5fc8e474b7e4a5111bbb33c373386448381d3779ca589b9b64f93bdffe9ce01b` |
| `frontend/src/pages/NotFoundPage.jsx` | Implements the not-found page. | `6f66c2971743f3a537af7616115047846e889e093cd357640f46a4d8cd4a23a5` |
| `frontend/src/pages/TranscriptionFactorCatalogue.jsx` | Implements the TF catalogue UI and filters. | `4f70de6f849052ee072195bd4da6dcc5b426091d71e2ec9f424cfac1b689266a` |
| `frontend/src/pages/TranscriptionFactorProfile.jsx` | Implements the TF profile and related data views. | `d500f2dcb4f3a379479f2bcca6c26d077b061944a4d9c81e01d7ec76267c9ad2` |
| `frontend/src/services/apiClient.js` | Configures shared frontend HTTP requests. | `b84a557e5054e3e6b7f634329b54cfefaaecec36df1d2246e8dbc4398e1651f3` |
| `frontend/src/services/atlasApi.js` | Defines typed-by-convention API resource calls for the atlas. | `ecfdd5b5803ce5be5dcbb05e0d1e28bdca7e13a36b302b5c9651460ac3c7a861` |
| `frontend/src/styles/global.css` | Provides application-wide styles and layout. | `95ec5246e4eb40cde996c52839c6fd869f60577e412be9b5dc6d68539327f0f7` |
| `frontend/vite.config.js` | Configures Vite build behavior and local development API proxy. | `2b969a2dda628f2f724d392ffded09efdbb6220374bd55ac3662b623f951fba2` |
| `README.md` | Documents package setup, required configuration, database operations, security, and release limits. | `d2d0b93d9b509c5b3fdb7a46801ec8e0937c1802c87e08463cdba79eb6910eb8` |

## 3. Excluded files and data

The package does not contain:

- Canonical `phytostress.db`, any historical SQLite database or backup, or the candidate's local-only test database.
- The original AlphaFold/PDB, FASTA, STRING/FunCoup, Cytoscape, workbook, or other biological research source files and archives.
- Research prototypes, test datasets, importers, validators, backend tests, migration history, or Alembic files. No runtime need for those files was demonstrated by the reviewed allowlist; database schema creation/migration is not part of this package.
- `.env` or `.env.*`, credentials, local caches, Python bytecode, `.pytest_cache`, `.vite`, `node_modules`, Vite `dist`, logs, temporary files, or `.git` history.

The candidate test database is outside both this package and the candidate's deployable `source/` directory. The package operates against it only when an explicit external `DATABASE_URL` is supplied for local verification. This does not make the database approved for redistribution.

## 4. Configuration and secret audit

The included source retains the existing production checks: production requires `ENVIRONMENT=production`, `DEBUG=false`, an explicit `DATABASE_URL`, exact `CORS_ORIGINS`, and non-empty validated `TRUSTED_PROXY_CIDRS`. The README also documents the platform-provided `PORT` and the build-time `VITE_API_BASE_URL` needed when frontend and API are hosted on separate origins. No production hostname, credential, or proxy range is included.

No environment template is present. The Vite proxy to `127.0.0.1:8000` and localhost CORS defaults are development settings; the frontend defaults to same-origin `/api` if `VITE_API_BASE_URL` is unset. No production API URL is hardcoded. The development database default resolves relative to the package application root and not to the original research repository; SQLite may create an empty local database there if development is run without an explicit URL. Production configuration rejects a missing database URL rather than falling back to that development path.

A limited scan of package text files found no `.env`, common credential/private-key assignment patterns, or absolute paths into the original user/repository directories. This is not proof against every possible secret form. The package includes no Git metadata or `.gitignore`; a future repository initialization must review and approve both its ignore policy and initial tracked-file set before creating a commit.

Security behavior was not weakened. CORS remains exact-origin and non-credentialed; production debug remains disabled; liveness remains separate from readiness; and trusted-proxy validation remains required. Do not populate production `TRUSTED_PROXY_CIDRS` from guesses or provider egress ranges.

## 5. README and setup documentation

The package README documents:

- Project overview, React/Vite frontend, and `npm ci` / `npm run build`.
- FastAPI backend dependency install and Uvicorn startup commands.
- Required production environment variables and build-time API base URL behavior.
- Separate database provisioning, durable SQLite storage, and the fact that the source package is not operational for records without a database.
- `/api/health/live`, `/api/health/ready`, and compatibility `/api/health` behavior.
- In-process rate-limit limits and reset, per-instance, and scaling limitations.
- Trusted-proxy validation and the unresolved Render ingress-trust blocker.
- Local development guidance, with instructions to use a separately supplied test database.
- Linux/mobile verification status and unresolved scientific data redistribution restrictions.

The documented backend entry point is `backend.app.main:app`. The frontend uses React 18 and Vite. `.python-version` selects Python 3.14.6 and `backend/requirements.txt` pins backend dependencies; `frontend/package.json` and `frontend/package-lock.json` declare and lock frontend dependencies. A separate Node.js version pin is not present.

## 6. Build and reproducibility results

| Check | Result |
|---|---|
| Candidate source allowlist | The approved Phase 8H manifest has 72 paths and all 72 package paths match it. The current candidate `source/` directory recheck returned 71 paths because `backend/requirements.txt` is absent there; the package copy was restored from the original worktree after matching the manifest checksum. The candidate was not changed. |
| Python version | Python 3.14.6, matching `.python-version`. |
| Backend dependency declaration | `backend/requirements.txt` is included; `pip check` passed in the available Python environment. |
| Backend import and startup | App imported with explicit external database configuration. Uvicorn started in production mode against the local candidate test database via a read-only SQLite URI. `GET /api/health/live` and `GET /api/health/ready` both returned HTTP 200. |
| Database fallback check | Production settings reject missing `DATABASE_URL`; an explicit external test database URL was required for the startup check. No package-local database was created. |
| Frontend build | **NOT RUN for this package:** Node.js and npm were not available on PATH. The Phase 8H Windows build is prior-candidate evidence, not a fresh build of this package. |
| Linux | **NOT VERIFIED.** |
| Mobile-width verification | **NOT VERIFIED.** |

The startup smoke test used only the isolated candidate's local test database, read-only SQLite URI mode, a loopback listener, and temporary local test values. The test did not modify the package's application code/configuration or any database.

## 7. Database exclusion and provisioning

The package contains 72 files and zero matches for database extensions, `.env` names, Git metadata, `node_modules`, or generated `dist` and cache directories. The database is intentionally excluded even though the API requires it to serve records. A future production database must be supplied separately under an explicitly approved provisioning procedure after rights, attribution, integrity, persistent storage, backup, and recovery requirements are approved. Do not point deployment at a checkout-relative database.

The canonical database was inspected read-only after package preparation:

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
| `transcription_factors` | 63 |  |  |

The canonical database remains 786,432 bytes with SHA-256 `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`; `PRAGMA integrity_check` returned `ok`. The separate candidate test copy used for the HTTP startup check retained the same hash before and after the read-only request.

## 8. Research data and prototype preservation

The four tracked biological-source roots contain 864 files totaling 207,905,575 bytes. The recomputed sorted path/content manifest SHA-256 is `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`, matching the established baseline. No files in those roots were modified.

`reference/PhytoStress_TF_Atlas.html` and `frontend/prototype-reference/index.html` each remain 78,038 bytes with SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`. The package contains neither prototype. No scientific data was copied into or published from the package.

## 9. Git preservation

The original repository branch is `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`. Before creating this report, the worktree had 62 staged paths, 51 unstaged paths, and 98 untracked files reported by Git; these categories overlap and are not additive. The captured `git status --porcelain=v1` UTF-8 output SHA-256 before this report was `82d376fe190532ab4ac21ead12342629b9361b0927ed796d0c894eab8a3d82cd`.

The package is outside the original repository. No staging, unstaging, reset, stash, commit, push, merge, or branch operation was performed. The only intended in-repository addition for Phase 8J.1 is this report; all pre-existing staged, unstaged, and untracked work is to remain unchanged.

`git diff --check` passed on the pre-report worktree. This report is newly created and unstaged.

## 10. Remaining deployment blockers

1. **Database rights and attribution:** redistribution permission for the combined scientific database is not established; keep it private until owner-approved provenance and permissions exist.
2. **Production database provisioning:** no database is packaged; a separate approved provisioning, persistent-disk, backup, and restore procedure is required.
3. **Trusted proxy configuration:** official Render ingress trust details remain unresolved; no production CIDR is supplied.
4. **Linux compatibility:** not verified. Run locked Python dependency installation, backend tests/import/startup, `npm ci`, frontend build, API proxy, CORS, and rate-limit checks in Linux before release.
5. **Frontend build verification:** Node/npm were unavailable in this environment, so this package needs a fresh `npm ci` and `npm run build`.
6. **Mobile-width verification:** not verified.
7. **Repository metadata:** no `.gitignore`, license, or Git history is included. Code ownership/licensing and a safe ignore policy require owner review before initializing the new repository.
8. **Operational choices:** production frontend/API origins, environment values, database persistence and recovery, and single-instance SQLite operation remain to be approved.

## 11. Exact steps for future GitHub repository creation

Only after explicit owner approval:

1. Review this full manifest and the package contents; separately approve code ownership/license, repository name and visibility, and the initial source allowlist. Keep the scientific database and research archives excluded.
2. Approve a repository ignore policy covering databases/backups, `.env*`, secrets, Python caches, `.pytest_cache`, `node_modules`, build outputs, logs, and local test data. Confirm no unreviewed files are present.
3. Initialize Git only inside `phytostress-github-release-candidate`, inspect the complete staged diff and secret/data exclusions, and create the initial commit only after approval. Do not connect or push to GitHub until the owner explicitly authorizes repository creation and upload.
4. Treat deployment and database publication as separate approvals. Do not connect Render, create services, or serve scientific records until the data-rights, ingress-proxy, Linux, database provisioning, and operational blockers are resolved.

## 12. Recommended next phase

Owner review of this package and its manifest is the immediate next step. After explicit approval, resolve code licensing and repository metadata, then complete Linux and frontend build verification in a controlled environment. Database release and hosting remain separate decisions; no public scientific-data release or deployment is authorized by this report.
