# Phase 7G — Integration and Deployment Readiness

## Executive summary

The React/Vite frontend and FastAPI backend work together locally. The current
frontend build, backend tests, npm dependency audit, API smoke checks, and
browser checks passed. The frontend remains a research-data browser, not a
complete deployment-ready product.

**Public deployment is blocked pending a data-distribution decision and
configuration hardening.** The Git-tracked repository includes the canonical
and duplicate SQLite databases, eight historical SQLite backups, and
biological sequence/structure archives. The backend also defaults to wildcard
CORS while enabling credentialed requests. No production hosting, API
authentication, rate limiting, database backup procedure, or release
packaging is configured. This review did not publish, stage, remove, or alter
those files or settings.

## Scope and changes

The review covered the Phase 7A–7F reports, frontend routes/components/services,
Vite configuration, API setup and schemas, database tracking, Git state,
accessibility details, and local integration behavior.

Phase 7G changes:

- `frontend/src/styles/global.css` — extended visible keyboard-focus styling to
  inputs, selects, and the focusable interaction-table region.
- `frontend/src/components/TranscriptionFactorCard.jsx` — identified the
  available-linked-record summary as a labelled group.
- `frontend/src/pages/TranscriptionFactorProfile.jsx` — made the
  horizontally scrollable interaction table a labelled, keyboard-focusable
  region.
- `frontend/index.html` — updated the page description metadata.
- `README.md` — documented the active frontend/backend, local setup, API
  proxy, test/validation commands, current feature limits, and release risks.
- `docs/phase7G_deployment_readiness_report.md` — this report.

No backend code, API contract, biological data, database, migration,
dependency manifest, source asset, or deployment target was changed. Existing
staged, unstaged, and untracked work was preserved; nothing was staged,
committed, pushed, or deployed.

## Implemented frontend and API integration

The application has three implemented page types: dashboard (`/`), TF
catalogue (`/transcription-factors`), and TF profile
(`/transcription-factors/:tfId`). `/explorer` redirects to the catalogue.
Unknown routes show a not-found page. Separate plant, family, stress,
publication, pathway, or target-gene catalogue pages are not implemented.

The dashboard checks `GET /api/health` and retrieves totals from the API's
paginated responses for transcription factors, plants, families, stress
conditions, papers, sequences, structures, and interactions. The catalogue
loads filter options from the plant, family, and stress endpoints, then uses
the transcription-factor list API for server-side search, filters, and
pagination. It preserves search/filter state in the URL. The profile uses
`GET /api/transcription-factors/{tf_id}/full` and renders only fields supplied
by that response, including linked stresses, papers, identifiers, sequences,
structure metadata, interactions, targets, and pathways where present.

The API client defaults to `/api`; Vite proxies that prefix to
`http://127.0.0.1:8000`. The full-dossier interaction array is filtered and
sorted client-side; it is not a paginated interaction request. The TF list
does not support year filtering or global sorting. PDB files and Cytoscape
images are not served by the API. There is no 3D structure viewer or
graph/network reconstruction; the interaction table does not infer network
edges from the image assets.

The interfaces provide visible loading, empty, retry, and error states. API
content is rendered as React text rather than injected HTML, and DOI links are
restricted to HTTP(S). Existing schemas redact local source-file paths. These
checks reduce avoidable exposure but do not constitute a formal security or
accessibility certification.

## Verification

| Check | Result |
|---|---|
| Backend pytest | **90 passed, 0 failed, 0 skipped, 0 errors**; 1,237 warnings. |
| Frontend production build | **Passed** with Vite 8.3.5; 38 modules transformed. Output: 213.46 kB JavaScript (67.51 kB gzip) and 17.81 kB CSS (4.34 kB gzip). |
| npm dependency audit | **0 vulnerabilities** reported for the locked frontend dependency tree. This does not audit Python packages, source code, or the host environment. |
| API compatibility | `backend.app.main:app` and `backend.api.main:app` import the same app object. |
| API smoke checks | `/api/health`, `/docs`, and `/openapi.json` returned HTTP 200. |
| API route inventory | OpenAPI contains **26 path/method entries** across **12 router tags**. |
| Local browser integration | Dashboard totals and health status loaded through Vite's `/api` proxy; catalogue rendered 63 results; searching `OsDOF18` returned one record; profile 15 rendered sequence, references, metadata, interactions, targets, and pathways. |
| Interaction behavior | Searching `Q7FAN8` on profile 15 returned 1 of 7 FunCoup records. No record was removed or altered. |
| Unknown record handling | Visiting TF ID `999999` displayed the API-backed not-found state. |
| Narrow viewport | Browser canvas viewport was 230 × 646. The document width was 215 px (no page-level horizontal overflow); the interaction table wrapper had horizontal overflow (`scrollWidth` 1,035 px, `clientWidth` 149 px). The screenshot showed the table's left columns with the remainder available by horizontal scrolling. |
| Database integrity | Read-only checks found all 17 table counts unchanged from the prior Phase 7F baseline. |
| Database SHA-256 | `phytostress.db`: `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`, unchanged from the recorded Phase 7E/7F baseline. |
| Prototype SHA-256 | `frontend/prototype-reference/index.html`: `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`. |

Database table counts after testing:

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

Browser verification used the available 230-pixel-wide canvas. It is not a
desktop/tablet/standard-phone viewport matrix. Focus styles and the table
region's keyboard semantics were inspected in source and DOM, but no
automated accessibility scanner or full keyboard-only assistive-technology
test was run. The project has no automated frontend unit-test or lint script.

## Release and security assessment

### Data-distribution blocker

The current Git-tracked tree contains ten SQLite databases: the canonical
`phytostress.db`, `scripts/phytostress.db`, and eight historical backup
databases. It also contains 117 biological source assets by extension: 44
FASTA files, 60 PDB files, and 13 `.gz` archives. Before making a repository
public or publishing a release artifact, the project owner must decide which
records/assets may be distributed, review their licenses and provenance, and
define a safe release packaging process. Excluding files from a future package
does not remove them from Git history.

The current Git status also shows a staged deletion for `backend/.env`.
Its values were not inspected. If any credentials were ever committed,
confirm their status without exposing them and rotate them before public
release; deleting a working-tree file does not erase historical commits.

### Backend configuration

`backend/app/config.py` defaults `CORS_ORIGINS` to `["*"]`, and
`backend/app/main.py` enables `allow_credentials=True`. The application also
adds development localhost origins. Configure exact production origins and
review whether credentialed cross-origin requests are required before
deployment. The checked-in `.env.example` also contains the permissive
development setting. Do not treat `.env` as a production secret store.

The API currently has no authentication or rate limiting. If it is intended
to remain a public read-only research API, document that exposure and apply
appropriate hosting, abuse monitoring, and resource limits; if access is to
be restricted, add and test an approved authorization design before launch.
No authenticated or production-host security test was performed.

### Hosting and operations

Vite's development proxy is local-only. A production host must serve
`frontend/dist`, provide SPA fallback to `index.html` for React routes, and
forward `/api/*` to FastAPI without stripping the prefix. Use HTTPS and
configure the production API base/origin explicitly. The repository has no
reverse-proxy, container, cloud-hosting, or deployment workflow configuration.

The canonical database is a local SQLite file resolved relative to the
repository root. No production persistence, backup/restore, migration rollout,
monitoring, or disaster-recovery procedure is configured. The frontend does
not serve database files, PDBs, or network images; they must never be copied
into public static assets unless separately approved.

The 0-vulnerability npm audit result applies only to the frontend lockfile at
review time. Review Python dependency advisories and repeat dependency audits
as part of a separately approved release process.

## Remaining work before deployment

1. Decide and document distribution permissions for every tracked database,
   backup, and biological source archive; prepare a release package that
   excludes data not approved for public access.
2. Verify whether `backend/.env` ever contained credentials in repository
   history and rotate any exposed credentials.
3. Configure and test explicit production CORS origins, credential policy,
   HTTPS, request limits, database persistence/backups, and operational
   monitoring.
4. Choose a hosting target and verify SPA fallback, API proxying, and production
   `VITE_API_BASE_URL`.
5. Add an automated frontend test/accessibility suite and perform keyboard
   and standard desktop/tablet/mobile viewport checks.
6. Resolve API/data design limitations before building separate resource
   catalogues, public media delivery, a PDB viewer, or a scientifically
   interpretable interaction graph.

No deployment was attempted. Phase 7G is complete as an integration and
readiness assessment; launch approval remains with the project owner.
