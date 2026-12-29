# Phase 9C.1.2 — Controlled CDF3 Recovery Manifest

## Scope and safety

This is a read-only reconciliation and recovery proposal. No database or existing project file was copied, edited, or otherwise changed. No imports, migrations, tests, or services were run. The only planned workspace change is this new report.

## 1. Verified project identities

| Project | Repository path | Branch / commit | Git status at inspection |
| --- | --- | --- | --- |
| Current Copilot worktree (destination) | `C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\anudhritibhattacharjee-png-animated-spoon` | `anudhritibhattacharjee-png-phase-6-5-backend-cleanup` / `2a7a903d79ce54a9e9cf98963a156d8b1063cc4a` | 61 staged, 52 unstaged, 107 untracked |
| F: project (candidate source) | `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE` | `main` / `6d5f125ba74097145ecb32f67d97ee443cf0fc15` | Clean |

The F: repository was clean at inspection. The C: worktree contains extensive staged, unstaged, and untracked work; none of it should be overwritten or normalized as part of recovery. The existing C: report `docs/phase9C1_1_repository_database_reconciliation.md` is untracked and must be preserved. The requested manifest path did not exist before this report was created.

## 2. Database inventory and CDF3 state

All three databases below were opened read-only. The C: active database and the F: pre-Phase-9B backup have the same SHA-256 and the same pre-remediation CDF3 values.

| Database path | SHA-256 | TF 5 accession | Sequence | Structure records 41–45 |
| --- | --- | --- | --- | --- |
| C: active: `C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\anudhritibhattacharjee-png-animated-spoon\phytostress.db` | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | Q9LZP7 | 437 aa | `Computed` |
| F: active: `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\phytostress.db` | `ea29890c159f54ad592dff970817e86a25734c409714f5f63c6bcf2f4b0a771b` | Q8LFV3 | 448 aa | `Pending Recomputation` |
| F: named backup: `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\phytostress_backup_pre_phase9b_remediation.db` | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | Q9LZP7 | 437 aa | `Computed` |

Both active databases have 17 application tables and pass SQLite `integrity_check`. Their schemas and Alembic version row match. The F: active database is genuinely remediated: it records TF 5 as CDF3 in *Arabidopsis thaliana* (NCBI taxonomy 3702), identifier Q8LFV3, sequence record 9 with 448 amino acids and molecular weight 49,730.33 Da. The sequence checksum after normalizing FASTA line breaks is the approved `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`.

The database does **not** store `At3g47500` as a separate TF identifier. That locus is declared in the remediation script and supporting reports; the FASTA header itself says `GN=CDF3`. Thus Q8LFV3, CDF3, species, and sequence length are directly verified in the database, while the locus is documented in the source materials rather than independently represented in a database identifier row.

### Record-level comparison

The 17 application tables have matching schemas. Table counts match except `import_audits` (C: 1, F: 2). The complete primary-key row comparison found only:

| Table / record | C: value | F: value |
| --- | --- | --- |
| `tf_identifiers` / ID 7 | Q9LZP7 | Q8LFV3, verified, sourced as “Remediated Phase 9B UniProtKB Q8LFV3” |
| `protein_sequences` / ID 9 | Q9LZP7, 437 aa, F-box FASTA header and sequence | Q8LFV3, 448 aa, CDF3 FASTA header and sequence, MW 49,730.33, remediation provenance |
| `protein_structures` / IDs 41–45 | `Computed`, with original rank/pTM notes | `Pending Recomputation`, each explicitly marked as historical Q9LZP7 data |
| `import_audits` / ID 2 | Absent | Successful Phase 9B remediation audit, source hash equal to the approved sequence hash |

No other rows differed. In particular, protein interaction rows and the literature, stress, target, and pathway association rows are unchanged between the active databases.

The F: database retains ten TF 5 STRING interaction rows (IDs 101–110), including partner identifiers, combined scores, and source paths. It also retains one paper association (DOI `10.1111/pce.12894`), three stress associations (drought, cold, osmotic stress), four target associations (CBF, DREB2A, ZAT10, ZAT12), and two pathway associations (Osmoprotection and Oxidative-stress metabolism). These associations were inspected in F: and are identical in C: by row-level comparison; their biological validity was not re-audited here.

The F: pre-Phase-9B backup is not a corrected database. Its hash exactly matches the current C: active database. The F: active database—not the backup—is the only discovered database containing the Phase 9B.2 state.

## 3. FASTA artifacts

Both files exist in F: under `data/remediation/` and are absent at the corresponding C: destination paths. The files were read and their SHA-256 values were checked against the prior Phase 9B verification:

| Source | Proposed destination | Raw file SHA-256 | Header / sequence verification |
| --- | --- | --- | --- |
| `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\data\remediation\CDF3_Q8LFV3_proposed.fasta` | `data\remediation\CDF3_Q8LFV3_proposed.fasta` | `dc7fd7343f2157aac28840d9ad3444da35d0e8a494c5e9ecdeb1747383f13a97` | Q8LFV3 / CDF3 / *A. thaliana*; 448 aa; normalized sequence SHA-256 `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90` |
| `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\data\remediation\CDF3_Q8LFV3_colabfold_input.fasta` | `data\remediation\CDF3_Q8LFV3_colabfold_input.fasta` | `a65a6c370c40b146001c2a88009ba342e8283148e4460966f33e1a06f9596532` | `>CDF3_Q8LFV3`; 448 aa; same normalized sequence checksum |

These are proposed additions only. They were not recreated or copied.

## 4. File comparison and proposed recovery manifest

The following exact destinations are absent from C: and are proposed for recovery **only after approval**:

| Source in F: | Destination in C: | Evidence / reason |
| --- | --- | --- |
| `docs/phase9A3_cdf3_corrective_action_plan.md` | `docs/phase9A3_cdf3_corrective_action_plan.md` | Supporting decision record; SHA-256 `6290702efa33bbbcc9a7edba15b5bc062c0e3e698862562d8f557e59d1d08fea` |
| `docs/phase9B1_cdf3_remediation_preparation.md` | `docs/phase9B1_cdf3_remediation_preparation.md` | Approved remediation baseline; SHA-256 `ce8c09a1e7ca4e99410c322e1297dc6d7e2fe5ef5cfdf73c74cce2fa94d2176c` |
| `docs/phase9B2_cdf3_database_remediation_report.md` | `docs/phase9B2_cdf3_database_remediation_report.md` | Report of completed remediation; SHA-256 `1e083b1623ed7f95935ad20956555f34d8b0605fcd455c1473bab07491bb6bd5` |
| `data/remediation/CDF3_Q8LFV3_proposed.fasta` | `data/remediation/CDF3_Q8LFV3_proposed.fasta` | Verified 448-aa input; checksum details in §3 |
| `data/remediation/CDF3_Q8LFV3_colabfold_input.fasta` | `data/remediation/CDF3_Q8LFV3_colabfold_input.fasta` | Verified 448-aa prediction input; checksum details in §3 |

No corresponding C: destination existed at inspection. The existing C: `docs/phase9A2_cdf3_biological_identity_audit.md` is a distinct, already-present untracked file and should not be replaced. The older F: provenance report `docs/phase9A2_cdf3_biological_identity_and_provenance_audit.md` is **not proposed**: its earlier 326-aa statement is superseded by later 448-aa findings, and adding it beside the existing C: report risks presenting conflicting history.

The active database is a separate, high-risk recovery item:

| Source | Destination | Recommendation |
| --- | --- | --- |
| `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\phytostress.db` (SHA-256 `ea29890c159f54ad592dff970817e86a25734c409714f5f63c6bcf2f4b0a771b`) | C: root `phytostress.db` (currently SHA-256 `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`) | Consider only in a distinct, explicitly approved database-replacement step after compatibility checks and backup verification. Do not treat it as an ordinary file addition. |

### Not proposed for initial recovery

- `scripts/remediate_cdf3.py` and `backend/tests/test_cdf3_remediation.py` exist in F: but not C:. They are executable/code artifacts, and the C: branch has substantial backend changes. Review their imports, model assumptions, and current database configuration for compatibility before adding or running them. They are not required to preserve the verified post-remediation database state.
- `phytostress_backup_pre_phase9b_remediation.db` is a pre-remediation copy identical to the current C: active database. The C: repository already has a pre-Phase-6 backup with the same hash. Do not use the F: backup as the remediated database or add another duplicate by default.
- Do not copy the F: project wholesale or synchronize unrelated F: files. The source and destination commits differ, and the C: worktree contains extensive user work.

## 5. Verified facts vs. assumptions

**Verified:** The F: project is clean at commit `6d5f125`; its active database is internally consistent and contains the Phase 9B CDF3 sequence/identifier correction plus five structures marked pending recomputation. Its named backup is pre-remediation. The C: active database matches that old backup byte-for-byte. The two FASTAs match the approved sequence checksum. The five proposed documentation/FASTA paths are absent in C:. Associations and all other database rows are unchanged between the two active databases.

**Not assumed:** This comparison does not establish that the F: working directory or database path was the one used by a previous application process. It also does not verify online source availability, revalidate interaction biology, prove that all C: application changes accept the F: database at runtime, or guarantee that document links remain valid after selective recovery.

## 6. Safe recovery and rollback strategy

1. Review and approve the five non-database additions in §4 as a bounded set. Before copying, recheck each destination and hash the source again; do not overwrite any file that has appeared since this inspection.
2. Keep database replacement separate. First review the C: application/database URL configuration and compatibility against the F: database; the matching schema and Alembic version are encouraging but are not a runtime test.
3. If database replacement is approved, stop any process that could write to the database. Create a fresh, separate byte-for-byte backup of the current C: active DB and verify that backup has the current C: hash. Do not rely solely on the F: pre-remediation backup.
4. Transfer the F: active DB to a temporary path on the C: destination volume, verify the `ea29890c...` SHA-256 and SQLite integrity read-only, then replace the active file using a controlled same-volume operation. Retain the pre-replacement backup and verify the active hash and the CDF3 rows immediately afterward.
5. Do not run `remediate_cdf3.py`, imports, migrations, ColabFold, or tests as part of file recovery. Any such action requires a separate scope and approval.

The replacement would preserve F:’s pending status for records 41–45; it would **not** provide new valid structures. The existing PDB paths refer to historical Q9LZP7 predictions and must not be surfaced as valid CDF3 structures before replacement models are generated and validated.

## 7. Risks and unresolved questions

- The C: checkout has substantial staged, unstaged, and untracked changes. A whole-project copy, checkout, reset, or broad synchronization would risk destroying unrelated work and is explicitly out of scope.
- The F: active database schema matches C: at this inspection, but application-level compatibility with the current C: code has not been tested.
- The C: `At3g47500` locus is not a standalone database identifier; confirm whether future database/API requirements need to store it explicitly in a separately approved schema/data phase.
- The F: report/script/test lineage contains older and newer records; use the 448-aa corrective plan and Phase 9B reports rather than the superseded 326-aa report.
- No structure regeneration or protein-identity validation of replacement structures is included in this recovery.

## 8. Required approval and next action

The safest next action is to review this manifest and explicitly approve a bounded recovery set. If approved, recover the five documentation/FASTA artifacts first without overwrites. Review and approve replacement of the C: active database separately, after current-code compatibility and rollback checks. Until then, the current C: database remains authoritative for this worktree, and no existing file or database is to be changed.

## 9. Final state

At the end of the read-only inspection, the F: database was verified as genuinely remediated and its two FASTAs were verified against the approved 448-aa sequence checksum. The C: active database remained at SHA-256 `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`; neither database was modified.

The original C: Git status at inspection was 61 staged, 52 unstaged, and 107 untracked paths. This report is the only file created for this phase, so the expected final status is 61 staged, 52 unstaged, and 108 untracked paths. No existing staged, unstaged, or untracked change was altered.
