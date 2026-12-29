# Phase 8C — Git Cleanup Execution Report

**Date:** 2026-11-02  
**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`  
**Branch:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`

## Summary

Executed only the three approved index-only Git removals and appended only
the two approved root `.gitignore` rules. All three local database files
remain at their original paths and their SHA-256 hashes are unchanged. The
canonical database, biological research assets, and prototypes were not
modified. No code, API, database records, migrations, deployment settings,
or CORS behavior was changed.

## Approved index-only removals

| Relative path | SHA-256 before | SHA-256 after | Local file remains | Git tracking after |
|---|---|---|---|---|
| `scripts/phytostress.db` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Yes, 0 bytes | No |
| `phytostress_backup_pre_fasta_import.db` | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | Yes, 421,888 bytes | No |
| `phytostress_backup_pre_phase6_api.db` | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | Yes, 786,432 bytes | No |

These are the only untracking operations performed. The removals are staged
index deletions via `git rm --cached`; the local worktree copies remain
byte-for-byte intact. The canonical `phytostress.db` remains tracked.

## `.gitignore`

Appended exactly these two rules; each appears once:

```gitignore
# Root-level Vite optimizer cache.
/.vite/

# Empty legacy database placeholder.
/scripts/phytostress.db
```

The `.gitignore` change is unstaged. All pre-existing ignore rules and
comments were preserved. No general database or biological-file ignore
patterns were added.

## Canonical database verification

Canonical database path: `phytostress.db`  
SHA-256 before and after:  
`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

SQLite `PRAGMA integrity_check` returned `ok`. The database remains tracked
and contains the same 17 tables and row counts:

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

## Biological assets and prototype verification

All **864** tracked files across the four AlphaFold, Cytoscape, FASTA, and
STRING/FunCoup source directories remain present and unchanged. Their
combined size is 207,905,575 bytes; the sorted path/content manifest hash is
unchanged at
`a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`.

The duplicate AlphaFold archive
`AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/out.tar(1).gz`
remains present and tracked with SHA-256
`4b84e50b5ea7732e50ce05c5225e1cb6d5888a45fc686d26214009916267b518`.

Both prototype copies were checked and remain unchanged:

- `reference/PhytoStress_TF_Atlas.html`: 78,038 bytes,
  SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.
- `frontend/prototype-reference/index.html`: 78,038 bytes,
  SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.

The pre-existing deletion of the separate root `PhytoStress_TF_Atlas.html`
was not changed or restored.

## Git state preservation

Immediately before execution, Git status contained 141 entries: 59 staged,
50 unstaged, and 32 untracked. The branch and all existing work were
preserved.

After the three index-only removals and `.gitignore` edit, before creating
this report, Git status contained 145 entries: 62 staged, 50 unstaged, and
33 untracked. The three staged additions are exactly the approved database
deletions; the prior 59 staged changes remain. The `.gitignore` edit remains
unstaged. The three retained local files are visible as untracked unless
ignored by the exact approved rule; `scripts/phytostress.db` is ignored as
intended. The existing root `.vite/` cache is now ignored by the approved
root-anchored rule.

No unapproved path was removed from Git tracking. No commit, push, merge,
pull request, reset, stash, or history rewrite was performed. Removing
tracking does not remove copies from earlier Git history, other clones, or
forks.

`git diff --check` and `git diff --cached --check` both passed after the
cleanup. The report itself is a new untracked documentation file, so final
status includes this additional report path.

## Issues

No hash mismatch or verification failure occurred. The local copies of the
three approved paths, the canonical database, all research-source files, and
the prototype files remain unchanged.

Phase 8C is complete. No CORS remediation or deployment configuration was
started.
