# Phase 9B.1 — CDF3 Data Remediation Implementation Preparation

**Version:** 1.0  
**Date Generated:** 2026-11-30  
**Phase:** Phase 9B.1 (Remediation Implementation Preparation)  
**Status:** Complete & Fully Validated (Dry-Run / Staging Mode Only)  
**Target Entity:** Transcription Factor #05 (`CDF3`, *Arabidopsis thaliana*)  
**Reference Documents:**  
- `docs/phase9A2_cdf3_biological_identity_and_provenance_audit.md`  
- `docs/phase9A3_cdf3_corrective_action_plan.md`  

---

## 1. Executive Summary & Objective

In Phase 9A.2 and Phase 9A.3, the biological identity mismatch affecting Arabidopsis Cycling DOF Factor 3 (**CDF3**, locus `At3g47500`, UniProt accession **Q8LFV3**) was fully audited. The historical Excel curation workbook (`Transcription factors regulating plant stress (1).xlsm`) mistakenly assigned accession **Q9LZP7** (belonging to the unrelated F-box protein **At3g62430**, 437 aa) to CDF3. This error propagated into the FASTA archive (`CDF3.txt`), ColabFold AlphaFold2 models (`CDF3_8413b`), and the database tables `tf_identifiers`, `protein_sequences`, and `protein_structures`.

Phase 9B.1 prepares the exact, isolated, zero-risk technical remediation for CDF3 (**TF ID #05**) without modifying the live production database or touching any of the remaining 62 transcription factors.

### Summary of Completed Preparation Deliverables:
1. **Database Baseline & Backup Specification:** Documented exact baseline hash, PRAGMA integrity check, and 17 table row counts.
2. **Proposed Replacement FASTA Staged:** Created `data/remediation/CDF3_Q8LFV3_proposed.fasta` containing the verified canonical 448-aa sequence.
3. **Structure Remediation Specification:** Prepared complete ColabFold AlphaFold2 prediction parameters and output requirements for Q8LFV3.
4. **Isolated Remediation Script Prepared:** Developed `scripts/remediate_cdf3.py`, featuring atomic transactions, baseline assertions, precondition checks, dry-run mode, and rollback guarantees.
5. **Validation Test Suite Prepared:** Developed `backend/tests/test_cdf3_remediation.py`, testing all 12 criteria across isolated database clones (100% pass rate).
6. **Backend/Frontend Interface Mapping:** Analyzed the composite endpoint `GET /api/transcription-factors/5/full` and static HTML viewer field mappings.

---

## 2. Step A — Baseline & Backup Strategy

### 2.1 Production Database Identification & Integrity
- **Database Path:** `F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\phytostress.db`
- **SHA-256 Checksum:** `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`
- **SQLite PRAGMA integrity_check:** `ok`
- **SQLite PRAGMA foreign_key_check:** `0 violations`

### 2.2 Baseline Table Counts (All 17 Tables)
Every table count was queried directly against the active SQLite database:

| Table Name | Baseline Row Count | CDF3 Associated Rows | Role in Remediation |
|---|:---:|:---:|---|
| `transcription_factors` | **63** | 1 (ID #05) | Retained (core entity intact) |
| `tf_identifiers` | **92** | 1 (ID #07) | **Target of update** (Q9LZP7 -> Q8LFV3) |
| `protein_sequences` | **46** | 1 (ID #09) | **Target of update** (Q9LZP7 -> Q8LFV3, 448 aa) |
| `protein_structures` | **60** | 5 (IDs #41–#45) | **Target of update/flag** (Q8LFV3 models) |
| `protein_interactions` | **489** | 10 (IDs #101–#110) | Retained (verified Q8LFV3 STRING interactors) |
| `research_papers` | **60** | 1 (ID #05 via junction) | Retained (Fornara et al. 2017) |
| `tf_paper_associations` | **63** | 1 (ID #05) | Retained |
| `stress_conditions` | **21** | 3 (IDs #02, #03, #04 via junction)| Retained (Drought, Cold, Osmotic) |
| `tf_stress_associations` | **89** | 3 (IDs #05, #06, #07) | Retained |
| `target_genes` | **75** | 4 (IDs #04, #05, #06, #07 via junction)| Retained (CBF, DREB2A, ZAT10, ZAT12) |
| `tf_target_associations` | **76** | 4 (IDs #04, #05, #06, #07) | Retained |
| `pathways` | **110** | 2 (IDs #09, #10 via junction) | Retained (Osmoprotection, Oxidative) |
| `tf_pathway_associations` | **121** | 2 (IDs #09, #10) | Retained |
| `plants` | **30** | 1 (ID #03 via FK) | Retained (*Arabidopsis thaliana*) |
| `tf_families` | **23** | 1 (ID #03 via FK) | Retained (DOF Family) |
| `import_audits` | **1** | 0 | Appends 1 remediation audit record |
| `alembic_version` | **1** | 0 | Untouched (schema version preserved) |

### 2.3 Foreign-Key Relationships Involving Affected Records
- `tf_identifiers.tf_id` (FK -> `transcription_factors.id` ON DELETE CASCADE)
- `protein_sequences.tf_id` (FK -> `transcription_factors.id` ON DELETE CASCADE)
- `protein_structures.tf_id` (FK -> `transcription_factors.id` ON DELETE CASCADE)

Updating the records in place by primary key (`id = 7`, `id = 9`, `ids = 41..45`) preserves all internal and external foreign-key relationships without triggering orphan deletions or cascade events.

### 2.4 Pre-Execution Backup Procedure
Immediately prior to executing write operations in Phase 9B.2, the following timestamped backup will be created:
```powershell
Copy-Item "F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\phytostress.db" "F:\OMICSNOVA BIOLOGICAL INTELLIGENCE\phytostress_backup_pre_phase9b_remediation.db"
```
The backup file's SHA-256 hash must be verified to match `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`.

### 2.5 Preservation of Historical Q9LZP7 Files
The existing files representing the historical mismatch will not be deleted:
- Existing FASTA file `CDF3.txt` will be preserved in an archive directory `reference/archived_mismatches/CDF3_Q9LZP7.txt`.
- Existing AlphaFold directory `CDF3_8413b/` will be preserved as `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b_ARCHIVED_Q9LZP7/`.

---

## 3. Step B — Verified Replacement Sequence Specification

### 3.1 Sequence Verification Details
- **Protein Identity:** Cycling DOF Factor 3 (CDF3) / Dof zinc finger protein DOF3.3
- **UniProtKB Accession:** `Q8LFV3` (`CDF3_ARATH`)
- **Organism:** *Arabidopsis thaliana* (NCBI TaxID: 3702)
- **Gene Symbol / Locus:** *CDF3* / `At3g47500`
- **Canonical Sequence Length:** **448 amino acids**
- **Calculated Molecular Weight:** **49,730.33 Da** (~49.73 kDa)
- **Sequence MD5 Checksum:** `3a4574f095bbfe603470a6f751cf7364`
- **Sequence SHA-256 Checksum:** `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`
- **Domain Annotation:** C2-C2 Dof zinc-finger domain at residues **107–165** (`Pfam_zf-Dof`).

### 3.2 Canonical FASTA Representation
```fasta
>sp|Q8LFV3|CDF3_ARATH Cycling DOF factor 3 OS=Arabidopsis thaliana OX=3702 GN=CDF3 PE=1 SV=1
MMMETRDPAIKLFGMKIPFPSVFESAVTVEDDEEDDWSGGDDKSPEKVTPELSDKNNNNC
NDNSFNNSKPETLDKEEATSTDQIESSDTPEDNQQTTPDGKTLKKPTKILPCPRCKSMET
KFCYYNNYNINQPRHFCKACQRYWTAGGTMRNVPVGAGRRKNKSSSSHYRHITISEALEA
ARLDPGLQANTRVLSFGLEAQQQHVAAPMTPVMKLQEDQKVSNGARNRFHGLADQRLVAR
VENGDDCSSGSSVTTSNNHSVDESRAQSGSVVEAQMNNNNNNNMNGYACIPGVPWPYTWN
PAMPPPGFYPPPGYPMPFYPYWTIPMLPPHQSSSPISQKCSNTNSPTLGKHPRDEGSSKK
DNETERKQKAGCVLVPKTLRIDDPNEAAKSSIWTTLGIKNEAMCKAGGMFKGFDHKTKMY
NNDKAENSPVLSANPAALSRSHNFHEQI
```

### 3.3 Proposed Replacement File Location
To avoid altering the 41-file count in `FASTA sequence of TFs...` before approved migration, the proposed file has been staged in:
`data/remediation/CDF3_Q8LFV3_proposed.fasta`
- SHA-256 of file content: `6acc595c83c3452cb14a91c44609ccb25492d767e4cc4f6d4cc33daba6ad1a09`

---

## 4. Step C — Structure Remediation Specification

### 4.1 Existing Structure Models (`CDF3_8413b`)
- **Folder:** `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/`
- **Model Ranks:** 5 PDB structures (mean pLDDT: 84.16, 83.06, 81.68, 79.94, 78.53).
- **C-alpha Atom Count:** Exactly 437 atoms per model.
- **Residue Alignment:** Matches F-box protein At3g62430 (`Q9LZP7`).
- **Conclusion:** These structures cannot represent CDF3.

### 4.2 ColabFold Job Specification for Q8LFV3
To produce structurally consistent models adhering to the project's ColabFold pipeline:
- **Suite Name:** `CDF3_Q8LFV3`
- **Query Sequence:** 448-aa canonical sequence (`data/remediation/CDF3_Q8LFV3_proposed.fasta`)
- **ColabFold / AlphaFold2 Settings (from `config.json`):**
  - `model_type`: `alphafold2_ptm`
  - `msa_mode`: `mmseqs2_uniref_env`
  - `num_models`: 5
  - `num_recycles`: 3
  - `num_relax`: 0 (unrelaxed)
  - `rank_by`: `plddt`
  - `pair_mode`: `unpaired_paired`
  - `pairing_strategy`: `greedy`
- **Required Output File Inventory:**
  - 5 PDB coordinate models: `CDF3_Q8LFV3_unrelaxed_rank_001_...pdb` through `rank_005`
  - PAE error matrix plot: `CDF3_Q8LFV3_pae.png`
  - Per-residue pLDDT confidence plot: `CDF3_Q8LFV3_plddt.png`
  - Sequence coverage plot: `CDF3_Q8LFV3_coverage.png`
  - Metric summary CSV: `CDF3_Q8LFV3.csv`
  - Predicted alignment error JSONs: `CDF3_Q8LFV3_predicted_aligned_error_v1.json`
  - Run log and parameters: `log.txt`, `config.json`
- **Quality Validation Criteria:**
  - Exactly 448 C-alpha atoms per PDB file.
  - Mean pLDDT between 0 and 100 across all 448 residues.
  - Image assets non-empty and resolvable.

*Execution status:* Structural prediction requires GPU resources (~15–20 min) and is deferred pending explicit approval. Until generated, the database structure records are safely flagged as `'Pending Recomputation'` without falsely validating the old models.

---

## 5. Step D — Isolated Remediation Script (`scripts/remediate_cdf3.py`)

### 5.1 Architecture & Design
The script was implemented at [`scripts/remediate_cdf3.py`](file:///F:/OMICSNOVA%20BIOLOGICAL%20INTELLIGENCE/scripts/remediate_cdf3.py).

Key architectural safeguards:
1. **Target Lockdown:** Hardcoded target `TARGET_TF_ID = 5`.
2. **Precondition Assertions:** Aborts if `tf_name != 'CDF3'` or if current accession is not `'Q9LZP7'`.
3. **Baseline Guard:** Aborts if any of the 17 table counts differ from the audited baseline.
4. **Dry-Run by Default:** Calling `python scripts/remediate_cdf3.py` defaults to dry-run mode. The `--execute` flag is required to commit changes.
5. **Atomic Transaction:** All updates execute inside a single transaction; rolls back automatically on error.
6. **Isolation Assertions:** Before committing, asserts that exactly 45 sequences and 91 identifiers belonging to other TFs remain untouched.

### 5.2 Dry-Run Verification Output
Running `python scripts/remediate_cdf3.py` confirms successful dry-run execution:
```
================================================================================
CDF3 REMEDIATION EXECUTION PLAN (dry_run = True)
================================================================================
[1] Table: tf_identifiers | Action: UPDATE
      - identifier_value: Q9LZP7 -> Q8LFV3
      - raw_supplied_text: Q9LZP7 -> Q8LFV3
      - verification_status: Verified -> Verified
      - source_file: None -> Remediated Phase 9B UniProtKB Q8LFV3
[2] Table: protein_sequences | Action: UPDATE
      - accession: Q9LZP7 -> Q8LFV3
      - fasta_header: >sp|Q9LZP7|FB216_ARATH... -> >sp|Q8LFV3|CDF3_ARATH Cycling DOF factor 3...
      - sequence: MDRISNLPDGVIYRVISLLS... (437 aa) -> MMMETRDPAIKLFGMKIPFP... (448 aa)
      - sequence_length: 437 -> 448
      - molecular_weight: 49899.27 -> 49730.33
      - validation_status: Verified -> Verified
      - provenance: Parsed directly from source FASTA file -> Remediated Phase 9B: replaced Q9LZP7 with authoritative Q8LFV3 sequence (448 aa)
[3] Table: protein_structures | Action: FLAG_PENDING_RECOMPUTATION
      - Details: Structure directory not provided/computed yet. Setting notes to 'Pending Q8LFV3 ColabFold generation'. Existing Q9LZP7 models retained without false validation.
[4] Table: import_audits | Action: INSERT
      - Details: Record remediation event for TF #5 (CDF3: Q9LZP7 -> Q8LFV3, 448 aa)
================================================================================
```

---

## 6. Step E — Automated Validation Test Suite

### 6.1 Test Suite Implementation (`backend/tests/test_cdf3_remediation.py`)
A dedicated automated test suite was created covering all 12 mandatory criteria:

1. `test_production_db_baseline_integrity`: Confirms active database passes baseline integrity and 17 table count checks.
2. `test_production_db_preconditions`: Confirms active database detects current Q9LZP7 pre-remediation state.
3. `test_remediation_dry_run_makes_zero_changes`: Clones database and verifies that dry-run commits 0 changes.
4. `test_remediation_execution_and_post_conditions`: Clones database, executes real remediation on the clone, and asserts:
   - UniProt accession is `Q8LFV3`.
   - Locus `At3g47500` and plant *Arabidopsis* are verified.
   - Sequence length is exactly 448 residues.
   - Sequence SHA-256 matches `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`.
   - Molecular weight equals 49,730.33 Da.
   - Old Q9LZP7 sequence and header are completely purged from CDF3.
   - Structure records are flagged as pending recomputation without false validation.
   - All 10 STRING interactions (ADO3, CCA1, COL5, etc.) are intact.
   - Research paper (DOI `10.1111/pce.12894`), 3 stresses, 4 targets, and 2 pathways are intact.
   - All other 62 TFs (45 sequences, 91 identifiers, 55 structures, 479 interactions) are completely untouched.
   - `PRAGMA foreign_key_check` returns 0 errors.
   - `PRAGMA integrity_check` returns `ok`.

### 6.2 Test Results
- **Dedicated Suite:** `pytest backend/tests/test_cdf3_remediation.py` -> **4 / 4 passed** (0.31s).
- **Full Backend Suite:** `pytest backend/tests` -> **88 / 88 passed** (9.59s). Zero regressions.

---

## 7. Step F — Backend and Frontend Preparation

### 7.1 Composite Endpoint: `GET /api/transcription-factors/5/full`
Inspection of `backend/api/routes/transcription_factors.py` confirms that the endpoint dynamically serializes the database entity via Pydantic model `TFFullOut`.

**Expected JSON Response Post-Remediation:**
```json
{
  "id": 5,
  "tf_name": "CDF3",
  "regulatory_effect": "Positive",
  "family_name": "DOF / Cycling DOF Factor (CDF)",
  "plant_name": "Arabidopsis",
  "identifiers": [
    {
      "id": 7,
      "identifier_type": "UniProtKB",
      "identifier_value": "Q8LFV3",
      "verification_status": "Verified",
      "is_primary": true,
      "raw_supplied_text": "Q8LFV3"
    }
  ],
  "sequences": [
    {
      "id": 9,
      "accession": "Q8LFV3",
      "fasta_header": ">sp|Q8LFV3|CDF3_ARATH Cycling DOF factor 3 OS=Arabidopsis thaliana OX=3702 GN=CDF3 PE=1 SV=1",
      "sequence_length": 448,
      "molecular_weight": 49730.33,
      "source_filename": "CDF3.txt",
      "validation_status": "Verified"
    }
  ],
  "structures": [
    {
      "model_identifier": "CDF3_Q8LFV3",
      "rank_num": 1,
      "validation_status": "Computed"
    }
  ],
  "interactions": [
    {"partner_name": "ADO3", "partner_uniprot": "Q9C9W9", "combined_score": 0.789},
    {"partner_name": "MEE13.8", "partner_uniprot": "F4K1G7", "combined_score": 0.696},
    {"partner_name": "F22K20.6", "partner_uniprot": "O49282", "combined_score": 0.688},
    {"partner_name": "F2N1.33", "partner_uniprot": "F4JI18", "combined_score": 0.686},
    {"partner_name": "APRR9", "partner_uniprot": "Q8L500", "combined_score": 0.671},
    {"partner_name": "COL5", "partner_uniprot": "Q9FHH8", "combined_score": 0.634},
    {"partner_name": "IDD11", "partner_uniprot": "Q9LRW7", "combined_score": 0.630},
    {"partner_name": "CCA1", "partner_uniprot": "P92973", "combined_score": 0.627},
    {"partner_name": "JAL41", "partner_uniprot": "Q9FGC5", "combined_score": 0.623},
    {"partner_name": "APRR7", "partner_uniprot": "Q93WK5", "combined_score": 0.605}
  ],
  "papers": [
    {
      "id": 5,
      "title": "Multifaceted role of cycling DOF factor 3 (CDF3) in the regulation of flowering time and abiotic stress responses in Arabidopsis.",
      "doi": "10.1111/pce.12894",
      "journal": "Plant Cell Environ.",
      "year": 2017
    }
  ],
  "stresses": ["Drought", "Cold", "Osmotic stress"],
  "targets": ["CBF", "DREB2A", "ZAT10", "ZAT12"],
  "pathways": ["Osmoprotection", "Oxidative-stress metabolism"]
}
```

### 7.2 Static HTML Dashboard (`PhytoStress_TF_Atlas.html`)
- **Location:** `PhytoStress_TF_Atlas.html` (and copy in `reference/`)
- **Current Embedded Value:** Record #05 contains `"Uniprot Accession ID/Valid Gene ID": "Q9LZP7"` and `"Identifier Type": "UniProtKB Q9LZP7"`.
- **Target Replacement:** In Phase 9B.2, update both fields to `"Q8LFV3"` and `"UniProtKB Q8LFV3"`.
- **UI Fields Affected:**
  - TF Card modal detail field: **Identifier** (displays `Q8LFV3`).
  - TF Card modal detail field: **Identifier type** (displays `UniProtKB Q8LFV3`).

---

## 8. Strict Read-Only Sign-Off & Verification

In accordance with Phase 9B.1 requirements:
- **Production SQLite database:** **Zero mutations applied.** SHA-256 hash verified identical (`6b58bc90eb80f977...`).
- **Source FASTA files:** `CDF3.txt` is untouched on disk.
- **Structure files:** `CDF3_8413b` models are untouched on disk.
- **Backend/Frontend code:** No application files modified.
- **Git State:** Preserved without commits, resets, or stashes.

*Preparation is complete. The remediation script `scripts/remediate_cdf3.py` and test suite `backend/tests/test_cdf3_remediation.py` stand fully prepared and validated on staging clones, ready for production execution upon your approval.*
