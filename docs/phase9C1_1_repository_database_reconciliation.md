# Phase 9C.1.1 — Repository and Database Reconciliation

**Date:** 2026-12-01  
**Scope:** Read-only comparison of the current Copilot worktree, the accessible project directory cited by the Phase 9B reports, their Git states, databases, and remediation artifacts.

## Executive finding

**The discrepancy is explained by two different project directories at different Git commits.** The current Copilot worktree is `C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\anudhritibhattacharjee-png-animated-spoon`, branch `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`, commit `2a7a903d79ce54a9e9cf98963a156d8b1063cc4a`. Its root `phytostress.db` is the pre-remediation database: SHA-256 `6b58bc90...`, TF 5 identifier Q9LZP7, 437-aa sequence, and structure rows 41–45 marked `Computed`.

The Phase 9B reports name `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE` as their project/database path. That directory exists and is a separate, clean Git repository at branch `main`, commit `6d5f125ba74097145ecb32f67d97ee443cf0fc15`. Its root `phytostress.db` is SHA-256 `ea29890c...`, with Q8LFV3, 448 aa, the approved sequence checksum, and structure rows 41–45 marked `Pending Recomputation`. The current checkout’s locally available `origin/main` ref points to that same commit and contains the same corrected DB blob, Phase 9B reports, remediation script/test, backup, and FASTA artifacts.

Therefore, Phase 9B.2 is present in the other project directory and in the available `origin/main` commit; it is absent from the current Copilot worktree because that worktree is two commits behind. The specifically named `phytostress_backup_pre_phase9b_remediation.db` is **not** the corrected database: in the F: project it is an intact pre-remediation backup whose hash and records match the old C: active database.

No existing file, database, or Git state was changed. The only file created for this task is this report.

## 1. Repository identity and Git comparison

| Property | Current Copilot worktree | Phase 9B project directory |
|---|---|---|
| Absolute root | `C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\anudhritibhattacharjee-png-animated-spoon` | `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE` |
| Repository | `anudhritibhattacharjee-png/plant-stress-tf-database` | Same repository |
| Origin URL | `https://github.com/anudhritibhattacharjee-png/plant-stress-tf-database.git` | Same URL |
| Branch | `anudhritibhattacharjee-png-phase-6-5-backend-cleanup` | `main` |
| HEAD | `2a7a903d79ce54a9e9cf98963a156d8b1063cc4a` | `6d5f125ba74097145ecb32f67d97ee443cf0fc15` |
| Working-tree status before this report | 61 staged path entries, 52 unstaged path entries, 106 untracked paths | Clean |

The current checkout’s local `origin/main` ref is also `6d5f125ba74097145ecb32f67d97ee443cf0fc15`; `HEAD..origin/main` contains commits `4704912` and `6d5f125`. The F: repository is at the latter commit. No fetch was performed, so this comparison establishes the state of the available local refs and F: checkout, not whether GitHub has advanced since those refs were last updated.

The F: directory is strongly identified as the project used for the Phase 9B work: both Phase 9B reports name its absolute root/database path, and the directory’s Git commit, database, backup, and remediation artifacts match those reports. This establishes that the current C: and F: project directories differ; it cannot prove which UI/session opened each directory beyond the evidence recorded in the reports.

### Database URL configuration

- **Current C: checkout:** `backend/app/config.py` loads `backend/.env` and resolves relative SQLite paths against `PROJECT_ROOT`. The configured value is a relative SQLite URL for `./phytostress.db`, which resolves to the current repository-root database. No credentials were present in that SQLite URL. The process environment did not override `DATABASE_URL`.
- **F: project:** `backend/app/config.py` loads its `backend/.env`; that file configures `sqlite:///./phytostress.db`. The backend URL remains relative, so a service launched from a different working directory could resolve differently. Separately, the inspected `scripts/remediate_cdf3.py` explicitly builds its default database path from `PROJECT_ROOT/phytostress.db`; this targets the F: root DB regardless of working directory. The Phase 9B report names that same root DB, and its hash/state match the script’s documented postconditions.

## 2. Current Copilot checkout database inventory

All seven `.db` files physically present at the current repository root were inspected with read-only SQLite connections. Each passed `PRAGMA integrity_check`. The recursive current-checkout inventory found no other `.db`, `.sqlite`, or `.sqlite3` database files.

| Current path | Size | Last modified (local) | SHA-256 | TF 5 / identifier / sequence | TF 5 structures | TF 5 interactions |
|---|---:|---|---|---|---|---|
| `phytostress.db` | 786,432 | 2026-10-30 10:49:39 +05:30 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | CDF3 / Q9LZP7 / 437 aa | IDs 41–45, `Computed` | 10 STRING |
| `phytostress_backup_phase4_5records.db` | 335,872 | 2026-10-30 10:49:39 +05:30 | `b22084229163bb374a380c4d10416f6bc763c5d9614333fff45fec8f0c2189f8` | TF 5 is SlDOF22; no sequence | None | None |
| `phytostress_backup_phase5a_63records.db` | 421,888 | 2026-10-30 10:49:39 +05:30 | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | CDF3 / Q9LZP7 / no sequence row | None | None |
| `phytostress_backup_pre_alphafold_import.db` | 462,848 | 2026-10-30 10:49:39 +05:30 | `874b4cb0fbbdf056279deb45e78915868d51985eed32e96033242ed6620227cc` | CDF3 / Q9LZP7 / 437 aa | None | None |
| `phytostress_backup_pre_full_import.db` | 335,872 | 2026-10-30 10:49:39 +05:30 | `784b8246bd7d6ead1f0c8c722986757854dab0a09ce39f755518af4c94b8c6c9` | TF 5 is SlDOF22; no sequence | None | None |
| `phytostress_backup_pre_phase6_api.db` | 786,432 | 2026-10-30 10:49:39 +05:30 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | CDF3 / Q9LZP7 / 437 aa | IDs 41–45, `Computed` | 10 STRING |
| `phytostress_backup_pre_string_import.db` | 499,712 | 2026-10-30 10:49:39 +05:30 | `a6c06b23798dbb1a49fe6fa77237d452d6a5b985f8a6ece91f5bb8a76293377f` | CDF3 / Q9LZP7 / 437 aa | IDs 41–45, `Computed` | None |

The current active database and `phytostress_backup_pre_phase6_api.db` are byte-identical by SHA-256. Neither contains the Phase 9B correction.

## 3. F: project database inventory and corrected state

The F: project contains the corresponding historical database files listed above, plus the Phase 9B pre-remediation backup and three legacy database paths not physically present in the current C: checkout.

| F: project path | Size | Last modified (local) | SHA-256 | TF 5 state |
|---|---:|---|---|---|
| `phytostress.db` | 786,432 | 2026-11-30 11:00:49 +05:30 | `ea29890c159f54ad592dff970817e86a25734c409714f5f63c6bcf2f4b0a771b` | CDF3 / Q8LFV3 / 448 aa; IDs 41–45 `Pending Recomputation`; 10 STRING |
| `phytostress_backup_pre_phase9b_remediation.db` | 786,432 | 2026-10-26 11:02:54 +05:30 | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` | CDF3 / Q9LZP7 / 437 aa; IDs 41–45 `Computed`; 10 STRING |
| `phytostress_backup_pre_fasta_import.db` | 421,888 | — | `38e37bfbe1ffdde090193691c396fec2ef3444c0f8c1e767495b47d35f56f9da` | CDF3 / Q9LZP7; no sequence/structure rows |
| `phytostress_backup_pre_test_import.db` | 335,872 | — | `95210d7fcd4ea7ecab2cfc202a351a9acb56f214b869e3aa0f9ffe188b54e68e` | No TF ID 5 row |
| `scripts/phytostress.db` | 0 | — | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Empty placeholder; not a valid application database |

The other six historical backups have the same hashes and TF 5 state as in the current-checkout table above. The F: active database passed `PRAGMA integrity_check`, has 17 tables, and stores the approved 448-aa sequence. Its normalized sequence SHA-256 is `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`.

The three legacy files above correspond to paths already deleted in the current C: working directory under the prior approved cleanup. They remain in the separate, clean F: repository at commit `6d5f125`; they were not changed during this investigation and must not be copied back as part of recovery.

## 4. Phase 9 documentation and remediation artifact inventory

### Present in the current Copilot checkout

- `docs/phase9A_frontend_api_integration_audit.md`
- `docs/phase9A1_composite_api_runtime_verification.md`
- `docs/phase9A2_cdf3_biological_identity_audit.md` (this checkout’s version identifies the canonical sequence as 448 aa)
- `docs/phase9C1_cdf3_structure_regeneration_preparation.md`
- Root `phytostress.db` and the seven databases listed above

### Missing from the current Copilot checkout, but present in F: and tracked at `origin/main` commit `6d5f125`

- `docs/phase9A2_cdf3_biological_identity_and_provenance_audit.md`
- `docs/phase9A3_cdf3_corrective_action_plan.md`
- `docs/phase9B1_cdf3_remediation_preparation.md`
- `docs/phase9B2_cdf3_database_remediation_report.md`
- `phytostress_backup_pre_phase9b_remediation.db`
- `data/remediation/CDF3_Q8LFV3_proposed.fasta`
- `data/remediation/CDF3_Q8LFV3_colabfold_input.fasta`
- `scripts/remediate_cdf3.py`
- `backend/tests/test_cdf3_remediation.py`

Both FASTA files were present in the F: project and were validated read-only. Each contains 448 amino acids and has normalized sequence SHA-256 `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`. The proposed FASTA has the UniProt Q8LFV3 header; the ColabFold input has header `>CDF3_Q8LFV3`. The reported input is therefore missing from the current worktree, not missing from the accessible project artifacts. Its verified project-relative location is `data/remediation/CDF3_Q8LFV3_colabfold_input.fasta`.

The current checkout’s `origin/main` Git tree has 11 `.db` paths; the three extra legacy paths are the F: files already noted above, and the additional Phase 9B backup is the old pre-remediation snapshot. The current checkout itself has only seven physical root database files.

## 5. CDF3 record comparison

| Database | TF ID 5 identifier | Sequence | Structure IDs 41–45 | Interpretation |
|---|---|---|---|---|
| Current C: `phytostress.db` | Q9LZP7 | 437 aa | `Computed` | Pre-remediation state |
| Current C: `phytostress_backup_pre_phase6_api.db` | Q9LZP7 | 437 aa | `Computed` | Byte-identical to current C active DB |
| F: `phytostress.db` / `origin/main:phytostress.db` | Q8LFV3 | 448 aa | `Pending Recomputation` | Phase 9B.2 remediated candidate |
| F: `phytostress_backup_pre_phase9b_remediation.db` / corresponding `origin/main` blob | Q9LZP7 | 437 aa | `Computed` | Pre-remediation recovery backup |
| Other historical backups | Vary by import stage; see inventory | Q9LZP7 where sequence exists | `Computed` where structures exist | Earlier snapshots; none contains the correction |

Across each active-database version, TF 5 remains CDF3, *Arabidopsis thaliana*. The ten interactions are STRING records in both active DB versions. No evidence indicates that interactions caused the discrepancy.

## 6. Findings against the proposed causes

| Proposed cause | Finding |
|---|---|
| Different project directories | **VERIFIED.** The current checkout is under C:, while the Phase 9B report path exists under F:. Both are repositories for the same GitHub project. |
| Different active database files | **VERIFIED.** C: root database has the old SHA and Q9LZP7; F: root database has the corrected SHA and Q8LFV3. The two files differ. |
| Remediation DB never saved/copied | **NOT SUPPORTED.** The corrected root DB exists on F: and as the `origin/main` database blob; its sequence hash and structure statuses agree with the Phase 9B.2 report. |
| A backup mistaken for active DB | **NOT THE EXPLANATION.** The named Phase 9B backup is demonstrably the pre-remediation database. The corrected database is the separate root `phytostress.db` in F:. |
| Git branch/commit difference | **VERIFIED.** C: HEAD is `2a7a903`, while F: `main` and the local `origin/main` ref are `6d5f125`, two commits ahead. The latter ref contains the Phase 9B reports and corrected root DB; the current branch does not. |
| Missing/untracked remediation artifact | **VERIFIED FOR THIS WORKTREE; NOT MISSING PROJECT-WIDE.** The Phase 9B artifacts and FASTAs are absent from C: but present/tracked at F: `main` and in its Git tree. |
| Incomplete remediation | **NOT SUPPORTED BY AVAILABLE ARTIFACTS.** F: database contents, checksum, integrity, reports, and clean Git state corroborate a completed database remediation. Structure regeneration remains pending, as documented. |

### Documentation qualification

The older Phase 9A.2 provenance report at F: states an expected Q8LFV3 length of 326 aa. Phase 9A.3 explicitly investigates and corrects that unverified claim to 448 aa; Phase 9B.1 and 9B.2, both FASTA files, and both active database checks confirm 448 aa and the approved checksum. Treat the older 326-aa statement as superseded, not as evidence against the remediation.

## 7. Recommended authoritative state

For **Phase 9B.2 remediation evidence**, treat the clean F: project at `main` commit `6d5f125ba74097145ecb32f67d97ee443cf0fc15` and its root database hash `ea29890c159f54ad592dff970817e86a25734c409714f5f63c6bcf2f4b0a771b` as the verified candidate. The same commit and database blob are available through this checkout’s local `origin/main` ref.

Do not treat the pre-remediation backup hash `6b58bc90...` as the corrected database. Do not infer that the C: worktree should be overwritten automatically, and do not assume the local `origin/main` ref is a live GitHub check.

## 8. Safe recovery plan after explicit approval

1. Reconfirm the intended source is F: `main` at the recorded commit and verify its current root DB hash before transfer.
2. Preserve the current C: database unchanged and retain its existing verified recovery copy. Record its hash before any approved operation.
3. Review the commit/file diff and selectively recover only the agreed Phase 9B artifacts. Do not merge or replace the entire working tree, and do not reintroduce the three already-approved deleted database files.
4. If database replacement is separately approved, close processes using SQLite, make a distinct pre-replacement copy, copy the **F: root `phytostress.db`** (not `phytostress_backup_pre_phase9b_remediation.db`) through a temporary destination, verify its SHA-256 before atomic replacement, then verify integrity, all 17 table counts, TF 5 Q8LFV3/448-aa state and structures 41–45 `Pending Recomputation`.
5. Recover the FASTA only to the approved project-relative location `data/remediation/CDF3_Q8LFV3_colabfold_input.fasta` after rechecking the normalized sequence checksum. Do not run remediation/import scripts, migrations, tests, or ColabFold as part of this reconciliation.

No recovery step above was performed.

## 9. Final integrity and Git status

- No existing file or SQLite database was modified, copied, restored, or deleted.
- No remediation/import script, migration, test suite, or backend service was run.
- No Git staging, unstaging, commit, reset, stash, or push operation was performed.
- The F: project remained clean (zero staged, unstaged, or untracked paths).
- Before this report was created, the C: worktree had 61 staged entries, 52 unstaged entries, and 106 untracked paths. This report is the only new file and adds one untracked path; all prior changes remain untouched.
- The C: active DB hash was `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` at inspection; the F: active DB hash was `ea29890c159f54ad592dff970817e86a25734c409714f5f63c6bcf2f4b0a771b`.

**Stop condition:** Reconciliation is complete. Do not restore or replace databases, copy FASTA files, or run Phase 9C work until explicitly approved.
