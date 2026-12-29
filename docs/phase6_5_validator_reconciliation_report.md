# Phase 6.5D — Validator Reconciliation and Backend Stabilisation

**Date:** 2026-10-30
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`
**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`

## Outcome

The four read-only validators now check the database as it exists after Phases 5A–5D instead of enforcing assumptions from an earlier import phase. The original validator discrepancies were caused by stale phase-era expectations, not corrupt biological data. All four validators passed against an isolated copy of the active database. The production database hash and all 17 table counts were unchanged.

No biological data, API behavior, frontend file, migration, database file, or backup was modified. No commit, push, merge, or pull request was created.

## Validator purpose and findings

| Validator | Original scope and phase | Prior discrepancy | Current mandatory checks |
|---|---|---|---|
| `scripts/validators/validate_data.py` | General curated dataset reconciliation from Phase 5A. The curated JSON and `docs/full_dataset_reconciliation.md` describe the 63-record source. | Its phase-era expectations treated sequence, structure, and interaction tables as future imports and required them to be empty. That is obsolete after Phases 5B–5D. | SQLite foreign-key integrity, required TF relationships, and concordance of the curated source records with database TF records. Table counts are reported dynamically for information only. |
| `scripts/validators/validate_fasta.py` | Sequence/source validation for Phase 5B; `docs/fasta_import_report.md` documents the source normalization and relational mappings. | It rejected the 60 later AlphaFold structures and 489 later interactions because those tables were expected to be empty in Phase 5B. It also gated on historical fixed totals. Three source sequences contain embedded whitespace that the importer normalized. | Source-file and stored-sequence concordance after whitespace normalization; amino-acid validity; length and optional molecular-weight metadata; sequence-to-TF/plant/family relationships. Known shared, composite, synthetic-header, and Medicago disambiguation cases remain supported. Structures and interactions are outside this validator's domain. |
| `scripts/validators/validate_alphafold.py` | Structure/source validation for Phase 5C; `docs/alphafold_import_report.md` documents the 303 source files, 60 PDB models, and 12 modeled TFs. | It flagged all 489 Phase 5D interactions as unexpected and relied on fixed historical totals/coverage expectations. | PDB source/path concordance, structure-to-TF relationships, rank metadata, coordinate/sequence residue concordance, provided pLDDT bounds, and provided image references. Missing structures for individual TFs are informational, not failures. |
| `scripts/validators/validate_string.py` | STRING/FunCoup interaction validation for Phase 5D; `docs/string_import_report.md` records interaction source and asset context. | It passed the current snapshot, but its fixed source, record, and asset totals would make future legitimate dataset changes look erroneous. SQLite text in a numeric score column could also escape the intended validation path with a `TypeError`. | Read-only SQLite integrity and foreign-key checks, focal TF association, non-empty partner/source fields, numeric finite score bounds, and existence of referenced images. Partners are not required to be TF records because external non-TF partners are valid. Source and table counts are informational. |

### Database-path and integrity investigation

The validators use the repository-root database configuration or a path derived from the validator location; no stale backend-local path was the cause of the reported findings. The active root `phytostress.db` has no foreign-key violations or orphan sequence, structure, or interaction focal-TF links. The current schema intentionally allows optional sequence/structure metadata and does not model external interaction partners as transcription-factor rows.

Counts are not used as changing-dataset acceptance thresholds. Missing sequence or structure coverage for an individual TF is reported as an informational limitation. The STRING validator reports that an empty interaction table leaves no interaction records to validate; it does not require the historical count of 489.

## Files changed for Phase 6.5D

- Updated `scripts/validators/validate_data.py`, `validate_fasta.py`, and `validate_alphafold.py` to validate their present data domains and relationships without treating later-phase tables as errors or fixing historical record totals.
- Updated `scripts/validators/validate_string.py` to keep score validation safe for malformed non-numeric SQLite values and to retain dynamic/informational inventory counts.
- Added `backend/tests/test_validators.py`. The tests cover all four validators on the populated isolated database and deliberately corrupt only temporary database copies to confirm detection of a broken TF foreign key, FASTA length metadata, out-of-range AlphaFold pLDDT, and a non-numeric interaction score.
- Updated `README.md` with validator commands, scope, and read-only database behavior.
- Updated `docs/phase6_5_backend_cleanup_plan.md` with the Phase 6.5D findings and result.
- Created this report.

No files were removed. The local `backend/.env`, the pre-existing staged Phase 6.5B deletions, and all prior staged, unstaged, and untracked Phase 6.5B/6.5C work were preserved.

## Validation results

All four validators passed when pointed at a temporary copy of `phytostress.db`:

- General data: **PASSED**; 63/63 curated TF source records concordant.
- FASTA: **PASSED**; source/database sequence checks passed. Reported counts (informational): 41 physical source files, 46 relational sequence rows, 41 distinct TFs, and 24,710 database residues.
- AlphaFold: **PASSED**; source/PDB and structure metadata checks passed. Reported counts (informational): 303 source files, 60 PDBs and structure rows, 12 TFs with structures, and 51 TFs without a structure record.
- STRING/FunCoup: **PASSED**; score, focal-TF, relationship, and image checks passed. Reported counts (informational): 489 interactions, 45 focal TFs, 482 STRING rows, 7 FunCoup rows, and 856 linked image paths checked with none missing.

The full suite completed with **89 passed, 0 failed, 0 skipped, 0 errors**. This includes the 84 previously passing tests and five new validator tests. Pytest emitted 1,237 dependency/deprecation warnings; the existing Starlette/httpx `TestClient` and `datetime.utcnow()` deprecations remain.

## Backend verification

- Both `backend.app.main:app` and `backend.api.main:app` resolve to the same FastAPI application.
- Both entry points returned HTTP 200 for `/api/health`, `/docs`, and `/openapi.json`.
- Both OpenAPI documents contain the same 26 API paths and 26 path/method entries; all 12 routers are registered.
- `python -m alembic -c alembic.ini current` reports `666cbd6082b0 (head)`. No migration was created.
- The database resolves to the repository-root file when configuration is imported from an unrelated working directory.
- All 18 canonical and legacy importer/validator Python module paths imported successfully. Importer execution was not run because importers can write to a database; validators were executed separately and read-only.
- `frontend/index.html` remains untouched. It has inline CSS/JavaScript and no local asset references that require relocation; the local asset check found no missing files.
- Pytest's fixture directs application-backed tests to a temporary copy and raises if the application engine points at the active database. Temporary validator/test copies were removed after use.

## Active database comparison

The SHA-256 before and after the isolated validator and test runs is identical:

`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

All counts below match the before-run baseline:

| Table | Rows |
|---|---:|
| `alembic_version` | 1 |
| `import_audits` | 1 |
| `pathways` | 110 |
| `plants` | 30 |
| `protein_interactions` | 489 |
| `protein_sequences` | 46 |
| `protein_structures` | 60 |
| `research_papers` | 60 |
| `stress_conditions` | 21 |
| `target_genes` | 75 |
| `tf_families` | 23 |
| `tf_identifiers` | 92 |
| `tf_paper_associations` | 63 |
| `tf_pathway_associations` | 121 |
| `tf_stress_associations` | 89 |
| `tf_target_associations` | 76 |
| `transcription_factors` | 63 |

The repository still contains the canonical database, the previously inventoried historical backup databases, and the zero-byte `scripts/phytostress.db` candidate; none was altered or removed. No temporary validation database was left in the repository.

## Remaining limitations

- Sequence and structure source coverage is incomplete by design; the validators do not infer missing biological records or require every TF to have these data.
- STRING interaction partners may be external proteins and are therefore checked for partner identity, not required to have TF rows.
- Historical import reports contain snapshot inventory values. The validators no longer use those snapshot totals as acceptance thresholds.
- The Starlette/httpx and SQLAlchemy datetime deprecation warnings are unrelated to validator reconciliation and remain for a separately scoped dependency/code maintenance task.

## Git and review status

No changes were staged by this phase. The existing staged index state and pre-existing Phase 6.5B/6.5C changes remain intact. No commit, push, merge, or pull request was created; changes are left for review.
