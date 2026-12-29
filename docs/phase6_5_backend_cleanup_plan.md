# Phase 6.5 — Backend Audit and Cleanup Plan

**Project:** PhytoStress TF Atlas
**Audit date:** 2026-10-30
**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-audit`
**Verification update:** 2026-10-30

## Scope and method

This report records the initial read-only audit and a second verification pass. Database metadata and SHA-256 hashes were read without changing source databases. The full backend test suite was rerun against a temporary copy of the active database; the root database hash was unchanged. Tracked environment content was inspected privately; no secret values are included here. No application, database, API, frontend, migration, source-data, or Git-history changes were performed. No commit or push was made. This report is the only project file changed for this task.

The checkout's `origin` points to the repository listed above. It contains the biological source folders and workbook described below; this audit makes no assumptions about files outside this checkout. The `milletgenesdb` reference repository was not fetched or used as a source of project data.

## Repository inventory

Top-level contents include:

| Area | Contents |
|---|---|
| `backend/` | FastAPI application, SQLAlchemy models, Pydantic schemas, requirements, tests, and a tracked `.env` |
| `migrations/`, `alembic.ini` | Alembic environment and one initial schema revision (`666cbd6082b0`) |
| `scripts/` | Nine Python import/validation scripts |
| `data/raw/`, `data/test/` | Curated 63-record JSON and 5-record test JSON |
| `docs/` | Phase and data-quality reports; Phase 6 API documentation exists |
| Biological source folders | Excel workbook, FASTA files, AlphaFold outputs, STRING/FunCoup and Cytoscape assets |
| Root HTML / `reference/` | Two byte-identical copies of the static `PhytoStress_TF_Atlas.html` prototype |
| Root | Active SQLite database and eight named historical backup databases |

The checked-in source inventory includes 41 FASTA files, 303 AlphaFold files (including 60 PDB structures), 488 STRING/FunCoup files, and 32 Cytoscape PNGs. The Excel workbook and referenced import inputs are present in this checkout. Source archives should not be discarded as part of code cleanup without a separate provenance and deployment decision.

There is no root README and no `.gitignore` in the checked-out tree. `migrations/README` is present.

## Completed work evidenced in this checkout

- **Database and migrations:** SQLAlchemy models are in `backend/app/models/`; the database layer is `backend/app/database.py`. The initial Alembic revision creates the schema. The active database inspected here has 17 tables.
- **Biological imports and validation:** `scripts/import_data.py`, `import_test_data.py`, `import_fasta.py`, `import_alphafold.py`, and `import_string.py` cover the primary and enrichment imports. The matching `validate_*.py` scripts cover data, FASTA, AlphaFold, and STRING. Phase reports document curation/reconciliation and import results.
- **Sequences, structures, and interactions:** The active database contains 46 sequence records, 60 structure records, and 489 interaction records. The phase reports describe their source audits and validation.
- **FastAPI:** `backend/api/main.py` defines the app and registers 12 routers: health, transcription factors, plants, families, stress conditions, papers, pathways, targets, sequences, structures, interactions, and search. `backend/api/routes/` contains their implementations. The documented entry point and startup command are `backend.api.main:app` and `uvicorn backend.api.main:app --reload`.
- **Schemas and tests:** The active Pydantic schema package is `backend/schemas/`; the ORM model package is `backend/app/models/`. Seven test modules contain 84 `test_*` functions in total. In the second verification, all 84 passed against a temporary copy of the active database.
- **Documentation:** `docs/phase6_fastapi_api.md`, `docs/full_dataset_reconciliation.md`, and the test, FASTA, AlphaFold, STRING, Cytoscape, and data-quality reports document the completed phases.

## Incomplete work

- There is no separate frontend application in this checkout. The two HTML files are identical static prototypes; neither contains a `fetch()` call, API URL, or `/api/` reference. Frontend-to-FastAPI integration and end-to-end testing remain outstanding.
- Backend folder cleanup, `.gitignore` policy, and repository packaging have not been completed.
- The runtime database URL in the tracked `backend/.env` is `sqlite:///./phytostress.db`, which resolves relative to the process working directory. With the documented command run from the repository root, this selects the root `phytostress.db`. The code's fallback in `backend/app/config.py` instead points to `backend/phytostress.db`. Keep this path distinction explicit in any later cleanup; changing it could select or create a different database.
- Server startup and browser-based end-to-end behavior have not been verified during this audit.

## Duplicate and potential cleanup candidates

These are candidates for a later approved cleanup, not deletion instructions:

1. **`reference/PhytoStress_TF_Atlas.html`:** SHA-256 matches the root HTML exactly. The root file is the prototype; the second copy appears redundant unless it has an intended reference-only role.
2. **Schema compatibility package:** `backend/app/schemas/__init__.py` only wildcard-re-exports `backend.schemas`. No application import found in this checkout targets `backend.app.schemas`; check external usage before retiring this shim.
3. **App entry-point alias:** `backend/app/main.py` only re-exports `backend.api.main:app`; the documented entry point is the latter. Keep or remove only after checking deployment commands and user workflows.
4. **Generated Python bytecode:** Multiple tracked `__pycache__/` directories and `.pyc` files are build/runtime artifacts, not source.
5. **`scripts/phytostress.db`:** This is a tracked zero-byte file. No script reference to this path was found; it is not the database selected by the documented root-level launch command.
6. **Backup databases:** There are exact byte-for-byte duplicates: root `phytostress.db` and `phytostress_backup_pre_phase6_api.db`; and `phytostress_backup_phase5a_63records.db` and `phytostress_backup_pre_fasta_import.db`. Other snapshots differ and appear to represent import-stage checkpoints.
7. **Large raw/derived assets:** AlphaFold outputs include model files, MSAs, logs, plots, and temporary/tooling artifacts. Their exact long-term repository role and distribution size should be decided separately; they may still be needed by the importers, validators, or served media paths.

The importer and validator scripts are not presumed obsolete: source references point to the checked-in datasets and active SQLAlchemy models. In particular, do not remove `import_test_data.py` or test data solely because the production dataset is already imported; confirm whether controlled-import tests remain part of the supported workflow.

## Preliminary SQLite database inventory

The initial audit identified the following databases. The second verification below supersedes this preliminary table with exact hashes, table counts, and key record comparisons.

The inventory below was read from the database files without writing to them. Counts are rows across all application tables (including `alembic_version` and audit data); TF, sequence, structure, and interaction counts are included to identify each snapshot's state.

| File | Size | State observed | Suggested disposition |
|---|---:|---|---|
| `phytostress.db` | 786,432 B | 63 TFs; 46 sequences; 60 structures; 489 interactions; 17 tables; current Alembic revision | Retain as the current dataset database pending a decision on whether SQLite data belongs in Git. |
| `phytostress_backup_pre_phase6_api.db` | 786,432 B | Same byte hash and table counts as the root database | Redundant snapshot by content; preserve until backup/provenance policy is approved, then candidate for removal. |
| `phytostress_backup_phase5a_63records.db` | 421,888 B | 63 TFs; no sequences, structures, or interactions | Historical phase checkpoint; retain until rollback needs are settled. |
| `phytostress_backup_pre_fasta_import.db` | 421,888 B | Same byte hash as the Phase 5A snapshot | Exact duplicate checkpoint; candidate for consolidation after approval. |
| `phytostress_backup_pre_alphafold_import.db` | 462,848 B | 63 TFs; 46 sequences; no structures or interactions | Historical checkpoint; retain until rollback needs are settled. |
| `phytostress_backup_pre_string_import.db` | 499,712 B | 63 TFs; 46 sequences; 60 structures; no interactions | Historical checkpoint; retain until rollback needs are settled. |
| `phytostress_backup_phase4_5records.db` | 335,872 B | 5 TFs; no sequence, structure, or interaction records | Early phase snapshot; historical/provenance value is not determined by this audit. |
| `phytostress_backup_pre_full_import.db` | 335,872 B | 5 TFs; no sequence, structure, or interaction records | Early phase snapshot; differs from the Phase 4 file, so not an exact duplicate. |
| `phytostress_backup_pre_test_import.db` | 335,872 B | Schema only; no biological rows or import audit rows | Empty pre-test snapshot; candidate for retirement after approval. |
| `scripts/phytostress.db` | 0 B | Empty file, no SQLite tables | Orphan/accidental database candidate; no script path reference was found. |

**Active database conclusion:** `phytostress.db` at the repository root is selected by the current tracked `.env` when launching from the repository root and contains the most complete observed dataset. The code fallback points elsewhere, so runtime behavior depends on environment configuration and working directory. Do not move, replace, or delete database files until the intended canonical location, backup retention, and Git distribution policy are approved.

## Preliminary Git and safe-exclusion findings

The second verification below supersedes these preliminary findings with exact secret-history and path inventories.

- There is no checked-in `.gitignore`.
- `backend/.env` is tracked. It supplies the runtime database URL. Its contents should be reviewed privately for credentials before preparing the repository for publication; an ignore rule alone does not stop tracking an already tracked file.
- All ten `.db` paths listed above are tracked, including the empty file and duplicate snapshots.
- Python bytecode is tracked under backend and migrations.
- The Excel and biological data/source assets are also tracked. Avoid broad ignore rules such as `*.json`, `*.png`, `*.fa`, or `*.db` until the policy for the curated input assets, diagrams, active database, and backup files is explicit.

For a later approved ignore policy, start with local environment and generated artifacts (`.env` with an explicit `.env.example` exception, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, virtual environments, and SQLite `-wal`/`-shm` sidecars). Decide the active SQLite database and backup policy before adding database ignore rules or removing any tracked file from the index. Git ignore rules do not untrack existing files.

## Proposed organization

Prefer a minimal, reference-preserving layout first; avoid moving biological inputs merely to make the tree look conventional:

```text
backend/
  api/
    main.py
    dependencies.py
    routes/
  app/
    config.py
    database.py
    models/
  schemas/
  tests/
scripts/
migrations/
data/
  raw/
  test/
docs/
frontend/              # add only when a real integrated frontend is selected
```

Keep the current import source directories in place until their import/validation references and intended distribution are mapped. Treat the root HTML file as a static prototype until frontend integration is designed. Resolve the schema shim and app-entry alias only after confirming whether they are compatibility surfaces. Decide whether the canonical SQLite database is a distributed seed artifact or local runtime state before relocating or excluding it.

## Recommended next work, after approval

1. Decide and document the canonical database path, backup retention policy, and whether the active SQLite dataset belongs in Git.
2. Review the tracked `.env` locally for secrets; then propose explicit ignore rules and a safe untracking plan for generated bytecode, environment files, and approved database candidates.
3. Map each importer/validator and API media path to the biological source folders before proposing any source-archive removal or moves.
4. Make only the approved backend structure and ignore-rule changes; preserve migration history, dataset provenance, and current API import paths.
5. Confirm the selected frontend stack and API contract, then integrate the frontend and run backend, frontend, and end-to-end checks against the canonical database.

**No cleanup has been performed.** File moves, deletions, database changes, API changes, frontend changes, migrations, commits, merges, and pushes remain pending approval.

---

# Phase 6.5A — Second Verification

## Database configuration findings

`backend/app/config.py` derives `BACKEND_DIR` from the absolute source file path and points `SettingsConfigDict.env_file` to `backend/.env` by absolute path. The same environment file is therefore loaded from either the repository root or `backend/`, unless the process environment overrides its settings. The configured SQLite URL in that file is relative to the process working directory.

| Scenario | Effective database path | Finding |
|---|---|---|
| Server started from repository root with `.env` | `<repo>\phytostress.db` | Selects the complete checked-in database. |
| Server started from `backend\` with `.env` | `<repo>\backend\phytostress.db` | This file is absent. A normal SQLite connection may create an empty file, which will fail application queries due to missing tables. |
| `.env` unavailable; no process-level `DATABASE_URL` | `<repo>\backend\phytostress.db` | The default URL is absolute and points to the same absent backend-local database regardless of CWD. |
| Pytest from repository root, current `.env` | `<repo>\phytostress.db` for application `SessionLocal`; in-memory SQLite for fixture-injected tests | The suite does not use a single isolated database by default. |
| Pytest from `backend\`, current `.env` | `<repo>\backend\phytostress.db` for application `SessionLocal` | Same CWD-dependent hazard as server startup. |

`backend/tests/conftest.py::test_db` creates an in-memory database for schema tests and import tests that inject the fixture. `backend/tests/test_api.py` and tests in `test_alphafold_import.py`, `test_fasta_import.py`, and `test_string_import.py` create sessions from the global application `SessionLocal`. Those are configured with `DATABASE_URL`; from the repository root they would normally read the active root database. Their observed operations are reads, but their fixture arrangement is not isolated by default.

Other DB connection configuration:

- `backend/app/database.py` creates the shared SQLAlchemy engine from `settings.DATABASE_URL`.
- `migrations/env.py` replaces Alembic's configured URL with `settings.DATABASE_URL`; migrations therefore share the same environment-file/fallback path behavior.
- `alembic.ini` has a separate relative value `sqlite:///backend/phytostress.db`. Normal execution through `migrations/env.py` overrides it, but it is a misleading static default.
- `backend/.env.example` also contains a relative SQLite URL.
- `scripts/validate_string.py` directly opens the root `phytostress.db`; import scripts and other validators use the shared application engine.

**Canonical path recommendation (not implemented):** keep the complete root `phytostress.db` as the canonical development dataset and derive its URL from an absolute `Path` anchored to the repository root (the parent of `BACKEND_DIR`), not `Path.cwd()`. Align the environment example and Alembic fallback with that location. This makes both documented launch directories deterministic and avoids creating an empty backend-local database. A deliberate process environment override should remain possible for temporary/testing databases.

## Database hashes and comparison

All SQLite metadata and rows were read using read-only connections. Every non-empty database has 17 tables and Alembic revision `666cbd6082b0`. The SHA-256 values are lowercase and correspond to the current worktree files.

| Exact relative path | Bytes | SHA-256 | TF rows | Sequence rows | Structure rows | Interaction rows | Total rows |
|---|---:|---|---:|---:|---:|---:|---:|
| `phytostress.db` | 786,432 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | 63 | 46 | 60 | 489 | 1,420 |
| `phytostress_backup_pre_phase6_api.db` | 786,432 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | 63 | 46 | 60 | 489 | 1,420 |
| `phytostress_backup_phase5a_63records.db` | 421,888 | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | 63 | 0 | 0 | 0 | 825 |
| `phytostress_backup_pre_fasta_import.db` | 421,888 | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | 63 | 0 | 0 | 0 | 825 |
| `phytostress_backup_pre_alphafold_import.db` | 462,848 | `874b4cb0fbbdf056279deb45e78915868d51985eed32e96033242ed6620227cc` | 63 | 46 | 0 | 0 | 871 |
| `phytostress_backup_pre_string_import.db` | 499,712 | `a6c06b23798dbb1a49fe6fa77237d452d6a5b985f8a6ece91f5bb8a76293377f` | 63 | 46 | 60 | 0 | 931 |
| `phytostress_backup_phase4_5records.db` | 335,872 | `b22084229163bb374a380c4d10416f6bc763c5d9614333fff45fec8f0c2189f8` | 5 | 0 | 0 | 0 | 87 |
| `phytostress_backup_pre_full_import.db` | 335,872 | `784b8246bd7d6ead1f0c8c722986757854dab0a09ce39f755518af4c94b8c6c9` | 5 | 0 | 0 | 0 | 88 |
| `phytostress_backup_pre_test_import.db` | 335,872 | `95210d7fcd4ea7ecab2cfc202a351a9acb56f214b869e3aa0f9ffe188b54e68e` | 0 | 0 | 0 | 0 | 1 |
| `scripts/phytostress.db` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | — | — | — | — | 0 |

Active-database counts for all 17 tables: `alembic_version` 1; `import_audits` 1; `pathways` 110; `plants` 30; `protein_interactions` 489; `protein_sequences` 46; `protein_structures` 60; `research_papers` 60; `stress_conditions` 21; `target_genes` 75; `tf_families` 23; `tf_identifiers` 92; `tf_paper_associations` 63; `tf_pathway_associations` 121; `tf_stress_associations` 89; `tf_target_associations` 76; `transcription_factors` 63.

Other per-table counts were compared across all snapshots. The 63-TF pre-sequence state has the active dataset's shared counts for plants (30), families (23), stress conditions (21), papers (60), pathways (110), targets (75), identifiers (92), TF-paper links (63), TF-pathway links (121), TF-stress links (89), and TF-target links (76), plus the 17-table schema. Subsequent snapshots add sequences (46), structures (60), then interactions (489), respectively. The 5-TF snapshots have 4 plants, 3 families, 6 stress conditions, 5 papers, 10 pathways, 9 targets, 10 identifiers, 5 TF-paper links, 10 TF-pathway links, 9 TF-stress links, 9 TF-target links, and no sequence/structure/interaction rows; their import-audit counts are one and two. The pre-test snapshot has one Alembic version row and zero rows in every other table.

Key-record comparisons found complete-dataset IDs 1 `SlDOF22`, 31 `NLP1`, 60 `AHL10`, and 63 `AtC3H14`. The two early five-record databases have ID 1 `MdDOF54`. The active database and `phytostress_backup_pre_phase6_api.db` are byte-identical. `phytostress_backup_phase5a_63records.db` and `phytostress_backup_pre_fasta_import.db` are byte-identical. `phytostress_backup_phase4_5records.db` and `phytostress_backup_pre_full_import.db` have identical content in every non-audit table; their import-audit rows differ. `backend/phytostress.db` is absent and was not opened or created.

**Retention recommendation:** retain root `phytostress.db` as the current dataset. Preserve one local rollback snapshot for each materially different import state (five-record, 63-record, sequence-enriched, structure-enriched, and complete). Keep both early five-record files until audit provenance is resolved. The exact-duplicate backups, empty pre-test database, and zero-byte `scripts/phytostress.db` are deletion candidates only after explicit approval and an archive decision.

## Private `.env` security and Git history audit

The only tracked environment files are `backend/.env` and `backend/.env.example`. The private audit found these variable names in `backend/.env`:

| Variable | Sensitive? | Finding |
|---|---|---|
| `PROJECT_NAME` | No | Application metadata. |
| `ENVIRONMENT` | No | Deployment-mode setting; operational, not a credential. |
| `DEBUG` | No secret value, but operationally sensitive | Debug mode should be chosen deliberately for deployment. |
| `DATABASE_URL` | Potentially | Database URLs can carry credentials, but the inspected value is a local SQLite path and no credentials were detected. |
| `API_V1_PREFIX` | No | API routing configuration. |
| `CORS_ORIGINS` | No | Cross-origin policy configuration; review allowed origins before production deployment. |

The `.env` content was inspected without printing or recording values. Pattern-based checks of the working file, its available history blob, the `origin/main` blob, and tracked text files found no apparent API keys, passwords, credential-bearing URLs, or private-key markers. This heuristic is not proof that a file is secret-free. The `.env` has one available-history commit, `b07a95819cc198f2de05d4faf05a2844d17d61a1` (initial setup). `backend/.env` is present in `origin/main`; a live `git ls-remote` check confirmed `origin/main` is at the same commit as the local remote-tracking ref. Therefore this file has been pushed to the configured remote. No secret values were copied to this report.

**Safe remediation recommendation, pending approval:** retain needed non-secret defaults in `backend/.env.example`; add `backend/.env` to ignore rules; remove it from the Git index while preserving the local working copy; commit only after approval. An ignore rule does not remove a tracked file or erase history. No credential rotation is indicated by the inspection. If a separate secret is later identified, revoke/rotate it first, then coordinate any history rewrite and force-push with collaborators.

## Test baseline

No tracked `pytest.ini`, `pyproject.toml`, `tox.ini`, or `setup.cfg` configures pytest; test fixtures live in `backend/tests/conftest.py`. Since several test modules use application `SessionLocal`, I did not run the suite against the root DB. Instead I copied the root DB to a temporary file outside the repository, set `DATABASE_URL` to that copy, disabled bytecode writes and the pytest cache, then ran `python -m pytest -q -p no:cacheprovider` from the repository root. The temporary DB and its SQLite sidecars were removed after the run. The root DB SHA-256 was equal before and after the test run.

**Result:** 84 passed, 0 failed, 0 skipped, 0 errors; 1,237 warnings; 9.83 seconds. Warnings included one Starlette/httpx `TestClient` deprecation and SQLAlchemy/Python `datetime.utcnow()` deprecations, mostly from schema/import tests. The 23 schema/injected-import tests use the in-memory `test_db` fixture. The remaining API, AlphaFold, FASTA, and STRING tests use application `SessionLocal`; for this baseline they reached only the temporary copy.

For future safe runs before an isolated test fixture is implemented, first copy `phytostress.db` to a unique file under `$env:TEMP`, set process `DATABASE_URL` to the absolute SQLite URL for that file, run pytest, then remove that exact temporary file and any exact `-wal`/`-shm` sidecars. Do not rely on the current working directory to select a safe database.

## Git audit and proposed `.gitignore`

Current branch: `anudhritibhattacharjee-png-phase-6-5-backend-audit`, at commit `2a7a903`; it has no configured upstream. The configured remote is `origin` for `anudhritibhattacharjee-png/plant-stress-tf-database`. `origin/main` is currently the same commit as the live remote `main`. The only worktree change is this report.

Tracked audit totals: two environment files (`backend/.env`, `backend/.env.example`); 58 Python bytecode files (listed below); ten `.db` files (all listed in the database table); 874 biological source/derived assets totaling 208,541,999 bytes (~198.9 MiB). Exactly 34 tracked biological files are at least 1 MiB; their exact paths are in the classification section.

No root `.gitignore` exists. The following is a proposal only; it is not applied. The named database patterns are intentionally specific and do not use `*.db`.

```gitignore
# Local environment settings; retain the example template.
**/.env
**/.env.*
!**/.env.example

# Python and pytest generated files.
__pycache__/
*.py[cod]
.pytest_cache/
.venv/
venv/

# SQLite transient files only; do not ignore every .db file.
*.db-wal
*.db-shm
*.sqlite-wal
*.sqlite-shm

# Named local backups / accidental empty artifacts.
phytostress_backup_*.db
/scripts/phytostress.db
/backend/phytostress.db
```

This proposal deliberately leaves root `phytostress.db` tracked. Existing tracked `.env`, bytecode, or database files require an explicit index-removal decision; `.gitignore` alone will not untrack them.

## Exact cleanup classification

Classification is a recommendation only. No path below was removed, moved, ignored, or untracked.

### A. Retain permanently / keep as supported source

| Exact path or scoped path | Reason |
|---|---|
| `backend/api/` Python source excluding `__pycache__/` | FastAPI entry point, routers, dependencies. |
| `backend/app/` Python source excluding `__pycache__/`, `backend/app/main.py`, and `backend/app/schemas/__init__.py` | Configuration, database layer, and models; the two aliases are separately classified E. |
| `backend/schemas/` Python source excluding `__pycache__/` | API Pydantic response schemas. |
| `backend/tests/` Python source excluding `__pycache__/` | Verified test suite. |
| `backend/requirements.txt` | Runtime/test dependencies. |
| `backend/.env.example` | Safe configuration template. |
| `scripts/import_data.py`, `scripts/import_test_data.py`, `scripts/import_fasta.py`, `scripts/import_alphafold.py`, `scripts/import_string.py` | Used import workflows. |
| `scripts/validate_data.py`, `scripts/validate_fasta.py`, `scripts/validate_alphafold.py`, `scripts/validate_string.py` | Used validation workflows. |
| `migrations/env.py`, `migrations/versions/666cbd6082b0_initial_schema.py`, `migrations/README`, `alembic.ini` | Schema migration history/configuration. |
| `data/raw/prototype_63_records.json`, `data/test/test_records.json` | Import source and controlled-import test fixture. |
| `docs/` reports, including `docs/phase6_5_backend_cleanup_plan.md` | Project documentation, provenance, API and audit records. |
| `phytostress.db` | Current complete database (63 TFs, 46 sequences, 60 structures, 489 interactions); keep until the data-distribution policy is decided. |
| `PhytoStress_TF_Atlas.html` | Existing static prototype; preserve while frontend direction is undecided. |

### B. Exclude from future Git tracking after explicit untracking approval

| Exact path(s) | Reason |
|---|---|
| `backend/.env` | Local runtime settings; currently contains no apparent credential, but should not be committed as developer-specific configuration. Preserve the local copy. |
| The 58 tracked `.pyc` files listed in Appendix A | Generated Python bytecode, reproducible from source. |

### C. Archive locally

| Exact path | Reason |
|---|---|
| `phytostress_backup_phase4_5records.db` | Early five-record checkpoint. |
| `phytostress_backup_pre_full_import.db` | Same biological rows as the Phase 4 checkpoint but a distinct audit-row count. |
| `phytostress_backup_phase5a_63records.db` | 63-record pre-sequence checkpoint; canonical local copy for this stage. |
| `phytostress_backup_pre_alphafold_import.db` | Sequence-enriched checkpoint before structures. |
| `phytostress_backup_pre_string_import.db` | Structure-enriched checkpoint before interactions. |

### D. Candidate for deletion after explicit approval

| Exact path | Reason |
|---|---|
| `phytostress_backup_pre_phase6_api.db` | Byte-identical to retained root database. |
| `phytostress_backup_pre_fasta_import.db` | Byte-identical to the Phase 5A checkpoint retained locally. |
| `phytostress_backup_pre_test_import.db` | Schema-only snapshot with no biological or audit rows. |
| `scripts/phytostress.db` | Zero-byte file, no tables, and no script reference found. |
| `reference/PhytoStress_TF_Atlas.html` | Byte-identical to the retained root prototype; no in-repository usage found. Verify reference-folder intent first. |

### E. Requires further investigation

| Exact path(s) | Reason |
|---|---|
| `backend/app/schemas/__init__.py` | Wildcard compatibility re-export; no in-repository import found, external use unknown. |
| `backend/app/main.py` | App entry-point alias; documented launcher uses `backend.api.main:app`, deployment usage unknown. |
| `backend/phytostress.db` | Currently absent but selected by fallback config; settle the canonical path before changing ignores or structure. |
| `Transcription factors regulating plant stress (1).xlsm` and `data/raw/Transcription factors regulating plant stress (1).xlsm` | Exact duplicate workbook copies; source-of-truth and provenance role undecided. |
| `AlphaFold -20261008T053401Z-1-001/AlphaFold/` | 303 model/source/MSA/metrics/plot/log/environment files; importer and asset references require mapping before archiving/exclusion. |
| `FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/` | 41 source FASTA files used in ingestion and validation. |
| `STRING database information-20261008T053421Z-1-001/STRING database information/` | 488 source/derived files used in ingestion and audit. |
| `Cytoscape protein interactions-20261008T053406Z-1-001/Cytoscape protein interactions/` | 32 visualization files audited and associated with interactions. |

All biological source directories remain category E until their source-of-truth, runtime media, provenance, and distribution roles are confirmed. The 34 large tracked assets (at least 1 MiB) are:

```text
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_predicted_aligned_error_v1.json
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_scores_rank_004_alphafold2_ptm_model_2_seed_000.json
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_scores_rank_002_alphafold2_ptm_model_3_seed_000.json
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_scores_rank_003_alphafold2_ptm_model_4_seed_000.json
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_scores_rank_001_alphafold2_ptm_model_1_seed_000.json
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_scores_rank_005_alphafold2_ptm_model_5_seed_000.json
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H14_781a4/AtC3H14_781a4.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/BBX21_15acd/BBX21_15acd.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AHL10_f311a/AHL10_f311a.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H14_781a4/AtC3H14_781a4_env/bfd.mgnify30.metaeuk30.smag30.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/bfd.mgnify30.metaeuk30.smag30.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/bfd.mgnify30.metaeuk30.smag30(1).a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/MdDOF54_cff3d/MdDOF54_cff3d.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AHL10_f311a/AHL10_f311a_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/BBX21_15acd/BBX21_15acd_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/BnCDF1/AtDOF58_489cf.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155_env/bfd.mgnify30.metaeuk30.smag30.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/uniref(1).a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H14_781a4/AtC3H14_781a4_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtDOF58_7e6b1/AtDOF58_7e6b1.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/GhGT3b_A04_be592/GhGT3b_A04_be592.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/MdDOF54_cff3d/MdDOF54_cff3d_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/BnCDF1/AtDOF58_489cf_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtDOF58_7e6b1/AtDOF58_7e6b1_env/uniref.a3m
STRING database information-20261008T053421Z-1-001/STRING database information/OsDOF18/FunCoup_subnetwork.png
Cytoscape protein interactions-20261008T053406Z-1-001/Cytoscape protein interactions/OsDOF18.png
AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b_predicted_aligned_error_v1.json
AlphaFold -20261008T053401Z-1-001/AlphaFold/GhGT3b_A04_be592/GhGT3b_A04_be592_env/uniref.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b.a3m
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtPLATZ2_5dbaf/AtPLATZ2_5dbaf.a3m
```

### Appendix A — Exact tracked bytecode paths (58)

```text
backend/api/__pycache__/__init__.cpython-314.pyc
backend/api/__pycache__/dependencies.cpython-314.pyc
backend/api/__pycache__/main.cpython-314.pyc
backend/api/routes/__pycache__/__init__.cpython-314.pyc
backend/api/routes/__pycache__/families.cpython-314.pyc
backend/api/routes/__pycache__/health.cpython-314.pyc
backend/api/routes/__pycache__/interactions.cpython-314.pyc
backend/api/routes/__pycache__/papers.cpython-314.pyc
backend/api/routes/__pycache__/pathways.cpython-314.pyc
backend/api/routes/__pycache__/plants.cpython-314.pyc
backend/api/routes/__pycache__/search.cpython-314.pyc
backend/api/routes/__pycache__/sequences.cpython-314.pyc
backend/api/routes/__pycache__/stress_conditions.cpython-314.pyc
backend/api/routes/__pycache__/structures.cpython-314.pyc
backend/api/routes/__pycache__/targets.cpython-314.pyc
backend/api/routes/__pycache__/transcription_factors.cpython-314.pyc
backend/app/__pycache__/__init__.cpython-314.pyc
backend/app/__pycache__/config.cpython-314.pyc
backend/app/__pycache__/database.cpython-314.pyc
backend/app/models/__pycache__/__init__.cpython-314.pyc
backend/app/models/__pycache__/audit.cpython-314.pyc
backend/app/models/__pycache__/family.cpython-314.pyc
backend/app/models/__pycache__/identifier.cpython-314.pyc
backend/app/models/__pycache__/interaction.cpython-314.pyc
backend/app/models/__pycache__/paper.cpython-314.pyc
backend/app/models/__pycache__/plant.cpython-314.pyc
backend/app/models/__pycache__/sequence.cpython-314.pyc
backend/app/models/__pycache__/stress.cpython-314.pyc
backend/app/models/__pycache__/structure.cpython-314.pyc
backend/app/models/__pycache__/target.cpython-314.pyc
backend/app/models/__pycache__/tf.cpython-314.pyc
backend/schemas/__pycache__/__init__.cpython-314.pyc
backend/schemas/__pycache__/families.cpython-314.pyc
backend/schemas/__pycache__/interactions.cpython-314.pyc
backend/schemas/__pycache__/pagination.cpython-314.pyc
backend/schemas/__pycache__/papers.cpython-314.pyc
backend/schemas/__pycache__/pathways.cpython-314.pyc
backend/schemas/__pycache__/plants.cpython-314.pyc
backend/schemas/__pycache__/search.cpython-314.pyc
backend/schemas/__pycache__/sequences.cpython-314.pyc
backend/schemas/__pycache__/stress_conditions.cpython-314.pyc
backend/schemas/__pycache__/structures.cpython-314.pyc
backend/schemas/__pycache__/targets.cpython-314.pyc
backend/schemas/__pycache__/transcription_factors.cpython-314.pyc
backend/tests/__pycache__/__init__.cpython-314.pyc
backend/tests/__pycache__/conftest.cpython-314-pytest-9.1.1.pyc
backend/tests/__pycache__/test_alphafold_import.cpython-314-pytest-9.1.1.pyc
backend/tests/__pycache__/test_api.cpython-314-pytest-9.1.1.pyc
backend/tests/__pycache__/test_database_schema.cpython-314-pytest-9.1.1.pyc
backend/tests/__pycache__/test_fasta_import.cpython-314-pytest-9.1.1.pyc
backend/tests/__pycache__/test_full_dataset_import.cpython-314-pytest-9.1.1.pyc
backend/tests/__pycache__/test_string_import.cpython-314-pytest-9.1.1.pyc
backend/tests/__pycache__/test_test_import.cpython-314-pytest-9.1.1.pyc
migrations/__pycache__/env.cpython-314.pyc
migrations/versions/__pycache__/666cbd6082b0_initial_schema.cpython-314.pyc
scripts/__pycache__/import_data.cpython-314.pyc
scripts/__pycache__/import_string.cpython-314.pyc
scripts/__pycache__/import_test_data.cpython-314.pyc
```

### Appendix B — Exact duplicate-content groups

The SHA-256 scan found 13 groups comprising 70 tracked paths. Identical bytes do not necessarily imply semantic redundancy for generated per-suite assets.

| Group | Exact paths | Recommendation |
|---|---|---|
| Static HTML | `PhytoStress_TF_Atlas.html`; `reference/PhytoStress_TF_Atlas.html` | Retain root copy; reference copy is D. |
| Excel workbook | `Transcription factors regulating plant stress (1).xlsm`; `data/raw/Transcription factors regulating plant stress (1).xlsm` | E; determine canonical source/provenance. |
| Main database | `phytostress.db`; `phytostress_backup_pre_phase6_api.db` | Keep root; backup is D. |
| Phase 5A database | `phytostress_backup_phase5a_63records.db`; `phytostress_backup_pre_fasta_import.db` | Archive Phase 5A copy; duplicate pre-FASTA copy is D. |
| Python module bytes | `backend/api/__init__.py`; `backend/app/main.py` | Identical bytes but different paths; retain `backend/api/__init__.py` under A, while `backend/app/main.py` remains category E. |
| Empty artifacts | Twelve `*.done.txt` files listed immediately below; empty `pdb70.m8` files at `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtDOF58_7e6b1/AtDOF58_7e6b1_env/pdb70.m8`, `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtPLATZ2_5dbaf/AtPLATZ2_5dbaf_env/pdb70.m8`, `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtPLATZ4_e1c1e/AtPLATZ4_e1c1e_env/pdb70.m8`, `AlphaFold -20261008T053401Z-1-001/AlphaFold/BnCDF1/AtDOF58_489cf_env/pdb70.m8`, `AlphaFold -20261008T053401Z-1-001/AlphaFold/MdDOF54_cff3d/MdDOF54_cff3d_env/pdb70.m8`; and `scripts/phytostress.db` | AlphaFold artifacts E pending source-job audit; empty script DB D. |
| Duplicate MSA | `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/bfd.mgnify30.metaeuk30.smag30.a3m`; `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/bfd.mgnify30.metaeuk30.smag30(1).a3m` | E; confirm duplicate extraction. |
| Duplicate archive | `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/out.tar.gz`; `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/out.tar(1).gz` | E; archive provenance unresolved. |
| Duplicate UniRef MSA | `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/uniref.a3m`; `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/uniref(1).a3m` | E; confirm duplicate extraction. |
| Identical suite configs (7) | `AlphaFold -20261008T053401Z-1-001/AlphaFold/{AHL10_f311a,AtC3H14_781a4,AtC3H15_262f9,AtPLATZ2_5dbaf,AtPLATZ4_e1c1e,BBX21_15acd,GhGT3b_A04_be592}/config.json` | E; each exact path is a separate suite directory. |
| Identical suite configs (5) | `AlphaFold -20261008T053401Z-1-001/AlphaFold/{AtDOF58_7e6b1,BnCDF1,CDF3_8413b,MdDOF54_cff3d,MtNLP1_95155}/config.json` | E; each exact path is a separate suite directory. |
| Identical MSA scripts (12) | `AlphaFold -20261008T053401Z-1-001/AlphaFold/{AHL10_f311a,AtC3H14_781a4,AtC3H15_262f9,AtDOF58_7e6b1,AtPLATZ2_5dbaf,AtPLATZ4_e1c1e,BBX21_15acd,BnCDF1,CDF3_8413b,GhGT3b_A04_be592,MdDOF54_cff3d,MtNLP1_95155}/*_env/msa.sh` | E; copied generated scripts have suite-specific context. |
| Identical citations (12) | `AlphaFold -20261008T053401Z-1-001/AlphaFold/{AHL10_f311a,AtC3H14_781a4,AtC3H15_262f9,AtDOF58_7e6b1,AtPLATZ2_5dbaf,AtPLATZ4_e1c1e,BBX21_15acd,BnCDF1,CDF3_8413b,GhGT3b_A04_be592,MdDOF54_cff3d,MtNLP1_95155}/cite.bibtex` | E; common software citation copied per suite. |

In the three brace-enumerated groups, braces enumerate the exact suite directory names in the one exact root shown; they are descriptive path sets, not proposed ignore rules.

The twelve zero-byte AlphaFold completion-marker paths are:

```text
AlphaFold -20261008T053401Z-1-001/AlphaFold/AHL10_f311a/AHL10_f311a.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H14_781a4/AtC3H14_781a4.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtDOF58_7e6b1/AtDOF58_7e6b1.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtPLATZ2_5dbaf/AtPLATZ2_5dbaf.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/AtPLATZ4_e1c1e/AtPLATZ4_e1c1e.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/BBX21_15acd/BBX21_15acd.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/BnCDF1/AtDOF58_489cf.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/GhGT3b_A04_be592/GhGT3b_A04_be592.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/MdDOF54_cff3d/MdDOF54_cff3d.done.txt
AlphaFold -20261008T053401Z-1-001/AlphaFold/MtNLP1_95155/MtNLP1_95155.done.txt
```

## Phase 6.5B — Controlled cleanup execution

**Execution date:** 2026-10-30
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`

The approved, limited cleanup is complete and remains uncommitted and unpushed for review. The Phase 6.5A inventory and source classifications above are retained. The earlier database hash entry contained a transcription error; the corrected SHA-256 below matches both the checked-in `HEAD` database blob and `phytostress_backup_pre_phase6_api.db`.

### Changes made

- Added the repository-root `.gitignore`. It excludes local `.env` files except `.env.example`, Python bytecode/cache, test cache, virtual environments, build artifacts, logs, SQLite WAL/SHM sidecars, and IDE/OS temporary files. It contains no blanket database rule and does not ignore biological inputs.
- Updated `backend/app/config.py` so the default database is the absolute repository-root `phytostress.db`. Relative SQLite paths from the local `.env` or an explicit override are resolved against the repository root; absolute SQLite paths and non-SQLite database URLs remain available as overrides.
- Updated `backend/tests/conftest.py` to copy the active database to a temporary directory and force the application's `DATABASE_URL` to that copy before importing application database modules. The test engine is disposed and the temporary directory is removed at pytest shutdown. A guard raises if the application engine resolves to the production database.
- Replaced `backend/.env.example` with a template containing only non-secret settings and a commented path placeholder.
- Preserved the existing `backend/.env` working copy and removed it only from Git's index. Removed 58 tracked `.pyc` files from the index without deleting source files. The exact bytecode paths are in Appendix A.
- Created `README.md` because no root README existed. It documents startup, API docs, canonical database resolution, overrides, and isolated pytest behavior.
- Created `docs/phase6_5_cleanup_completion_report.md` with the verification results and remaining candidate list.

No biological data, database file, backup, frontend file, importer, validator, migration, API route, or source directory was deleted, moved, renamed, or modified. `scripts/phytostress.db` remains untouched. A fresh source-text search found no reference to that exact path; all historical databases remain retained.

### Database verification

The active root database hash before and after the test and API checks is `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`. The root database and `phytostress_backup_pre_phase6_api.db` remain byte-identical. All 17 table counts are unchanged:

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

No `backend/phytostress.db`, test database in the repository, SQLite sidecar, or other second production database was created.

### Test and API verification

The complete suite passed: **84 passed, 0 failed, 0 skipped, 0 errors** (1,237 pre-existing deprecation warnings). Application-backed tests used the isolated temporary copy, which was removed after the run.

The server started from the repository root and from the system temporary directory (with the repository supplied as Uvicorn's app directory). In both locations, `/api/health` returned `ok` with a connected database, `/docs` returned HTTP 200, and `/openapi.json` returned valid OpenAPI with 26 paths. Database resolution probes also verified the root `.env` URL, the no-`.env` fallback, backend-directory launch, and an explicit temporary SQLite override.

### Proposed database archival list

This list proposes future local archiving only; none of these files was moved or deleted:

| Exact relative path | Proposed handling |
|---|---|
| `phytostress_backup_phase4_5records.db` | Preserve as the early five-record checkpoint. |
| `phytostress_backup_pre_full_import.db` | Preserve separately; its audit rows differ from the other early snapshot. |
| `phytostress_backup_phase5a_63records.db` | Preserve as the pre-sequence 63-record checkpoint. |
| `phytostress_backup_pre_fasta_import.db` | Exact duplicate of the Phase 5A checkpoint; retain until explicit backup consolidation approval. |
| `phytostress_backup_pre_alphafold_import.db` | Preserve as the sequence-enriched checkpoint. |
| `phytostress_backup_pre_string_import.db` | Preserve as the structure-enriched checkpoint. |
| `phytostress_backup_pre_phase6_api.db` | Byte-identical to the active database; retain pending backup policy approval. |
| `phytostress_backup_pre_test_import.db` | Preserve the schema-only checkpoint pending provenance decision. |
| `scripts/phytostress.db` | Zero-byte file; no source-text reference found, but retained pending explicit approval. |

All root and historical database files remain tracked. The root `phytostress.db` remains the canonical active and tracked database.

---

**Review status:** no commit, push, merge, or pull request was created. Changes are presented for user review.

---

# Phase 6.5C — Hierarchy Alignment Planning

The follow-up hierarchy proposal is in [`docs/phase6_5_hierarchy_migration_plan.md`](phase6_5_hierarchy_migration_plan.md). The public recursive tree of `crispin-kenslin/milletgenesdb` was inspected and verified to contain a Python `backend/app/routers` and `backend/app/services`, plus a Vite/React `frontend/`; nested structure was accessible. The proposal adopts only the backend/frontend separation and clear backend grouping, without copying reference code or data.

The hierarchy plan provides the proposed PhytoStress tree, maps every backend source/configuration path and all nine Python scripts, records import/startup/database/Alembic/test/script/frontend path impacts, and lists exact duplicate and deletion candidates. `phytostress.db` remains the canonical root database; all historical backups, biological source data, importers, validators, tests, migrations, and frontend prototype are retained. The plan is not authorization to implement or delete anything.

The planning report is superseded by the completed implementation recorded below and in [`docs/phase6_5_hierarchy_migration_report.md`](phase6_5_hierarchy_migration_report.md). Phase 6.5B's existing staged deletions and local edits were preserved; no commit, push, merge, or pull request was made.

## Phase 6.5C hierarchy implementation

The approved source organization is implemented. Router implementations now live in `backend/app/routers/`; schema implementations live in `backend/app/schemas/`; the nine import and validation implementations are under `scripts/importers/` and `scripts/validators/`; and the static prototype is at `frontend/index.html`. Thin compatibility modules retain the existing `backend.api.main:app`, `backend.api.routes.*`, `backend.schemas.*`, and root-level `scripts/*.py` paths.

The existing `backend/app/config.py` and `backend/app/database.py` remain at their paths and continue to own settings, the canonical root database URL, the SQLAlchemy engine, and the single shared `Base`. No second model base or service implementation was introduced. `backend/app/services/` is prepared for future reusable operations; the existing routes contain direct ORM query handlers without a shared service implementation whose extraction could be made without altering their behavior.

Verification is recorded in [`docs/phase6_5_hierarchy_migration_report.md`](phase6_5_hierarchy_migration_report.md): 84 tests passed; the old and new ASGI import paths resolve to the same app; all 26 API paths and methods match the pre-move inventory; Alembic reports revision `666cbd6082b0`; and the active database SHA-256 and 17 table counts are unchanged. Three existing read-only validators report expectations that conflict with already-imported sequence, structure, and interaction records; these findings were not hidden or weakened. The static prototype and duplicate reference HTML remain byte-identical.

Historical databases, biological source files, tests, Alembic revision files, and `reference/PhytoStress_TF_Atlas.html` were retained. No actual source/data file was deleted; source implementations were relocated and legacy paths remain as wrappers. The previously staged `.env` and bytecode removals, all pre-existing Phase 6.5B edits, and the local `backend/.env` were preserved. All changes remain uncommitted and unstaged beyond their pre-existing index state.

## Phase 6.5D validator reconciliation

The Phase 5A–5D validators have now been reconciled with the fully populated database. The old Phase 5A general validator and Phase 5B/5C domain validators treated later-phase sequence, structure, or interaction records as unexpected; these were stale phase-order assumptions, not evidence that the biological database was corrupted. The current checks validate the complete database, FASTA sequence/source concordance, AlphaFold structure/source metadata, and STRING/FunCoup interaction integrity, respectively. Counts and source inventory totals are informational and are not hardcoded pass criteria. Optional sequence/structure coverage and non-TF interaction partners remain supported.

The active database was tested through isolated copies only. Its SHA-256 remained `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`; all 17 table counts matched the before-run inventory. The complete suite now reports 89 passed (the original 84 plus five validator tests), and each validator passed on an isolated populated copy. The reconciliation details and backend/API verification are in [`phase6_5_validator_reconciliation_report.md`](phase6_5_validator_reconciliation_report.md). No database, biological source, backup, API behavior, or frontend file was modified for this phase.
