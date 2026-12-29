# Phase 8H — Deployment Source Isolation Report

**Status:** Candidate assembled and locally verified on Windows; not deployed, uploaded, or connected to a repository. Linux and browser-visual verification remain unresolved.

## Executive summary

A minimal deployment-source candidate was assembled outside the research repository at:

`C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\phytostress-deployment-candidate\source`

It contains 72 allowlisted files: the FastAPI runtime, pinned runtime requirements, frontend source/build configuration and lockfile, Python version pin, and a copy of the README. A separate local-only test-data directory contains a copy of the canonical SQLite database; it is **not part of `source` and must never be uploaded or deployed**. No source was removed from or changed in the original repository, and no Git index operation was performed.

The Windows candidate passed a clean Python dependency installation and import, frontend `npm ci`, Vite production build, a Vite proxy test, and actual local frontend-proxy-to-FastAPI requests. Health/readiness, representative catalogue/profile/sequence/structure/interaction responses, CORS allow/deny, empty-database readiness failure, and the 120-request limit were exercised. The temporary runtimes, dependencies, servers, test database, copied proxy test, and generated `dist` output were removed afterward. Linux behavior and browser visual/console behavior remain **NOT VERIFIED**.

Three deployment blockers remain before production: confirm redistribution and attribution rights for the canonical scientific database; obtain an authoritative ingress-proxy CIDR/trust approach for Render before setting `TRUSTED_PROXY_CIDRS`; and run the candidate on Linux. Production hostnames and environment values also remain to be supplied and approved. No production service or repository was created.

## Candidate source allowlist and denylist

### Included allowlist

The candidate was assembled from an explicit allowlist. It includes:

| Group | Included paths | Reason |
|---|---|---|
| Python runtime | `source/.python-version`; `source/backend/requirements.txt`; `source/backend/app/**` | Runtime version pin, exact runtime dependencies, FastAPI configuration, database access, models, routers, schemas, rate limiting, health/readiness handlers, and shared runtime modules. |
| Frontend runtime | `source/frontend/index.html`; `source/frontend/package.json`; `source/frontend/package-lock.json`; `source/frontend/vite.config.js`; `source/frontend/src/**` | HTML entry point, reproducible npm dependency graph, Vite build/proxy configuration, React application, API client, pages, components, styles, and hooks. |
| Operator reference | `source/README.md` | Existing project setup and operation reference. It is not a substitute for the production settings in the later deployment configuration. |

The complete 72-file allowlist, byte sizes, and SHA-256 values are recorded in the manifest below. The candidate contains no `.git` directory, `.env` file, credentials file, dependency install directory, build output, migration directory, or test suite. A redacted scan of 71 text files for common credential patterns found zero matches; this is a limited pattern scan, not proof that source is free of every possible secret.

### Explicit denylist / excluded groups

These are not included in the deployable `source` directory:

| Excluded group | Examples and reason |
|---|---|
| Database and local data | `phytostress.db`, all historical SQLite backups, empty legacy database placeholders, `data/test/**`, prototype JSON, and local development databases. The single database copy under sibling `local-test-data\phytostress.db` is solely for this phase's local tests and is excluded from deployment source. |
| Biological source assets and archives | Original workbook, FASTA files, AlphaFold PDB files and archives, STRING/FunCoup data, Cytoscape images, source archives, and other research materials. These are not required as runtime files and their redistribution status is not established by this audit. |
| Development/test-only material | Test files and fixtures, import scripts, validators, development requirements, prototypes, caches, `node_modules`, temporary virtual environments, and generated `frontend/dist`. |
| Repository and secrets | `.git`, `.env` and `.env.*`, credentials, machine-specific files, and local configuration. |
| Schema migration source | Alembic configuration and migration files. The candidate does not include them because the production runtime is expected to use an already-provisioned database; no migration is authorized or performed in Phase 8H. This must be reconciled with the approved deployment/database provisioning procedure before release. |

**Important:** this is a filesystem-isolated candidate, not a Git-tracked deployment branch. `.gitignore` does not prevent already-tracked files from being transferred in a normal Git clone. A future release must deploy only the allowlisted `source` contents or use a separately reviewed minimal deployment repository. The candidate has no Git metadata and no remote.

### Complete candidate manifest

Paths are relative to the candidate root. `local-test-data/phytostress.db` is intentionally listed separately and is not in the deployable source allowlist. Hashes are SHA-256 of the current candidate file bytes.

| Candidate-relative path | Bytes | SHA-256 |
|---|---:|---|
| `local-test-data/phytostress.db` | 786432 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` |
| `source/.python-version` | 8 | `48d0992617133b1e48ec7bbb2b7582a859e50bf1ec472b38611cf0cfee5d3fa5` |
| `source/backend/app/__init__.py` | 80 | `ec890dc3d27c2a5e7bf1a92c9b8dc3271b0238c86e7c88ad5f97b0273de9547c` |
| `source/backend/app/config.py` | 7860 | `9540897ac9d10ff838b6f4d60f3870aa7b27c21448cb1da4667fefd37db4dc4b` |
| `source/backend/app/database.py` | 979 | `996b516ccc41372593829a0ea4e61de702383e79b60c048c96539365342b6bf8` |
| `source/backend/app/main.py` | 3020 | `b18831894188160324724a299bab43aac4178fe06c856198884e1b413830aac8` |
| `source/backend/app/models/__init__.py` | 1260 | `1b9c93d3c664a1f042500c4d0aa61587994738dc4c415082d80ad426845a706b` |
| `source/backend/app/models/audit.py` | 1373 | `236839a184ac19692668cfa9b3c8998f9abc6572f9406d52141cf5ff5666bb40` |
| `source/backend/app/models/family.py` | 736 | `7ec346551bbcf098e4e59738b337b4aa3b3405a7321e68319fecadaf231300b0` |
| `source/backend/app/models/identifier.py` | 1263 | `eb43c5a810a13adc10e3021a11ddd015b5edda76020500bab96b72413d9c2701` |
| `source/backend/app/models/interaction.py` | 2034 | `874d3cc65a210ba6159d73568c1df9aba3841978947d15d99681c961460c24dc` |
| `source/backend/app/models/paper.py` | 2249 | `95130df43f49ad4a2e9c12d91f3b7e9c9f9d38802a5ed8521f025dfb82c28a8c` |
| `source/backend/app/models/plant.py` | 952 | `79dedf9c46d6411158e215b7772015b4b59e84df101cf6cc9219fa2e31fa0e69` |
| `source/backend/app/models/sequence.py` | 1281 | `b2719451d31594c9cecea5f5d509594137741377ce6df2bf606402a6899b9c24` |
| `source/backend/app/models/stress.py` | 2115 | `bac12670cc4a38ef2c4dc6ae88b4a6ebde9c1d27faeb82ae7f4febcc5e347943` |
| `source/backend/app/models/structure.py` | 1882 | `7e6df0cfb5c8d584a4bd411e158cf5696c4bd9eabd7b1491893e72545d59e4ee` |
| `source/backend/app/models/target.py` | 3879 | `86bdfda402ab8948d461c28c29663fa82b09e8fb4a99093231579d34048def51` |
| `source/backend/app/models/tf.py` | 4201 | `e91603b7249c8d678bf4d7e06c113107881b033e8a178733bd7b01f4b963d41f` |
| `source/backend/app/rate_limit.py` | 4947 | `3c427ca77fac9178797f1c676e9a7f2ace0a06c6a745b941e9a0f9756618e37c` |
| `source/backend/app/routers/__init__.py` | 1122 | `ba8013f31540ecba89c28737bd10a449b448794b89d29fe75fcf783429f61cf3` |
| `source/backend/app/routers/dependencies.py` | 531 | `176912342e0fe6b621797231263dfc33d0a44ac281534163a0f3dc5b2cc06a3b` |
| `source/backend/app/routers/families.py` | 2051 | `03aced2cf53b2f3178f7772da12d3ce069325b0d67f2c82c7db29bb1acbd0123` |
| `source/backend/app/routers/health.py` | 1607 | `0fca1e6271b3c496a9dea1c5b37a0468e2c3efda298a7cc8d03da209d403f9ac` |
| `source/backend/app/routers/interactions.py` | 2872 | `79cd7330884c2c86ff51ebeac772d1275aa8d24c0ac7b0eacf89debd11366354` |
| `source/backend/app/routers/papers.py` | 2499 | `a6e94c31536edf6a0c1cba013d22e321f80c407682e79ccc1ed2f32ab9ac8ada` |
| `source/backend/app/routers/pathways.py` | 2114 | `5472c889c368e475f2ec9bb66a5e97b7fb59519d41db87af5e340c39e042fd59` |
| `source/backend/app/routers/plants.py` | 2206 | `309408279732d89fb4f1498170c3723357b92c9608e2c9f572b82c65655a8fe0` |
| `source/backend/app/routers/search.py` | 5927 | `11276d7beaf71e9647ab65b64a30abfeff4c3df44709d951d3358f05abdd7449` |
| `source/backend/app/routers/sequences.py` | 2274 | `c288ca295cd7f7fa6939ce28c7e8d4ad70e9ddf78358d5b0ef6307ca8295eb9b` |
| `source/backend/app/routers/stress_conditions.py` | 2446 | `a85e33473f12cb2d5d22b4294d6803a7204e39faa824b1a5199f55ae7d5f3b95` |
| `source/backend/app/routers/structures.py` | 2544 | `f5c4584f0456dea7fb24056d64522ababe315d35571574884e8d06326fcb23c0` |
| `source/backend/app/routers/targets.py` | 2231 | `eac00e2bc0e317aad43b51c1d6c8d86cc68a8f1730cffe19f9421614e608bb1c` |
| `source/backend/app/routers/transcription_factors.py` | 8253 | `f2188251f7926a1d8c9752445d25e3eb0701f15dbf1494e76449ba9b2c1d3c4c` |
| `source/backend/app/schemas/__init__.py` | 1782 | `a31931b3a115f32acc2a3feba08c1d5ef5d0993cb17c413ddb8a4c8ce03a12d6` |
| `source/backend/app/schemas/families.py` | 560 | `9d15265131da0c9ce50dfba99bcaf6de984e88850a1ba8338a554beb71751d78` |
| `source/backend/app/schemas/interactions.py` | 1222 | `ce612f99bbb7721f04fa81ed710c94eb7610f17b3a3ecca77655bbf6b60c6cac` |
| `source/backend/app/schemas/pagination.py` | 306 | `437ba67b86567b771451674db951e0aa7f34124815d0ef2a0a1099bebfda49c3` |
| `source/backend/app/schemas/papers.py` | 797 | `af5e4df6d0adf3f74fe7d95f9eaf9c36e02b04a25384100836099b30f620e7f4` |
| `source/backend/app/schemas/pathways.py` | 564 | `224fbe328931b81fac208470386f3c80327d84cfa4e0231c54e045b2900f355e` |
| `source/backend/app/schemas/plants.py` | 735 | `a8d37fab26b672b0ab65ce39a6b53a17acf0b44f2cdfe887944e1e35a3101d81` |
| `source/backend/app/schemas/search.py` | 915 | `a838b57df316214fd0cdc94962c5635a4bf0f91f6bdc52f8dd715ed24aaeb977` |
| `source/backend/app/schemas/sequences.py` | 612 | `1d28c36ec0f256b54831c417496519a603debd859a7ff3144f967335d404d472` |
| `source/backend/app/schemas/stress_conditions.py` | 638 | `a052c24f7598b4856fee09dcabbbaab98a73c388425baa57efdbb6dc57f9c604` |
| `source/backend/app/schemas/structures.py` | 951 | `b0c9f97b7cc139d0b8ffd93131c9885b7dda174c6ee7c044db7be2a686b51144` |
| `source/backend/app/schemas/targets.py` | 613 | `cb1dd4a13663ef341ef8f74d6ff015751ae9adb6557351042f33c3fb3dc539f1` |
| `source/backend/app/schemas/transcription_factors.py` | 3081 | `55a7d36e5e84cd22e6237dcc636f9e56a3696ca990c79bb76b00c9e135f48ce2` |
| `source/backend/app/services/__init__.py` | 58 | `c3670d6bae71a01c767f7d474cbb8911bf86404a0e4b0a46e6d1a5da864d4999` |
| `source/backend/requirements.txt` | 578 | `1723e86477c09614dc6afb02418fb26392f1f74c2bdba2ffd80b91f0822a32bd` |
| `source/frontend/index.html` | 511 | `d072d74a27064001d8fdc8919d9b9dcd18f36c647defe5959e09daef6e439fdd` |
| `source/frontend/package-lock.json` | 30901 | `66ae4a068eccb00c5461153a53d5b712bd4b05ed3d6f98bde028d066e3424324` |
| `source/frontend/package.json` | 449 | `c558e3f62cf19466fad755b95be8bd76b053ac1b83ae2e6722ee2302de2243a2` |
| `source/frontend/src/App.jsx` | 1813 | `3a5aa900a118d8bbed91922b769e8a1446758bb146c79bb7d5243ee9e1ce4bf1` |
| `source/frontend/src/components/HealthStatus.jsx` | 742 | `b785381f91257e26c6eac94375792f955aadf847d14d00db6056f126abc9b626` |
| `source/frontend/src/components/MetricCard.jsx` | 357 | `79bc7f2a9351e4aa2bef5fe7cfd9d135cb1ff226e0887de30acc6dcdff1e125b` |
| `source/frontend/src/components/PageHeading.jsx` | 349 | `fa0996f13fa38a9b7841843385e8cac8cafe8258eea14180116af5128af35f78` |
| `source/frontend/src/components/PaginationControls.jsx` | 764 | `e10ed9f230b691c080a8547f766280fa7161fdc723ccf6415ab346fbb6709277` |
| `source/frontend/src/components/ProfileSection.jsx` | 749 | `d8c7152d5519d99e05ba4cbb592c568fd428c8fcf9101a9e372932be8f395482` |
| `source/frontend/src/components/RequestStates.jsx` | 860 | `cb6831f45629963aa33612521a0da834fd25995175b42bee3551bdf58eba9c73` |
| `source/frontend/src/components/TranscriptionFactorCard.jsx` | 2178 | `a64bb1747c9e4cbf981d6e1901abcb2cb84c2381787a6a832c95b29b881286af` |
| `source/frontend/src/hooks/useApiResource.js` | 1041 | `1303d7d3a3db54abfd55b49ab1305f6ee353c7cac31ec77716cd1b6320f684bd` |
| `source/frontend/src/hooks/useDebouncedValue.js` | 373 | `628891d5d38c49a2845e8a1986bbfd6cd776cea9e66c479af6bf0ed1761650d5` |
| `source/frontend/src/hooks/useHealthStatus.js` | 2053 | `93e6844d4bbcb67547b28527033f18451603417d0b83c3e6acb97aeb732badc1` |
| `source/frontend/src/main.jsx` | 354 | `7f48c735c1f754f56efb133004dac948379af8f6b9456eb8f32cd895796b5aab` |
| `source/frontend/src/pages/DashboardPage.jsx` | 3437 | `046639802200b8c2c8d64e31be240af15f36d35047f28a22720569d6c30ff21b` |
| `source/frontend/src/pages/ExplorerPlaceholder.jsx` | 436 | `5fc8e474b7e4a5111bbb33c373386448381d3779ca589b9b64f93bdffe9ce01b` |
| `source/frontend/src/pages/NotFoundPage.jsx` | 399 | `6f66c2971743f3a537af7616115047846e889e093cd357640f46a4d8cd4a23a5` |
| `source/frontend/src/pages/TranscriptionFactorCatalogue.jsx` | 9581 | `4f70de6f849052ee072195bd4da6dcc5b426091d71e2ec9f424cfac1b689266a` |
| `source/frontend/src/pages/TranscriptionFactorProfile.jsx` | 23771 | `d500f2dcb4f3a379479f2bcca6c26d077b061944a4d9c81e01d7ec76267c9ad2` |
| `source/frontend/src/services/apiClient.js` | 2310 | `b84a557e5054e3e6b7f634329b54cfefaaecec36df1d2246e8dbc4398e1651f3` |
| `source/frontend/src/services/atlasApi.js` | 3168 | `ecfdd5b5803ce5be5dcbb05e0d1e28bdca7e13a36b302b5c9651460ac3c7a861` |
| `source/frontend/src/styles/global.css` | 23910 | `95ec5246e4eb40cde996c52839c6fd869f60577e412be9b5dc6d68539327f0f7` |
| `source/frontend/vite.config.js` | 345 | `2b969a2dda628f2f724d392ffded09efdbb6220374bd55ac3662b623f951fba2` |
| `source/README.md` | 10392 | `76df81793c7ab2e14062392bfe606e5305f44a56e354c5381ce81bc20c4f22e1` |

## Canonical database review and redistribution risks

The canonical database was not modified. The candidate's separate local test copy is 786,432 bytes and matches the canonical SHA-256 exactly: `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`. Its SQLite integrity check returned `ok`; the 17 table counts are:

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

The database has citation/DOI text in 60 paper rows, but its `authors` column is empty. No explicit data-license or attribution columns were found. One import audit row contains source name/hash provenance metadata. A scoped scan found no email, common secret-pattern, or absolute-local-path matches; that limited scan does not establish that all data is non-personal or licensed for redistribution. Database table records include sequence/structure and interaction scientific data; the audited API responses for structure and interaction lists did not serialize `path`/`file` keys.

**Unresolved rights decision:** the project owner must verify the license and redistribution terms for each source/provider and the compiled database, determine required attribution/citations, and approve public hosting of the database. Phase 8H does not grant or infer permission. The canonical database is therefore excluded from deployable source; only the separate local testing copy was used here.

## Dependency and runtime verification

| Check | Result |
|---|---|
| Python version | Portable/runtime environment reported Python 3.14.6, matching `source/.python-version`. |
| Backend dependencies | Clean temporary virtual environment installed `backend/requirements.txt`; `pip check` was clean and the FastAPI app imported with 17 routes. |
| Node/npm | Temporary checksum-verified portable Node.js v22.16.0 and npm 10.9.2; no system-wide installation or machine configuration change. |
| Frontend dependencies | `npm ci` succeeded from the existing lockfile (25 packages installed). |
| Frontend build | Vite 8.3.5 production build passed (38 modules). It was built with `https://api.example.invalid/api` only as a placeholder, checked not to contain a localhost API URL, and the resulting `dist` was removed. It is not a release artifact. |
| Vite proxy | The existing proxy test passed once. A real request was also executed through Vite's `/api` proxy against the local FastAPI server. |
| Linux | **NOT VERIFIED.** WSL was present without an installed distribution; Docker and Podman were unavailable. No Linux-specific claim is made. |
| Browser visual/console | **NOT VERIFIED.** The browser canvas could not access the local page (`webview ... was not found`). |

The exact pins and lockfile support reproducibility on the tested Windows environment. A Linux install remains necessary before release, particularly to verify Python 3.14.6 wheels and platform-specific dependency behavior. No dependencies were upgraded.

## Runtime integration and security checks

Using the local candidate and the separate local test database, actual requests exercised:

- Liveness/readiness and generic readiness failure behavior against an empty database (HTTP 503 without a filesystem path; liveness remained HTTP 200).
- Plant catalogue, TF catalogue/profile, sequences, structures, and interactions; unknown TF returned 404.
- Allowed development CORS origin and an untrusted origin.
- Vite `/api` forwarding to FastAPI.
- The configured API request limit: 120 requests accepted, then HTTP 429 with `Retry-After`.

The frontend API client was checked to use the API client configuration without browser credentials. These are local integration results, not public-host or production-traffic tests. The production proxy-trust configuration remains blocked on a verified ingress-proxy address range or a separately approved safe trust design; do not invent a CIDR or copy outbound IP ranges.

## Render compatibility review

Official Render documentation was rechecked for web services, outbound/dedicated IPs, regions, disks, health checks, static sites, rewrites, Python version selection, and environment variables:

- [Web Services](https://render.com/docs/web-services)
- [Outbound IP Addresses](https://render.com/docs/outbound-ip-addresses)
- [Dedicated IPs](https://render.com/docs/dedicated-ips)
- [Disks](https://render.com/docs/disks)
- [Health Checks](https://render.com/docs/health-checks)
- [Static Sites](https://render.com/docs/static-sites)
- [Redirects and Rewrites](https://render.com/docs/redirects-rewrites)
- [Python Version](https://render.com/docs/python-version)
- [Environment Variables](https://render.com/docs/configure-environment-variables)

No official fixed **ingress proxy CIDR list or discovery mechanism** was found in the reviewed documentation. Published outbound ranges and dedicated outbound IPs are not ingress ranges and must not be used for `TRUSTED_PROXY_CIDRS`. Production proxy-trust configuration is blocked pending authoritative Render guidance or approval of an alternative safe configuration.

The Phase 8E proposal is technically consistent with the candidate, subject to these unresolved conditions:

| Concern | Later configuration to review (not applied) |
|---|---|
| Static site | Root `source/frontend`; build `npm ci && npm run build`; publish `dist`; set `VITE_API_BASE_URL=https://<approved-api-host>/api` at build time. Add a dashboard rewrite `/*` → `/index.html` for SPA routes. The placeholder URL used in verification must never be published. |
| Backend | Root `source`; build `python -m pip install -r backend/requirements.txt`; start `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers`. |
| Environment | `ENVIRONMENT=production`, `DEBUG=false`, `DATABASE_URL=sqlite:////var/data/phytostress.db`, exact approved `CORS_ORIGINS=https://<approved-frontend-host>`, and a verified `TRUSTED_PROXY_CIDRS`. No real hostname or CIDR was supplied or set. |
| Database storage | Paid web service with persistent disk mounted at `/var/data`; SQLite is suitable only as a single-instance, low-write deployment unless concurrency/backup/locking needs are separately evaluated. Render disk constraints prevent horizontal scaling and require planned backups and maintenance. Database provisioning and rights are unresolved. |
| Health | Use `/api/health/ready` as the service health check; retain liveness/readiness distinction. |
| Python version | `.python-version` selects Python 3.14.6 according to current documentation; Linux install was not tested. |
| Ingress/proxy | Do not start production until forwarded-header trust and `TRUSTED_PROXY_CIDRS` are grounded in authoritative ingress data or a separately approved safe design. |

No Render service, environment, disk, host, or deployment configuration was created.

## Integrity and Git preservation verification

| Item | Verified result |
|---|---|
| Canonical database | SHA-256 `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`; SQLite `integrity_check` = `ok`; all 17 counts above unchanged. |
| Biological source inventory | 864 files, 207,905,575 bytes; manifest SHA-256 `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`, unchanged. |
| Prototype copies | Each 78,038 bytes; SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`, unchanged. |
| Workbook and JSON fixtures | Retained their previously verified hashes; no source or fixture was edited. |
| Git baseline | Branch `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`. Before report creation, status had 157 paths: 62 staged, 51 unstaged, and 44 untracked. The LF-separated UTF-8 snapshot of `git status --short` (no trailing LF) had SHA-256 `1ce251daefe3654537e4a187f1bd32236aad6d7cdfb3011a0038622fe73ab047`. The candidate is outside the repository. |
| Git operations | No stage, unstage, commit, push, merge, reset, stash, checkout, rebase, or history operation was performed. |
| Whitespace checks | `git diff --check` and `git diff --cached --check` passed after report creation; this report has no trailing whitespace. |

The only intended in-repository addition for Phase 8H is this report. Final status contains 158 paths: 62 staged, 51 unstaged, and 45 untracked. Removing the report's single untracked status line reproduces the captured 157-path baseline exactly; all pre-existing staged, unstaged, and untracked paths remain unchanged. The candidate manifest in this report also matches all 73 files on disk byte-for-byte by path, size, and SHA-256.

## Remaining blockers and recommended sequence

1. **Resolve data rights and attribution.** Verify source-specific licenses and terms, and obtain owner approval to distribute the database and scientific records publicly.
2. **Resolve Render proxy trust.** Obtain authoritative ingress proxy CIDRs/forwarded-header guidance or approve a safe alternative; do not substitute outbound IP data.
3. **Run Linux candidate verification.** Repeat locked Python installation, app import, backend tests, `npm ci`, build, proxy/API integration, CORS, and rate-limit checks in Linux.
4. **Approve the release contents and repository approach.** Review the allowlist and denylist, then choose a controlled deployment-only source process. Do not send the full research repository to Render.
5. **Supply approved production values.** Confirm public frontend/API hostnames, CORS allowlist, database provisioning/backup plan, health check, and one-instance SQLite operation.
6. Only after explicit approval, create and review deployment configuration and perform a deployment rehearsal. This report does not authorize either action.

## Exact files needing a future approved change

No application, dependency, database, or deployment configuration files were changed in Phase 8H. A later approved deployment phase may need to add or edit:

- A deployment-only packaging/allowlist mechanism or separate minimal deployment repository; do not change tracked research assets merely to achieve isolation.
- Render service/static-site configuration, if configuration-as-code is approved; no such file exists in this candidate.
- Environment-variable values in the Render dashboard (not source files), including approved CORS origins, database URL, production/debug settings, and verified proxy CIDRs.
- A production deployment guide or README clarifying the allowlist and build/start commands.
- Potentially, database provisioning/backup automation after redistribution rights and the production data lifecycle are approved.

No API or frontend functionality change is indicated by the Windows integration checks. Linux verification, data-rights approval, production hostnames, ingress proxy trust, and database operations remain unresolved.
