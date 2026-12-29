# Phase 8B — Controlled Git Cleanup Proposal

**Status:** Reconstructed from the completed Phase 8B dry-run findings and the
Phase 8A audit. The original report file could not be located in the current
repository, either other registered worktree, the available documentation, or
Git history. This document records the prior proposal; it does not authorize
or perform cleanup.

**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`  
**Branch at dry-run:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`

## 1. Purpose and scope

The dry-run distinguished runtime data, the canonical database, original
scientific sources, historical backups, test/temporary data, and verified
duplicates. Its limited proposal was to untrack exactly three candidate
database paths while retaining their local copies, and to add exactly two
narrow `.gitignore` rules. No other database, research asset, application
code, data, or Git history change was proposed.

This is a proposal only. No `git rm`, ignore-file edit, deletion, move,
rename, staging, commit, push, history rewrite, or external upload is
authorized by this report.

## 2. Dry-run findings and proposed candidates

The hashes, file sizes, Git tracking state, and dependency assessment below
are the recorded findings from the completed dry-run and Phase 8A inventory.
They are not represented as a fresh filesystem check performed while
reconstructing this document.

| Exact relative path | Recorded size | Recorded SHA-256 | Recorded tracking state | Classification and dependency findings | Proposal and local preservation |
|---|---:|---|---|---|---|
| `scripts/phytostress.db` | 0 bytes | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Tracked and clean at dry-run | **E — Test or temporary data / empty placeholder.** Zero-byte file. API configuration resolves the canonical root `phytostress.db`; no current runtime or test reference to this path was found. | Candidate for index-only removal. Keep the zero-byte local file at the same path. No application impact was expected. |
| `phytostress_backup_pre_fasta_import.db` | 421,888 bytes | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | Tracked and clean at dry-run | **F — Verified duplicate; historical backup.** Byte-identical to `phytostress_backup_phase5a_63records.db`. No current runtime or test dependency was found. | Candidate for index-only removal. Keep its local copy at the same path; the identical Phase 5A backup remains. No application impact was expected. |
| `phytostress_backup_pre_phase6_api.db` | 786,432 bytes | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | Tracked and clean at dry-run | **F — Verified duplicate; historical backup.** Byte-identical to canonical `phytostress.db`. No current runtime or test dependency was found. | Candidate for index-only removal. Keep its local copy at the same path; the canonical database remains tracked. No application impact was expected. |

“Index-only removal” means a future approved change would remove the named
path from Git tracking without deleting its worktree copy. Before any such
operation, verify current existence, hash, tracking status, and database
integrity again. The local copies must remain byte-for-byte unchanged.

## 3. Files and assets that remain protected

- The canonical `phytostress.db` remains tracked and preserved. Phase 8A
  recorded SHA-256
  `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`,
  17 tables, and an `integrity_check` result of `ok`.
- The identical `phytostress_backup_phase5a_63records.db` remains tracked.
- All other historical database backups remain available locally; no other
  database removal is part of this proposal.
- The original 864 scientific files across the AlphaFold, Cytoscape, FASTA,
  and STRING/FunCoup source directories remain tracked and unchanged. They
  total 207,905,575 bytes according to Phase 8A.
- Source trees remain at their current paths because importers, validators,
  and tests rely on them. This proposal does not remove any FASTA, PDB,
  STRING/FunCoup, Cytoscape, or other original research file.
- `data/raw/Transcription factors regulating plant stress (1).xlsm`,
  `data/raw/prototype_63_records.json`, and `data/test/test_records.json`
  remain preserved.
- The duplicate AlphaFold archive
  `AlphaFold -20261008T053401Z-1-001/AlphaFold/AtC3H15_262f9/AtC3H15_262f9_env/out.tar(1).gz`
  remains tracked. The existing AlphaFold test expects the complete
  303-file source tree; no removal is proposed.
- The canonical database and source files must not be modified, moved,
  renamed, or replaced as part of this cleanup.

## 4. Proposed `.gitignore` additions

Only the following two rules were proposed:

```gitignore
# Root-level Vite optimizer cache.
/.vite/

# Empty legacy database placeholder.
/scripts/phytostress.db
```

The first rule is anchored to the repository-root Vite cache. The second is
anchored to the single empty placeholder path; it does not match other
database files. These rules do not ignore general `.db`, `.fa`, `.pdb`,
`.gz`, or research-data paths. The actual `.gitignore` must be edited
additively, preserving every existing line and comment. Adding an ignore
rule alone does not untrack a file already in Git.

## 5. Risk assessment

| Risk | Assessment | Mitigation / constraint |
|---|---|---|
| Local data loss | Index-only removal should preserve the three local files, but an incorrect command or later cleanup could delete them. | Use only exact approved paths with `git rm --cached --`; verify local existence and SHA-256 before and after. Do not run filesystem deletion. |
| Accidental broad untracking | Broad pathspecs or blanket ignore patterns could remove or hide required scientific files. | Do not use wildcard database or biological-file patterns. Limit changes to the three paths and two exact ignore rules. |
| Runtime/test impact | The empty placeholder and two historical duplicates were not identified as current runtime/test dependencies. The canonical DB remains. | Recheck references and run only safe, relevant verification after approval; do not alter the canonical DB. |
| History retention | Untracking affects future snapshots only. Prior commits, clones, forks, and caches can retain the blobs. | Do not represent this cleanup as history purging. No history rewrite or force-push is proposed. |
| Existing worktree changes | There are substantial staged, unstaged, and untracked changes from prior phases. | Capture status before action; preserve all pre-existing work. The ignore edit stays unstaged; only the three approved index removals may add staged deletions. |
| Duplicate retention/provenance | Identical bytes do not prove that archival names are scientifically redundant. | Retain all local copies at their current paths. This proposal changes tracking only for the two specifically approved duplicates. |

## 6. Recorded Git state at dry-run

At the completed Phase 8B dry-run, the branch was
`anudhritibhattacharjee-png-phase-6-5-backend-cleanup`. The status contained
59 staged, 50 unstaged, and 31 untracked entries (140 total), including
substantial prior work. This count includes the untracked Phase 8A report and
is a recorded dry-run snapshot, not a claim about a later checkout state.

The original staged, unstaged, and untracked changes must be preserved. In a
future approved execution, the three intended index removals are additive
staged deletions; they must not be confused with the pre-existing staged
changes. The `.gitignore` edit must remain unstaged. Do not broadly stage,
commit, push, reset, stash, or rewrite history.

## 7. Verification plan for a separately approved execution

Before any tracking or ignore-file change:

1. Read the Phase 8A audit and this proposal; inspect the current branch,
   staged/unstaged/untracked status, `.gitignore`, and exact candidate paths.
2. Verify that the three candidate files exist and match the recorded size
   and SHA-256 values above. If any differs, stop without making changes.
3. Verify that canonical `phytostress.db` matches its recorded SHA-256,
   remains tracked, passes SQLite `PRAGMA integrity_check`, and has the
   recorded 17 table counts:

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

4. Verify the four original research trees and protected source files have no
   pre-existing modifications. Do not run imports or migrations.
5. Edit `.gitignore` by appending only the two approved rules, with no
   duplicate copies; leave that edit unstaged.
6. If separately authorized, untrack only the three exact paths using
   index-only removal. Do not delete their worktree copies.
7. Verify the three local files and hashes remain unchanged; verify only
   those paths became untracked; verify the canonical DB remains tracked and
   unchanged; verify the two rules appear exactly once.
8. Recompute the scientific-source manifest and compare it with the
   pre-action value. Verify the protected workbook/JSON files and prototype
   hashes against their pre-action values.
9. Inspect status and diff to ensure all prior changes remain, no unapproved
   path was untracked, and the `.gitignore` edit is unstaged. Run
   `git diff --check` and `git diff --cached --check`.
10. Record the exact before/after hashes, file status, database table counts,
    and any discrepancy in the execution report. Stop before any later
    deployment or CORS work.

## 8. Approval boundary

The original Phase 8B dry-run identified the three paths and two ignore rules
above as candidates. This reconstructed proposal is not itself execution
approval. No other path, rule, code change, database operation, source-data
change, deployment action, commit, push, or history rewrite is included.
