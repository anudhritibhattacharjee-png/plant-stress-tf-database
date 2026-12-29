# Phase 6.5C — Hierarchy Migration Report

**Date:** 2026-10-30  
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`  
**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`

## Outcome

The approved backend hierarchy migration is implemented. No biological data, model definitions, database schema, API URL, or response contract was intentionally changed. No commit, push, merge, or pull request was created.

The existing Phase 6.5B work was preserved. Before implementation, the staged index already contained 59 deletions (`backend/.env` and 58 tracked `.pyc` files); their local files were not reset or overwritten. The pre-existing unstaged edits and intent-to-add files were retained. `backend/.env` remains locally present and was not read into this report.

## Final hierarchy

```text
backend/
  api/
    __init__.py                 # lazy compatibility package
    dependencies.py             # compatibility exports
    main.py                     # legacy ASGI import path
    routes/
      __init__.py               # compatibility router registry
      <12 router shims>.py
  app/
    __init__.py
    main.py                     # canonical FastAPI application
    config.py                   # repository-root database resolution
    database.py                 # sole SQLAlchemy Base, engine and sessions
    models/                     # original ORM model implementations
    routers/
      __init__.py
      dependencies.py
      families.py
      health.py
      interactions.py
      papers.py
      pathways.py
      plants.py
      search.py
      sequences.py
      stress_conditions.py
      structures.py
      targets.py
      transcription_factors.py
    schemas/                    # canonical Pydantic schema implementations
    services/
      __init__.py
  schemas/                      # legacy schema compatibility exports
  tests/                        # unchanged; isolated temporary DB retained
  requirements.txt
  .env.example
scripts/
  __init__.py
  importers/                    # five importer implementations
  validators/                   # four validator implementations
  <nine legacy script wrappers>.py
frontend/
  index.html                    # relocated static prototype
migrations/                     # unchanged revision history; URL handoff fixed
alembic.ini
phytostress.db                  # canonical root database, retained
reference/
  PhytoStress_TF_Atlas.html     # retained duplicate
```

The existing ORM model files, `backend/app/config.py`, and `backend/app/database.py` remain in place. The approved plan's initially proposed `core/config.py` and `db/session.py` relocation was unnecessary: keeping the modules avoided broad import churn while the requested target still retains the familiar config/database names directly in `backend/app/`.

The `services` package is prepared but contains no extracted query logic. The current endpoints each directly perform their ORM queries, and no existing shared business operation was identified to extract without changing code paths or behavior.

## Moved implementation files

**Routers:** the 12 implementations from `backend/api/routes/` now reside in `backend/app/routers/`: `families.py`, `health.py`, `interactions.py`, `papers.py`, `pathways.py`, `plants.py`, `search.py`, `sequences.py`, `stress_conditions.py`, `structures.py`, `targets.py`, and `transcription_factors.py`. The router registry moved to `backend/app/routers/__init__.py`; pagination logic is available at `backend/app/routers/dependencies.py`.

**Schemas:** the 12 implementations from `backend/schemas/` now reside in `backend/app/schemas/`: `families.py`, `interactions.py`, `pagination.py`, `papers.py`, `pathways.py`, `plants.py`, `search.py`, `sequences.py`, `stress_conditions.py`, `structures.py`, `targets.py`, and `transcription_factors.py`. Their package exports are canonical at `backend/app/schemas/__init__.py`.

**Scripts:** these implementations moved to the subfolders shown:

| From | To |
|---|---|
| `scripts/import_alphafold.py` | `scripts/importers/import_alphafold.py` |
| `scripts/import_data.py` | `scripts/importers/import_data.py` |
| `scripts/import_fasta.py` | `scripts/importers/import_fasta.py` |
| `scripts/import_string.py` | `scripts/importers/import_string.py` |
| `scripts/import_test_data.py` | `scripts/importers/import_test_data.py` |
| `scripts/validate_alphafold.py` | `scripts/validators/validate_alphafold.py` |
| `scripts/validate_data.py` | `scripts/validators/validate_data.py` |
| `scripts/validate_fasta.py` | `scripts/validators/validate_fasta.py` |
| `scripts/validate_string.py` | `scripts/validators/validate_string.py` |

`PhytoStress_TF_Atlas.html` moved byte-for-byte to `frontend/index.html`. Its SHA-256 is unchanged and matches the retained `reference/PhytoStress_TF_Atlas.html`.

No biological inputs, database files, test modules, model files, Alembic files, or duplicate reference HTML were moved or deleted.

## Compatibility and source changes

- `backend.app.main:app` is canonical. `backend.api.main:app` remains supported and resolves to the same FastAPI object. `backend.api.__init__` is minimal/lazy to avoid app-import cycles.
- All 12 old `backend.api.routes.*` module paths remain as wrappers to the implementations under `backend.app.routers`.
- Old `backend.schemas.*` imports remain explicit re-exports; old and new schema paths resolve to the same class objects.
- `backend.app.database.Base` remains the only SQLAlchemy declarative base. The model package uses the same base as before; no duplicate model definition or metadata registry was created.
- All nine old `scripts/*.py` module/command paths remain as wrappers. The moved implementations resolve the project root and default data paths independently of the current working directory. Importer CLI help was verified from an unrelated working directory.
- `migrations/`, `alembic.ini`, `migrations/README`, and the existing revision were retained. `migrations/env.py` now escapes `%` in the encoded SQLite URL passed through Alembic's ConfigParser; before this fix, `alembic current` failed on the Windows drive URL.
- README startup guidance now documents both ASGI entrypoints and the organized folders.

## Verification

### Tests

`python -m pytest backend\tests -q` completed with:

**84 passed, 0 failed, 0 skipped, 0 errors** (1,237 pre-existing dependency/deprecation warnings).

The existing pytest fixture uses a temporary copy of the active database and guards against the test engine connecting to the production file.

### API

Both server entrypoints were started and exercised: canonical `backend.app.main:app` from the repository root and legacy `backend.api.main:app` from another working directory with the repository on `PYTHONPATH`.

| Endpoint | Canonical | Legacy |
|---|---:|---:|
| `/api/health` | HTTP 200 | HTTP 200 |
| `/docs` | HTTP 200 | HTTP 200 |
| `/openapi.json` | HTTP 200 | HTTP 200 |

The new OpenAPI path/method inventory has **26 paths**, matching the pre-restructuring inventory. Import checks also confirmed that both entrypoints return the same app object, `backend.app.models.Base` is the same object as `backend.app.database.Base`, and compatibility and canonical Pydantic imports are identical classes.

### Database and migrations

| Check | Before | After |
|---|---|---|
| Active database SHA-256 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` |
| Tables | 17 | 17 |
| Transcription factors | 63 | 63 |
| Protein sequences | 46 | 46 |
| AlphaFold structures | 60 | 60 |
| Protein interactions | 489 | 489 |
| Alembic revision | `666cbd6082b0` | `666cbd6082b0` |

All 17 table counts remained unchanged: `alembic_version` 1; `import_audits` 1; `pathways` 110; `plants` 30; `protein_interactions` 489; `protein_sequences` 46; `protein_structures` 60; `research_papers` 60; `stress_conditions` 21; `target_genes` 75; `tf_families` 23; `tf_identifiers` 92; `tf_paper_associations` 63; `tf_pathway_associations` 121; `tf_stress_associations` 89; `tf_target_associations` 76; `transcription_factors` 63.

The configured SQLAlchemy engine resolves to the same root `phytostress.db` from the repository root, the backend directory, and an unrelated current directory. The inventory still contains the original nine database files plus the zero-byte `scripts/phytostress.db`; no unintended database was created. Historical backups and that zero-byte candidate were retained.

### Scripts and frontend

All five moved importer CLIs accepted `--help` when launched by absolute path from another working directory. The four moved read-only validators also launched from another working directory and resolved the project data/database paths. `validate_string.py` passed. Three validators report existing data-state expectations that do not match the already populated active database:

- `validate_alphafold.py`: flags the existing 489 interaction rows as “prematurely populated.”
- `validate_data.py`: expects sequence, structure, and interaction counts of zero, but reads 46, 60, and 489.
- `validate_fasta.py`: flags the existing 60 structures and 489 interactions as “prematurely populated.”

These are validator baseline discrepancies, not missing-path/import failures. Validator code and test expectations were not weakened or changed to mask them.

The moved HTML file's SHA-256 remains `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`, equal to the retained reference copy. Its styles and scripts are inline; no separate asset tree or React/Vite project was introduced.

## Removed files and Git state

No source, test, database, backup, biological asset, migration, or reference HTML was deleted. The former implementation paths for routers, schemas, and scripts were replaced with compatibility wrappers; the old root HTML path was relocated to `frontend/index.html`.

The pre-existing Phase 6.5B staged index entries remain: `backend/.env` and 58 tracked `.pyc` files are staged for removal from Git. The local `.env` is still present. No new hierarchy changes were staged, and no commit/push/merge/PR was made. New files and moved destinations are visible as unstaged/untracked worktree changes alongside the preserved Phase 6.5B edits.

## Remaining issues

- Three legacy validation scripts contain expected-count assumptions from earlier import phases; they should be reviewed separately against the present canonical dataset.
- `backend/app/services/` is an empty prepared package until a genuinely shared business operation is identified.
- React/Vite conversion, frontend/API integration, duplicate reference HTML disposition, and historical backup policy are outside this phase.
