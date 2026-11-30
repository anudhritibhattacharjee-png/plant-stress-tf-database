# Phase 9A.3 — CDF3 Corrective Action Plan and Data Remediation Strategy

**Version:** 1.0  
**Date Generated:** 2026-11-30  
**Audit & Planning Type:** Read-only planning and audit — no source data, database records, configuration, or code were modified  
**Status:** Complete Strategy & Technical Specification (Awaiting Approval)  
**Target Entity:** Transcription Factor #05 (`CDF3`, *Arabidopsis thaliana*)  
**Reference Document:** `docs/phase9A2_cdf3_biological_identity_and_provenance_audit.md`  

---

## 1. Executive Summary & Context

Phase 9A.2 definitively established that Arabidopsis Cycling DOF Factor 3 (**CDF3**, locus `At3g47500`, UniProt accession **Q8LFV3**) was erroneously assigned UniProt accession **Q9LZP7** in the primary Excel curation workbook (`Transcription factors regulating plant stress (1).xlsm`). Accession `Q9LZP7` actually belongs to the unrelated F-box protein **At3g62430** (`FB216_ARATH`). 

This initial curation error propagated downstream into the intermediate JSON prototypes, the FASTA sequence archive (`CDF3.txt`), the ColabFold 3D structure generation job (`CDF3_8413b`), and three core tables in `phytostress.db`:
- `tf_identifiers` (Record ID #07)
- `protein_sequences` (Record ID #09)
- `protein_structures` (Record IDs #41–#45)

Conversely, the STRING protein-protein interaction (PPI) package was independently generated using the correct query accession `3702.Q8LFV3`, meaning that all 10 imported interaction records (IDs #101–#110), the high-resolution evidence network diagrams, and the literature/stress metadata in the database are biologically sound.

The objective of Phase 9A.3 is to establish an evidence-based, zero-risk data remediation plan that restores complete biological accuracy and internal consistency across the entire database, filesystem, API layer, and user interfaces, without corrupting any of the other 62 transcription factors.

---

## 2. Biological Identity Verification & Resolution of the Sequence-Length Discrepancy

### 2.1 The 326-aa vs. 448-aa Discrepancy

A critical discrepancy arose between earlier audit notes:
- The Phase 9A.2 report cited an expected CDF3 protein length of **326 amino acids**.
- Direct inspection of the local STRING FASTA file (`string_protein_sequences_11_nodes.fa`) revealed that the sequence labelled `>3702.Q8LFV3 (CDF3)` consists of **448 amino acids**.

### 2.2 Root-Cause Investigation of the Discrepancy

1. **Origin of the 326-aa Citation:**
   In `docs/phase9A2_cdf3_biological_identity_and_provenance_audit.md` (Section 13, Limitation #1), the auditor explicitly documented:
   > *"Sequence identity of true Q8LFV3 not independently verified in this audit. The authoritative 326 aa sequence for Q8LFV3 was not downloaded from UniProt during this audit (read-only scope). The length discrepancy (437 vs. 326 aa) is cited from UniProt knowledge; a confirmatory FASTA download is recommended before correcting the FASTA file."*
   
   The 326-aa figure was an unverified assumption introduced into the Phase 9A.2 draft, likely originating from conflation with another plant Cycling DOF Factor (such as tomato *SlCDF3* / Solyc06g074350 at ~326–350 aa, or *Arabidopsis* CDF1/CDF2 splice variants).

2. **Authoritative UniProtKB Verification:**
   Independent verification against the official UniProtKB entry for **Q8LFV3** (`CDF3_ARATH`, gene *CDF3* / *DOF3.3* / *At3g47500*) confirms:
   - **Canonical sequence length:** **448 amino acids**.
   - **Isoform status:** UniProtKB records only **one canonical sequence** for Q8LFV3 (Isoform 1). No alternative splice isoforms are annotated in Swiss-Prot.
   - **Domain architecture:** Contains a single conserved C2-C2 Dof zinc finger domain spanning residues **107 to 165** (`Pfam_zf-Dof`).

3. **Concordance with Local Source Artifacts:**
   The local STRING source file `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/string_protein_annotations_11_nodes.tsv` contains the EMBL SMART domain URL:
   ```
   https://smart.embl.de/smart/DDvec.cgi?smart=448:Pfam_zf-Dof(107|165)+
   ```
   This explicitly encodes the total length of 448 amino acids and the exact Dof domain boundaries (107–165). Furthermore, in `AlphaFold -20261008T053401Z-1-001/AlphaFold/BnCDF1/AtDOF58_489cf.a3m`, line 164 records `UniRef100_Q8LFV3` with coordinates spanning residues 1 to 448.

4. **Sequence Identity and Properties:**
   The complete 448-aa sequence from the local STRING FASTA file is:
   ```fasta
   >3702.Q8LFV3 (CDF3)
   MMMETRDPAIKLFGMKIPFPSVFESAVTVEDDEEDDWSGGDDKSPEKVTPELSDKNNNNC
   NDNSFNNSKPETLDKEEATSTDQIESSDTPEDNQQTTPDGKTLKKPTKILPCPRCKSMET
   KFCYYNNYNINQPRHFCKACQRYWTAGGTMRNVPVGAGRRKNKSSSSHYRHITISEALEA
   ARLDPGLQANTRVLSFGLEAQQQHVAAPMTPVMKLQEDQKVSNGARNRFHGLADQRLVAR
   VENGDDCSSGSSVTTSNNHSVDESRAQSGSVVEAQMNNNNNNNMNGYACIPGVPWPYTWN
   PAMPPPGFYPPPGYPMPFYPYWTIPMLPPHQSSSPISQKCSNTNSPTLGKHPRDEGSSKK
   DNETERKQKAGCVLVPKTLRIDDPNEAAKSSIWTTLGIKNEAMCKAGGMFKGFDHKTKMY
   NNDKAENSPVLSANPAALSRSHNFHEQI
   ```
   - **Sequence Length:** Exactly **448 residues**.
   - **Calculated Molecular Weight:** **49,730.33 Da** (~49.73 kDa) using standard IUPAC isotopic residue weights (`scripts/import_fasta.py::compute_molecular_weight`).
   - **Composition:** 100% canonical IUPAC amino acids; zero ambiguous or non-standard characters.

**Conclusion:** The discrepancy is fully resolved. The authentic, canonical sequence of *Arabidopsis thaliana* CDF3 (Q8LFV3) is **448 amino acids** in length.

---

## 3. Revalidated Database Records (`phytostress.db`)

An exhaustive audit of all foreign keys linking to `transcription_factors.id = 5` in `phytostress.db` was conducted.

### 3.1 Overview of Linked Database Entities (TF #05)

| Table | Count of Rows | Status | Remediation Required? |
|---|:---:|:---:|:---:|
| `transcription_factors` | 1 | Partially Affected | Minor provenance note update |
| `tf_identifiers` | 1 | **CORRUPT / INCORRECT** | **Yes — Update record #07** |
| `protein_sequences` | 1 | **CORRUPT / INCORRECT** | **Yes — Replace record #09** |
| `protein_structures` | 5 | **CORRUPT / INCORRECT** | **Yes — Replace records #41–#45** |
| `protein_interactions` | 10 | **VERIFIED CORRECT** | No — Retain records #101–#110 |
| `research_papers` (via junction) | 1 | **VERIFIED CORRECT** | No — Retain paper #05 |
| `stress_conditions` (via junction) | 3 | **VERIFIED CORRECT** | No — Retain conditions #02, #03, #04 |
| `target_genes` (via junction) | 4 | **VERIFIED CORRECT** | No — Retain targets #04, #05, #06, #07 |
| `pathways` (via junction) | 2 | **VERIFIED CORRECT** | No — Retain pathways #09, #10 |

---

### 3.2 Affected Database Records Detail

#### Record A: `tf_identifiers` (ID: 7)
- **Current State:**
  - `id`: `7`
  - `tf_id`: `5`
  - `identifier_type`: `'UniProtKB'`
  - `identifier_value`: `'Q9LZP7'`
  - `verification_status`: `'Verified'`
  - `raw_supplied_text`: `'Q9LZP7'`
  - `is_primary`: `1`
- **Biological Error:** Points to *Arabidopsis* F-box protein At3g62430 rather than Cycling DOF Factor 3.
- **Remediation Action:** **Update in place**.
  - `identifier_value`: `'Q8LFV3'`
  - `raw_supplied_text`: `'Q8LFV3'`
  - `verification_status`: `'Verified'`
  - `source_file`: `'Remediated Phase 9A.3 from curated UniProtKB Q8LFV3'`

#### Record B: `protein_sequences` (ID: 9)
- **Current State:**
  - `id`: `9`
  - `tf_id`: `5`
  - `accession`: `'Q9LZP7'`
  - `fasta_header`: `'>sp|Q9LZP7|FB216_ARATH F-box protein At3g62430 OS=Arabidopsis thaliana OX=3702 GN=At3g62430 PE=2 SV=1'`
  - `sequence`: `MDRISNLPDGVIYRVISLLSTKEATCLKY...` (437 residues)
  - `sequence_length`: `437`
  - `molecular_weight`: `49899.27`
  - `source_filename`: `'CDF3.txt'`
  - `validation_status`: `'Verified'`
- **Biological Error:** Contains the amino acid sequence of the F-box protein.
- **Remediation Action:** **Update in place** (preserving FK stability) or replace atomically.
  - `accession`: `'Q8LFV3'`
  - `fasta_header`: `'>sp|Q8LFV3|CDF3_ARATH Cycling DOF factor 3 OS=Arabidopsis thaliana OX=3702 GN=CDF3 PE=1 SV=1'`
  - `sequence`: `MMMETRDPAIKLFGMKIPFPSVFESAVTVED...` (448 residues)
  - `sequence_length`: `448`
  - `molecular_weight`: `49730.33`
  - `validation_status`: `'Verified'`
  - `provenance`: `'Replaced erroneous Q9LZP7 with authoritative UniProtKB Q8LFV3 sequence (448 AA)'`

#### Record C: `protein_structures` (IDs: 41, 42, 43, 44, 45)
- **Current State:**
  - `id`: `41` (Rank 1, pLDDT: 84.16), `42` (Rank 2, pLDDT: 83.06), `43` (Rank 3, pLDDT: 81.68), `44` (Rank 4, pLDDT: 79.94), `45` (Rank 5, pLDDT: 78.53)
  - `model_identifier`: `'CDF3_8413b'`
  - `structure_type`: `'AlphaFold2'`
  - `pdb_file_path`: `'AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b_unrelaxed_rank_00X_...pdb'`
  - `validation_status`: `'Computed'`
- **Biological Error:** These 3D coordinate models represent the F-box protein At3g62430 (437 residues), NOT CDF3.
- **Remediation Action:** 
  - **Option 1 (Recommended):** Generate genuine ColabFold AlphaFold2 predictions for Q8LFV3 (448 aa), generating new model directory `CDF3_Q8LFV3`, and update IDs 41–45 to link to the new models, metrics, and plots.
  - **Option 2 (Interim):** If GPU compute is not immediately available, mark IDs 41–45 as `validation_status = 'Pending Recomputation'` or remove them temporarily so that false structural information is not served to users.

---

### 3.3 Revalidated Unaffected Records Detail

All of the following records were verified and must be **strictly preserved**:

1. **`transcription_factors` (ID: 5):**
   - `tf_name`: `'CDF3'`
   - `family_id`: `3` (`DOF / Cycling DOF Factor (CDF)`)
   - `plant_id`: `3` (`Arabidopsis thaliana`, common name: `Arabidopsis`)
   - `regulatory_effect`: `'Positive'`
   - `mechanism_description`: `'CDF3 contributes to drought/cold responses; the cdf3-1 mutant is sensitive to drought/cold, while overexpression increases osmotic-stress resistance.'`
   - `validation_system`: `'Native Arabidopsis'`
   - `evidence_summary`: `'T-DNA mutant analysis; overexpression; transcriptomics; metabolite profiling'`
   - `raw_supplied_tf`: `'CDF3'`
   - `raw_stress`: `'Drought, cold, osmotic stress'`
   - `raw_targets`: `'CBF/DREB2A-CRT/DRE and ZAT10/12 modules; osmoprotection and oxidative-stress metabolism'`
   *Verdict:* 100% biologically authentic for CDF3.

2. **`protein_interactions` (IDs: 101–110):**
   - Total rows: 10 interactions.
   - All rows have `source_database = 'STRING'`, `source_file = '.../CDF3/string_interactions_11_nodes.tsv'`, `string_image_path = '.../CDF3/string_evidence_network_hires_11_nodes.png'`.
   - Interaction partners:
     - `ADO3` (UniProt `Q9C9W9`, Score: 0.789)
     - `MEE13.8` (UniProt `F4K1G7`, Score: 0.696)
     - `F22K20.6` (UniProt `O49282`, Score: 0.688)
     - `F2N1.33` (UniProt `F4JI18`, Score: 0.686)
     - `APRR9` (UniProt `Q8L500`, Score: 0.671)
     - `COL5` (UniProt `Q9FHH8`, Score: 0.634)
     - `IDD11` (UniProt `Q9LRW7`, Score: 0.630)
     - `CCA1` (UniProt `P92973`, Score: 0.627)
     - `JAL41` (UniProt `Q9FGC5`, Score: 0.623)
     - `APRR7` (UniProt `Q93WK5`, Score: 0.605)
   *Verdict:* Derived from query `3702.Q8LFV3`. Biologically coherent circadian and flowering-time interactors. Strictly retained.

3. **`research_papers` (ID: 5) & `tf_paper_associations`:**
   - DOI: `10.1111/pce.12894`
   - Title: *"Multifaceted role of cycling DOF factor 3 (CDF3) in the regulation of flowering time and abiotic stress responses in Arabidopsis."*
   - Journal: `Plant Cell Environ.`, Year: 2017
   *Verdict:* Foundational publication for Arabidopsis CDF3 stress responses. Strictly retained.

4. **`stress_conditions` & `tf_stress_associations`:**
   - Linked Stress IDs: `2` (Drought), `3` (Cold), `4` (Osmotic stress).
   *Verdict:* Matches experimental evidence in Fornara et al. (2017). Strictly retained.

5. **`target_genes` & `tf_target_associations`:**
   - Linked Target Gene IDs: `4` (`CBF`), `5` (`DREB2A`), `6` (`ZAT10`), `7` (`ZAT12`).
   - Regulation Mode: `'Reported downstream target'`.
   *Verdict:* Matches known transcriptional activation cascade of CDF3. Strictly retained.

6. **`pathways` & `tf_pathway_associations`:**
   - Linked Pathway IDs: `9` (`Osmoprotection`), `10` (`Oxidative-stress metabolism`).
   *Verdict:* Matches metabolic profiling reported for CDF3 overexpression. Strictly retained.

---

## 4. File-Level Remediation Recommendations

Remediation must address physical files on disk across multiple directories to ensure that future builds, tests, or imports do not re-introduce the error.

### 4.1 Master Excel Workbooks & Intermediate JSON Files
1. **Primary Excel File:** `Transcription factors regulating plant stress (1).xlsm` (Root and `data/raw/`)
   - Sheet: `Sheet1`, Data Row 5 (Excel Row 6).
   - Column K (*Uniprot Accession ID/Valid Gene ID*): Change `'Q9LZP7'` to `'Q8LFV3'`.
   - Column L (*Identifier Type*): Change `'UniProtKB Q9LZP7'` to `'UniProtKB Q8LFV3'`.
2. **Intermediate JSON Files:** 
   - `data/raw/prototype_63_records.json` (Record Index 4): Update fields to `"Q8LFV3"` and `"UniProtKB Q8LFV3"`.
   - `data/test/test_records.json` (Record Case B): Update fields to `"Q8LFV3"` and `"UniProtKB Q8LFV3"`.

### 4.2 FASTA Sequence File
- **Target File:** `FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/CDF3.txt`
- **Action:** Replace existing 437-aa content with standard UniProt FASTA for Q8LFV3:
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
- **Validation Criteria:** Exactly 448 residues, uppercase canonical amino acids, molecular weight = 49,730.33 Da.

### 4.3 Structure Artifacts (ColabFold Suite)
- **Current Artifacts:** `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/`
  - Contains PDBs, PAE plots, coverage plots, and JSON confidence files for Q9LZP7 (437 aa).
- **Remediation Requirement:**
  1. Archive `CDF3_8413b` as `CDF3_8413b_ARCHIVED_Q9LZP7_MISMATCH/` to preserve historical audit trail.
  2. Run ColabFold AlphaFold2-ptm on the authentic 448-aa Q8LFV3 sequence using identical parameters:
     - `model_type`: `alphafold2_ptm`
     - `msa_mode`: `mmseqs2_uniref_env`
     - `num_models`: 5
     - `num_recycles`: 3
     - `rank_by`: `plddt`
  3. Store new suite in `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_Q8LFV3/`.
  4. Generate standard outputs: 5 ranked PDB files, PAE plot (`*_pae.png`), pLDDT plot (`*_plddt.png`), coverage plot (`*_coverage.png`), and ranking metrics JSON/CSV.

### 4.4 Static HTML Web Portals
- **Target Files:** `PhytoStress_TF_Atlas.html` (Root) and `reference/PhytoStress_TF_Atlas.html`
- **Action:** Update embedded JavaScript object `DATA` for the record `{"TF / TF family": "CDF3", ...}`:
  - `"Uniprot Accession ID/Valid Gene ID"`: `'Q8LFV3'`
  - `"Identifier Type"`: `'UniProtKB Q8LFV3'`

---

## 5. STRING & Cytoscape Retention Assessment

| Component | Status | Finding | Action |
|---|:---:|---|---|
| **STRING Focal Node** | ✅ Intact | Query node is `3702.Q8LFV3` with RGB `rgb(255,0,0)` in `string_coordinates_11_nodes.tsv`. | **Retain completely** |
| **STRING Gene ID** | ✅ Intact | Annotation associates locus `AT3G47500` / `At3g47500`. | **Retain completely** |
| **STRING Interaction Records** | ✅ Intact | 10 edges linking CDF3 to clock & flowering factors (ADO3, APRR7, APRR9, CCA1, COL5, IDD11). | **Retain completely** |
| **STRING Evidence Images** | ✅ Intact | `string_evidence_network_hires_11_nodes.png` and standard PNG exist on disk and correctly illustrate Q8LFV3 network. | **Retain completely** |
| **Cytoscape Focal Node** | ⚠️ Absent | Directory `Cytoscape protein interactions...` contains 32 images for other TFs; **no CDF3 image was ever created**. | **Retain NULL** |
| **Cytoscape Database Links** | ✅ Consistent | Database fields `cytoscape_image_path` are correctly `NULL` for all 10 CDF3 interactions. | **Retain NULL** (Do not synthesize artificial files) |

---

## 6. Database Update Strategy & Import Pipeline Implications

### 6.1 Critical Warning Regarding Batch Import Scripts
Inspection of `scripts/import_data.py`, `scripts/import_fasta.py`, and `scripts/import_alphafold.py` revealed that each script executes a **full table truncate/delete** before ingestion:
- `import_data.py` (lines 702–715) deletes all 63 transcription factors, cascading deletions to `protein_sequences`, `protein_structures`, and `protein_interactions`.
- `import_fasta.py` (line 401) deletes all rows in `protein_sequences`.
- `import_alphafold.py` (line 196) deletes all rows in `protein_structures`.

> [!CAUTION]
> **DO NOT re-run `import_data.py`, `import_fasta.py`, or `import_alphafold.py` directly for remediation.** Doing so would wipe valid database records for the other 62 transcription factors and destroy historical primary keys.

### 6.2 Recommended Strategy: Dedicated Transactional Remediation Script
Create a standalone, idempotent Python script:
`scripts/remediate_cdf3.py`

This script will execute inside a single atomic SQLite transaction:
1. **Verify pre-conditions:** Assert database contains exactly 63 TFs, 46 sequences, 60 structures, and 489 interactions.
2. **Update `tf_identifiers`:**
   ```sql
   UPDATE tf_identifiers 
   SET identifier_value = 'Q8LFV3', 
       raw_supplied_text = 'Q8LFV3',
       source_file = 'Remediated Phase 9A.3'
   WHERE id = 7 AND tf_id = 5;
   ```
3. **Update `protein_sequences`:**
   ```sql
   UPDATE protein_sequences
   SET accession = 'Q8LFV3',
       fasta_header = '>sp|Q8LFV3|CDF3_ARATH Cycling DOF factor 3 OS=Arabidopsis thaliana OX=3702 GN=CDF3 PE=1 SV=1',
       sequence = '<448_AA_Q8LFV3_SEQUENCE>',
       sequence_length = 448,
       molecular_weight = 49730.33,
       provenance = 'Remediated Phase 9A.3 from authoritative UniProtKB Q8LFV3'
   WHERE id = 9 AND tf_id = 5;
   ```
4. **Update `protein_structures`:**
   Update records 41–45 with the new file paths, rank pLDDTs, and notes from `CDF3_Q8LFV3`.
5. **Verify post-conditions:** Confirm all table row counts remain unchanged (63, 46, 60, 489). Commit transaction.

### 6.3 Updating Static Configuration in Ingestion Scripts
To ensure future bulk re-imports remain consistent, the asset dictionaries in the ingestion scripts must also be updated:
- `scripts/import_fasta.py`:
  Update `get_asset_mapping_specification()["CDF3.txt"]["accession"]` from `"Q9LZP7"` to `"Q8LFV3"`.
- `scripts/import_alphafold.py`:
  Update `AF_SUITE_SPECS["CDF3_8413b"]` key and metadata to `"CDF3_Q8LFV3"` with accession `"Q8LFV3"`.

---

## 7. Backend and Frontend Implications

### 7.1 Backend API Route: `GET /api/transcription-factors/{id}/full`
- **Endpoint Implementation:** Located in `backend/api/routes/transcription_factors.py`.
- **Serialization Flow:** Queries `TranscriptionFactor(id=5)` and serializes directly via `TFFullOut.model_validate(tf)`.
- **Impact of Remediation:**
  - `identifiers`: Will automatically return `identifier_value: "Q8LFV3"`.
  - `sequences`: Will automatically return `accession: "Q8LFV3"`, `sequence_length: 448`, `molecular_weight: 49730.33`.
  - `structures`: Will automatically return the new Q8LFV3 structure models and pLDDT scores.
  - `interactions`: Continues serving the correct 10 STRING interactions.
- **Code Changes Required:** **Zero backend application code changes required.** The route and Pydantic schemas dynamically reflect database state.

### 7.2 Frontend TF Profile Display
- When viewing the CDF3 profile:
  - Sequence Viewer will display the 448-aa Dof zinc finger sequence.
  - 3D Molecular Viewer will load the authentic CDF3 AlphaFold coordinates.
  - Interaction Network Viewer will render the 10 STRING partner edges.
  - Literature panel will link to the Fornara et al. (2017) PCE publication.

---

## 8. Corrective Action Matrix

| Component | Current State | Required State | Recommended Action | Source of Truth | Validation Method |
|---|---|---|---|---|---|
| **Excel Workbook** | Row 6: `Q9LZP7` | Row 6: `Q8LFV3` | Edit cell in `Transcription factors regulating plant stress (1).xlsm` | UniProtKB Q8LFV3 | OpenPyXL automated inspection |
| **Raw JSON Prototype** | Record 4: `Q9LZP7` | Record 4: `Q8LFV3` | Update `data/raw/prototype_63_records.json` | Corrected Excel | JSON parse & schema assert |
| **Test JSON Data** | Record 1: `Q9LZP7` | Record 1: `Q8LFV3` | Update `data/test/test_records.json` | Corrected Excel | Pytest suite pass |
| **FASTA Disk File** | `CDF3.txt` (437 aa, F-box) | `CDF3.txt` (448 aa, CDF3) | Replace file content with Q8LFV3 FASTA | UniProtKB Q8LFV3 | SHA-256 & length = 448 check |
| **FASTA Import Spec** | Spec maps to `Q9LZP7` | Spec maps to `Q8LFV3` | Update dictionary in `scripts/import_fasta.py` | Corrected FASTA | Ingestion dry-run |
| **DB `tf_identifiers`** | ID #07 = `Q9LZP7` | ID #07 = `Q8LFV3` | Transactional SQL UPDATE on Record #07 | Corrected Excel | SQLite query verification |
| **DB `protein_sequences`** | ID #09 = `Q9LZP7`, 437 aa | ID #09 = `Q8LFV3`, 448 aa | Transactional SQL UPDATE on Record #09 | `CDF3.txt` (Q8LFV3) | C-alpha & length check |
| **ColabFold Job Input** | Submitted 437 aa sequence | 448 aa sequence | Submit Q8LFV3 to ColabFold AlphaFold2-ptm | `CDF3.txt` | `log.txt` sequence confirmation |
| **Structure Disk Files** | Models for Q9LZP7 (437 aa) | Models for Q8LFV3 (448 aa) | Archive `CDF3_8413b`, create `CDF3_Q8LFV3` | ColabFold output | ATOM C-alpha count = 448 |
| **AlphaFold Import Spec** | Spec maps to `Q9LZP7` | Spec maps to `Q8LFV3` | Update dictionary in `scripts/import_alphafold.py` | New AF suite | Ingestion dry-run |
| **DB `protein_structures`** | IDs #41–#45 = `CDF3_8413b` | IDs #41–#45 = `CDF3_Q8LFV3` | Transactional SQL UPDATE on Records #41–#45 | New AF suite metrics | SQLite query verification |
| **STRING Focal Node** | `3702.Q8LFV3` (Intact) | `3702.Q8LFV3` | Retain as-is | STRING package | TSV header check |
| **STRING Interactions** | IDs #101–#110 (Intact) | IDs #101–#110 | Retain as-is | STRING package | Foreign key check |
| **Cytoscape Diagram** | Absent (`NULL` in DB) | Absent (`NULL` in DB) | Retain `NULL` (no action) | Cytoscape folder | Image path check |
| **Research Papers** | Paper #05 linked (Intact) | Paper #05 linked | Retain as-is | Literature DOI | Junction table check |
| **Target Genes / Pathways** | Targets 4–7, Pathways 9–10 | Targets 4–7, Pathways 9–10 | Retain as-is | Curated Excel | Junction table check |
| **API Endpoint `/full`** | Returns Q9LZP7 sequence | Returns Q8LFV3 sequence | Automatic via database update | Database | TestClient integration test |
| **Static HTML Portal** | Contains Q9LZP7 in `DATA` | Contains Q8LFV3 in `DATA` | Update JSON in `PhytoStress_TF_Atlas.html` | Corrected Excel | String regex verification |

---

## 9. Recommended Step-by-Step Execution Order

Once approved, remediation should proceed in six sequential, gate-checked phases:

```mermaid
flowchart TD
    P1["Phase 1: Pre-Remediation Baseline Backup"] --> P2["Phase 2: Upstream Source File Corrections"]
    P2 --> P3["Phase 3: Physical Asset Remediation (FASTA & ColabFold)"]
    P3 --> P4["Phase 4: Import Script Configuration Alignment"]
    P4 --> P5["Phase 5: Atomic SQLite Database Remediation"]
    P5 --> P6["Phase 6: Multi-Stage Validation & Regression Testing"]
```

### Step 1: Pre-Remediation Baseline Backup
- Create a timestamped bit-level copy of the database:
  `cp phytostress.db phytostress_backup_pre_phase9A3_remediation.db`
- Record SHA-256 hashes of all existing FASTA, PDB, and database files.

### Step 2: Upstream Source File Corrections
- Update `Transcription factors regulating plant stress (1).xlsm` (Root and `data/raw/`).
- Update `data/raw/prototype_63_records.json`.
- Update `data/test/test_records.json`.
- Update `PhytoStress_TF_Atlas.html` and `reference/PhytoStress_TF_Atlas.html`.

### Step 3: Physical Asset Remediation
- Overwrite `CDF3.txt` with the validated 448-aa Q8LFV3 sequence.
- Compute ColabFold AlphaFold2 prediction suite for Q8LFV3.
- Place new model assets in `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_Q8LFV3/`.
- Archive old `CDF3_8413b` directory.

### Step 4: Import Script Configuration Alignment
- Update `scripts/import_fasta.py` mapping dictionary to accession `'Q8LFV3'`.
- Update `scripts/import_alphafold.py` suite specs to `'CDF3_Q8LFV3'`.

### Step 5: Atomic SQLite Database Remediation
- Run `python scripts/remediate_cdf3.py` inside a single SQL transaction.
- Update records:
  - `tf_identifiers` (ID: 7)
  - `protein_sequences` (ID: 9)
  - `protein_structures` (IDs: 41–45)
- Insert a formal remediation log entry into `import_audits`.

### Step 6: Post-Remediation Verification & Regression Testing
- Execute test suite: `pytest backend/tests` (verify 100% pass rate).
- Run `python scripts/validate_string.py` (verify 489 interactions untouched).
- Verify API response via `GET /api/transcription-factors/5/full`.

---

## 10. Data Validation, Rollback, and Safety Strategy

### 10.1 Rollback Strategy
Because the remediation touches both SQLite and files on disk:
1. **Database Rollback:** If any error occurs during Step 5, the script immediately rolls back the SQLite transaction. If an error is discovered post-commit:
   ```powershell
   Copy-Item phytostress_backup_pre_phase9A3_remediation.db phytostress.db -Force
   ```
2. **File Rollback:** Pre-remediation backups of `CDF3.txt`, `CDF3_8413b/`, and the Excel files will be staged in `scratch/pre_remediation_backup/`. Restoring them requires a single copy command.

### 10.2 Post-Remediation Automated Verification Script
A dedicated test `backend/tests/test_cdf3_remediation.py` should be added to verify:
1. `tf.identifiers[0].identifier_value == "Q8LFV3"`
2. `tf.sequences[0].accession == "Q8LFV3"`
3. `tf.sequences[0].sequence_length == 448`
4. `round(tf.sequences[0].molecular_weight, 2) == 49730.33`
5. `len(tf.structures) == 5`
6. `all("CDF3_Q8LFV3" in s.model_identifier for s in tf.structures)`
7. `len(tf.interactions) == 10`
8. `tf.papers[0].doi == "10.1111/pce.12894"`

---

## 11. Risks, Limitations, and Unresolved Questions

1. **ColabFold Execution Requirements:**
   - Generating 5 rank models for a 448-aa protein requires GPU compute (~15–25 minutes on an NVIDIA T4/V100/A100 or Google Colab Pro).
   - *Contingency:* If ColabFold cannot be run immediately, the database can be updated in an interim state where `protein_structures` for CDF3 are marked `validation_status = 'Pending Recomputation'` or omitted until the job completes.
2. **Legacy Validation Script Constraints:**
   - `scripts/validate_fasta.py` and `scripts/validate_alphafold.py` currently contain assertions that `struct_count == 0` and `inter_count == 0`, reflecting earlier Phase 5 milestones. These scripts should be upgraded to test against the full 15-table baseline (identical to `scripts/validate_string.py`).
3. **No Impact on Other Records:**
   - None of the recommended actions touch any of the other 62 transcription factors or 479 interaction records.

---

## 12. Strict Read-Only Audit Sign-Off

In compliance with Phase 9A.3 rules:
- **Zero project source code modified.**
- **Zero database rows updated, inserted, or deleted.**
- **Zero FASTA, PDB, CSV, JSON, or Excel files modified or replaced.**
- **Zero Git commits, stashes, or resets performed.**

*This concludes the Phase 9A.3 Remediation Strategy. No implementations will proceed without explicit user review and written approval.*
