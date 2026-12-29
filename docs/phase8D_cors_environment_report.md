# Phase 8D — Production-Safe CORS and Environment Configuration

## Scope and outcome

Implemented application configuration and tests for an explicit, production-safe
CORS policy and environment-specific settings. The existing FastAPI routes,
response schemas, database models, migrations, and biological records were not
changed. No deployment, authentication, public media, or database-backup
configuration was performed.

## CORS policy

Before Phase 8D, CORS used wildcard origins while allowing browser credentials.
The configuration now builds an exact origin allowlist:

- Development allows the six explicit `localhost` and `127.0.0.1` origins on
  ports 3000, 4173, and 5173. Additional exact development origins may be
  supplied with `CORS_ORIGINS`.
- Production requires `CORS_ORIGINS` to be explicitly configured with one or
  more exact trusted origins.
- Wildcards, wildcard hosts, non-HTTP schemes, paths, query strings, fragments,
  embedded credentials, malformed ports, and empty configured lists are
  rejected.
- Credentialed CORS is disabled. The API permits `GET` and the `Accept` and
  `Content-Type` request headers. These match the current unauthenticated
  frontend API client, which explicitly omits browser credentials.
- The Vite `/api` proxy remains the local development path. Browser requests
  through that proxy are same-origin and do not require cross-origin CORS.

The app factory now accepts a `Settings` instance so the configured middleware
can be tested with production settings without changing the existing exported
`app` or startup module.

## Environment configuration

`backend/.env.example` documents:

| Variable | Development | Production |
|---|---|---|
| `ENVIRONMENT` | Defaults to `development` | Set to `production` |
| `DEBUG` | Defaults to `true` | Must be `false` |
| `DATABASE_URL` | Defaults to the repository-root SQLite database | Must be explicitly configured |
| `CORS_ORIGINS` | Optional; local origins are available by default | Required exact trusted origin list |
| `API_V1_PREFIX` | Defaults to `/api` | Defaults to `/api` |

Production settings reject debug mode, missing explicit database configuration,
and missing or invalid CORS origins. SQLite relative paths continue resolving
from the repository root. `frontend/.env.example` documents the public
`VITE_API_BASE_URL` setting; frontend environment variables must not contain
backend secrets. README setup guidance was updated accordingly.

## Verification

- Targeted CORS and API tests: **34 passed**.
- Full backend test suite: **104 passed, 0 failed, 0 skipped**. Pytest reported
  one Starlette/httpx deprecation warning and SQLAlchemy `utcnow()` deprecation
  warnings from existing schema/import tests.
- CORS coverage includes development defaults, required production values,
  exact production allowlisting, malformed and wildcard origins, rejection of
  debug mode or implicit database configuration, accepted preflight requests,
  denied origins, denied methods, and absence of credential headers.
- `git diff --check` and `git diff --cached --check` pass.
- The frontend test and production build could not be executed: Node.js and npm
  are not installed or available on `PATH`. The installed Vite command wrapper
  also cannot run because it cannot locate `node`. A Node built-in test was
  added for the existing Vite proxy configuration, but its result remains
  unverified until Node.js is available.

## Preservation checks

The canonical `phytostress.db` remains byte-for-byte unchanged:

- SHA-256: `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`
- SQLite integrity check: `ok`
- Its 17 table counts match the Phase 8C verification:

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

All three Phase 8C local database copies remain present with their previously
verified hashes: `scripts/phytostress.db` (empty placeholder,
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`),
`phytostress_backup_pre_fasta_import.db`
(`38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da`), and
`phytostress_backup_pre_phase6_api.db`
(`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`).
They remain untracked as approved in Phase 8C.

The four tracked biological source roots still contain 864 files (303
AlphaFold, 32 Cytoscape, 41 FASTA, and 488 STRING/FunCoup paths). No tracked
source file in those roots is modified. The duplicate AlphaFold archive
`out.tar(1).gz` remains tracked. Both prototype copies retain their verified
78,038-byte size and SHA-256
`63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.

## Git state and remaining work

No files were staged or committed during Phase 8D. Final status before adding
this report was 147 entries: 62 staged, 50 unstaged, and 35 untracked. This
preserves the prior Phase 8C staged removals and existing work; the two new
test files account for the increase from the Phase 8D starting count of 33
untracked entries. The report itself is an additional untracked file.

The frontend build and proxy test still need to be run in an environment with
Node.js/npm. Deployment, TLS/reverse-proxy configuration, production database
operations and backups, authentication, media serving, and browser-based
end-to-end testing remain outside this phase.
