# Phase 6.5B — Controlled Cleanup Completion Report

**Date:** 2026-10-30
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`
**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`

## Outcome

The authorized cleanup is complete for review. The pre-existing Phase 6.5A audit report is preserved and updated with this phase's addendum. No commit, push, merge, or pull request was made.

## Files changed

| Path | Change |
|---|---|
| `.gitignore` | Added local config, generated Python/test/build, log, SQLite sidecar, and IDE/OS temporary exclusions. No `*.db` rule is present. |
| `README.md` | Created; no root README existed. Documents FastAPI startup, API docs, database resolution/overrides, and isolated tests. |
| `backend/app/config.py` | Defaults to the absolute repository-root database and resolves relative SQLite paths from the repository root, not the current working directory. |
| `backend/tests/conftest.py` | Forces application-backed tests onto a temporary copy of the active database, checks against accidental active-DB use, then disposes and removes the test DB. |
| `backend/.env.example` | Replaced with non-secret template values and a commented placeholder for an optional absolute SQLite override. |
| `backend/.env` | Removed from Git tracking; the local working copy remains present and was not edited. |
| 58 tracked `.pyc` files | Removed from Git tracking only; Python sources remain. The exact paths are enumerated in Appendix A of `docs/phase6_5_backend_cleanup_plan.md`. |
| `docs/phase6_5_backend_cleanup_plan.md` | Preserved the prior audit, corrected the transcription error in its active/backup SHA-256 entries, and added this phase's results and archive proposal. |
| `docs/phase6_5_cleanup_completion_report.md` | Added this report. |

The `.env` content is intentionally not reproduced in this report or in the review diff.

## Database configuration and isolation

`phytostress.db` at the repository root remains canonical. Both the default without `.env` and the relative SQLite URL in the preserved local `.env` resolve to that root database from the repository root and from `backend\`. An explicit `DATABASE_URL` still overrides it, including an absolute temporary SQLite database.

The pytest configuration copies the active database to a fresh OS temporary directory and sets the override before application imports. A runtime guard rejects an engine pointed at the production database. The test engine is disposed and the copy removed at pytest shutdown.

## Database integrity

The active database SHA-256 before and after testing/API verification is:

`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

The active root database remains byte-identical to `phytostress_backup_pre_phase6_api.db`. Its 17 table counts are:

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

The biological record totals remain 63 transcription factors, 46 sequences, 60 structures, and 489 interactions. No second production database or SQLite sidecar was created.

## Git exclusions and retained data

The new `.gitignore` excludes `.env` and `.env.*` while re-including `.env.example`, Python bytecode and cache, pytest cache, `.venv`/`venv`, Python build artifacts, logs, SQLite `-wal`/`-shm` sidecars, and IDE/OS temporary files. It does not exclude any `.db` generally, and root `phytostress.db` remains tracked. Curated JSON, FASTA, PDB, PNG, Excel, AlphaFold, STRING/FunCoup, Cytoscape, source scripts, tests, migrations, docs, and both HTML frontend prototypes are retained and unchanged.

`backend/.env` is still available locally, is no longer tracked, and is ignored by the new rules. No secrets or credentials were copied into `.env.example`; no history rewrite or credential rotation was performed.

No historical database was deleted, moved, or untracked. The archive proposal and exact paths are in the Phase 6.5B addendum to `docs/phase6_5_backend_cleanup_plan.md`. The empty `scripts/phytostress.db` remains untouched after a fresh source-text search found no references.

## Verification results

- **Pytest:** 84 passed, 0 failed, 0 skipped, 0 errors; 1,237 deprecation warnings.
- **Database configuration:** canonical root path resolved from repository-root and backend working directories; fallback without `.env` and explicit override verified.
- **API from repository root:** `/api/health` returned `ok`/`connected`; `/docs` returned HTTP 200; `/openapi.json` returned valid OpenAPI.
- **API from another working directory:** same endpoint results; OpenAPI contained 26 paths.
- **Production data:** final SHA-256 and all 17 table counts match the pre-test baseline; full-data backup remains byte-identical.
- **Git:** `.env` and all 58 tracked `.pyc` files are no longer in the index; local `.env` remains; no tracked bytecode remains.

## Remaining cleanup candidates

- Historical SQLite backups remain retained pending a separate approved archive/retention decision.
- `scripts/phytostress.db` remains as a zero-byte file pending explicit approval, despite no references found in tracked text.
- Duplicate `reference/PhytoStress_TF_Atlas.html`, duplicate source workbook, AlphaFold extraction duplicates, suite-generated files, and backend compatibility aliases remain unchanged pending the Phase 6.5A provenance and usage decisions.
- Frontend-to-API integration and end-to-end testing remain separate future work.

## Files intentionally left untouched

All database files and biological records; frontend HTML; source workbooks, FASTA/PDB/PNG and STRING/FunCoup/Cytoscape assets; importers and validators; tests' biological test inputs; migrations; API route behavior; and Git history.
