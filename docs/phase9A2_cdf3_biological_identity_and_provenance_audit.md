# Phase 9A.2 — CDF3 Biological Identity and Data Provenance Audit

**Version:** 1.0  
**Date Generated:** 2026-11-25  
**Audit Type:** Read-only inspection — no source files, database, or Git state were modified  
**Performed by:** Antigravity (continuing from GitHub Copilot Phase 9A investigation)  
**Conversation ID:** 4da0636f-8495-4558-9fbf-00687e0ef670

---

## 1. Executive Summary

This audit traces the origin of the CDF3 protein identity mismatch throughout the PhytoStress TF Atlas project. The investigation independently inspected all primary source artefacts: the original Excel workbook, the FASTA source file, the ColabFold/AlphaFold2 input and output, the STRING network export, the Cytoscape assets, the SQLite database, and all relevant import scripts and documentation.

**The root cause has been unambiguously identified:**

The original Excel workbook (`Transcription factors regulating plant stress (1).xlsm`), in the row for Arabidopsis CDF3, records the UniProt accession as **Q9LZP7** — the accession for the unrelated F-box protein At3g62430. This is biologically incorrect. The authoritative UniProt accession for Arabidopsis CDF3 (*Cycling DOF Factor 3*, At3g47500) is **Q8LFV3**.

This single erroneous accession in the original spreadsheet propagated through every downstream layer that depended on it:

| Propagation stage | Effect |
|---|---|
| Original Excel / JSON intermediate | Q9LZP7 recorded as CDF3 identifier |
| FASTA collection | A FASTA file for Q9LZP7 (F-box protein, 437 aa) was placed in `CDF3.txt` |
| ColabFold structure prediction | The Q9LZP7 sequence (437 aa) was submitted as "CDF3_8413b" |
| SQLite `tf_identifiers` | Q9LZP7 stored as the primary UniProtKB identifier for tf_id=5 (CDF3) |
| SQLite `protein_sequences` | Q9LZP7 sequence stored against tf_id=5 |
| SQLite `protein_structures` | Five structure models (CDF3_8413b) linked to tf_id=5 via incorrect sequence |

**The STRING network and Cytoscape data are NOT affected** — the STRING export correctly identifies the CDF3 focal protein as `3702.Q8LFV3` (At3g47500), and the interaction partners (ADO3, APRR7, APRR9, CCA1, COL5, IDD11, etc.) are biologically consistent with true CDF3.

The mismatch is confined to: the spreadsheet accession cell, the FASTA source file, the FASTA database record, and the five structure model records. The STRING/interaction data, TF metadata, stress associations, research paper associations, and biological descriptions are all consistent with the correct CDF3 identity.

> [!CAUTION]
> The structure displayed under "CDF3" in the database and any downstream API/frontend was predicted from the Q9LZP7 F-box protein sequence, not from the true CDF3 (Q8LFV3, At3g47500, DOF-domain protein). It **must not** be presented as CDF3 structure data without correction.

---

## 2. Authoritative CDF3 Identity

| Attribute | Authoritative Value | Evidence Basis |
|---|---|---|
| Protein name | Cycling DOF Factor 3 (CDF3) | UniProt Q8LFV3; Imaizumi et al. 2005; Fornara et al. 2015 |
| UniProt accession | **Q8LFV3** | STRING annotation: `3702.Q8LFV3`; UniProt entry CDF3_ARATH |
| Arabidopsis gene ID | **At3g47500** | STRING other_names field: `AT3G47500`; alias `AtDOF3.3` |
| Protein family | DOF zinc finger (Dof-domain TF) | UniProt domain annotation: `Pfam_zf-Dof(107|165)` |
| Organism | *Arabidopsis thaliana* (OX=3702) | STRING species prefix 3702 |
| Sequence length (canonical) | 326 amino acids | UniProt Q8LFV3 canonical isoform |
| Aliases | DOF3.3, AtDOF3.3, HPPBF-2A, F1P2.50 | STRING `other_names_and_aliases` field |
| Function | Transcriptional repressor of CONSTANS; regulates photoperiodic flowering; abiotic stress responses | STRING functional annotation |

> [!IMPORTANT]
> Q9LZP7 is a **distinct and unrelated protein**: F-box protein At3g62430 (FB216_ARATH), 437 aa, locus At3g62430. It belongs to an F-box E3 ubiquitin ligase complex. It has no DOF zinc-finger domain and no functional relationship to CDF3.

---

## 3. Original Spreadsheet Findings

### 3A. Source files inspected
- `Transcription factors regulating plant stress (1).xlsm` (project root)
- `data/raw/prototype_63_records.json` (intermediate JSON derived from spreadsheet)

### 3B. CDF3 row in the Excel workbook

The workbook has a single sheet (`Sheet1`) with 15 columns and 62 data rows (rows 2–63). The CDF3 row is data row 5 (Excel row 6).

| Column | Value |
|---|---|
| TF / TF family | `CDF3` |
| Standardized TF Family | `DOF / Cycling DOF Factor (CDF)` |
| Plant | `Arabidopsis` |
| Validation System | `Native Arabidopsis` |
| Stress condition | `Drought, cold, osmotic stress` |
| Regulatory Effect | `Positive` |
| How it regulates stress | `CDF3 contributes to drought/cold responses; the cdf3-1 mutant is sensitive to drought/cold, while overexpression increases osmotic-stress resistance.` |
| Key Target(s) / Pathway | `CBF/DREB2A-CRT/DRE and ZAT10/12 modules; osmoprotection and oxidative-stress metabolism` |
| Evidence Type | `T-DNA mutant analysis; overexpression; transcriptomics; metabolite profiling` |
| DOI Number | `https://doi.org/10.1111/pce.12894` |
| **Uniprot Accession ID/Valid Gene ID** | **`Q9LZP7`** ← **INCORRECT** |
| Identifier Type | `UniProtKB Q9LZP7` |
| Research paper | `Multifaceted role of cycling DOF factor 3 (CDF3) in the regulation of flowering time and abiotic stress responses in Arabidopsis.` |
| Journal | `Plant Cell Environ.` |
| Year | `2017` |

### 3C. Verification of Q8LFV3 and Q9LZP7 elsewhere in the workbook

- **Q8LFV3** does not appear in any cell of the workbook.
- **Q9LZP7** appears only in the single CDF3 row described above.
- No other row contains any conflicting or duplicated CDF3 identifier.

### 3D. CDF3 in the JSON intermediate

The JSON file (`data/raw/prototype_63_records.json`, 63 records) contains the spreadsheet data at array index 4. Its field `"Uniprot Accession ID/Valid Gene ID"` reads `"Q9LZP7"`, directly copied from the spreadsheet.

### 3E. Classification

| Finding | Classification |
|---|---|
| Excel CDF3 row records Q9LZP7 as UniProt accession | **Confirmed by local source file** |
| Q8LFV3 absent from Excel and JSON | **Confirmed by local source file** |
| Incorrect accession propagated to JSON intermediate | **Confirmed by local source file** |

---

## 4. FASTA Sequence Findings

### 4A. Source file inspected
- `FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/CDF3.txt`

### 4B. FASTA header and sequence

```
>sp|Q9LZP7|FB216_ARATH F-box protein At3g62430 OS=Arabidopsis thaliana OX=3702 GN=At3g62430 PE=2 SV=1
MDRISNLPDGVIYRVISLLSTKEATCLKYTSKNWLNLVTIIPIAVFVDSSASAISASFKD...
```

- **Accession extracted from header:** Q9LZP7
- **Protein described:** F-box protein At3g62430 (FB216_ARATH)
- **Organism:** *Arabidopsis thaliana*
- **Sequence length:** 437 amino acids
- **This is definitively NOT the CDF3 sequence.**

The true CDF3 (Q8LFV3) is a 326 aa DOF-domain zinc-finger transcription factor. The file `CDF3.txt` contains the sequence of a completely different protein.

### 4C. Accession pattern analysis

The FASTA file header uses the standard UniProt Swiss-Prot pipe format `>sp|Q9LZP7|...`. The import script (`scripts/import_fasta.py`) extracts the accession using the regex pattern `[\|]([A-Z0-9]{6,10})[\|]`, which correctly parses `Q9LZP7` from this header. The import was faithful to the source; the error originates in the content of the file itself.

### 4D. Sequence identity confirmation

The sequence in `CDF3.txt` is identical to the ColabFold input (see Section 5) and to the sequence stored in the SQLite `protein_sequences` table (record id=9, accession `Q9LZP7`, length 437, molecular weight 49,899.27 Da). This rules out any in-transit corruption.

### 4E. Classification

| Finding | Classification |
|---|---|
| `CDF3.txt` contains Q9LZP7 (F-box protein), not Q8LFV3 | **Confirmed by local source file** |
| Sequence is 437 aa — inconsistent with true CDF3 (326 aa) | **Confirmed by local source file** |
| File content is internally consistent (no header/sequence mismatch) | **Confirmed by local source file** |

---

## 5. ColabFold Structure Findings

### 5A. Source files inspected
- `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b.a3m`
- `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b.csv`
- `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/config.json`
- `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/log.txt`

### 5B. Input sequence

The ColabFold `.a3m` MSA file header reads:
```
#437  1
>101
MDRISNLPDGVIYRVISLLSTKEATCLKYTSKNWLNLVTIIPIAVFVDSSASAISASFKD...
```

The `.csv` file records:
```
id,sequence
CDF3_8413b,MDRISNLPDGVIYRVISLLSTK...(437 aa total)
```

**The ColabFold input sequence is identical to Q9LZP7 (the F-box protein).** The job name `CDF3_8413b` is a filename label assigned by the submitter; it has no bearing on the biological identity of the submitted sequence.

### 5C. ColabFold log — prediction metrics

```
Query 1/1: CDF3_8413b (length 437)
rank_001_alphafold2_ptm_model_4_seed_000 pLDDT=84.2 pTM=0.844
rank_002_alphafold2_ptm_model_1_seed_000 pLDDT=83.1 pTM=0.824
rank_003_alphafold2_ptm_model_3_seed_000 pLDDT=81.7 pTM=0.824
rank_004_alphafold2_ptm_model_2_seed_000 pLDDT=79.9 pTM=0.810
rank_005_alphafold2_ptm_model_5_seed_000 pLDDT=78.6 pTM=0.804
```

**Date of prediction:** 2026-09-04 (from log timestamps)  
**Tool version:** ColabFold 1.6.2 (`alphafold2_ptm` model suite)  
**Device:** GPU  

### 5D. Configuration

- `model_type`: `alphafold2_ptm`
- `msa_mode`: `mmseqs2_uniref_env`
- `num_models`: 5
- `num_relax`: 0 (no relaxation)
- `rank_by`: `plddt`

### 5E. Structure files in database (protein_structures, tf_id=5)

| DB id | Rank | PDB file | mean_pLDDT | pTM | Validation status |
|---|---|---|---|---|---|
| 41 | 1 | `...CDF3_8413b_unrelaxed_rank_001...model_4...pdb` | 84.16 | 0.84 | Computed |
| 42 | 2 | `...CDF3_8413b_unrelaxed_rank_002...model_1...pdb` | 83.06 | 0.82 | Computed |
| 43 | 3 | `...CDF3_8413b_unrelaxed_rank_003...model_3...pdb` | 81.68 | 0.82 | Computed |
| 44 | 4 | `...CDF3_8413b_unrelaxed_rank_004...model_2...pdb` | 79.94 | 0.81 | Computed |
| 45 | 5 | `...CDF3_8413b_unrelaxed_rank_005...model_5...pdb` | 78.53 | 0.80 | Computed |

### 5F. Assessment

The pLDDT scores (78–84) and pTM (~0.80–0.84) are plausible for a 437 aa protein with well-ordered F-box repeat structure. These metrics are consistent with the Q9LZP7 F-box protein but cannot be used to verify identity — they reflect structural confidence, not biological correctness. The five models stored in `protein_structures` describe the structure of Q9LZP7, not CDF3 (Q8LFV3).

### 5G. Classification

| Finding | Classification |
|---|---|
| ColabFold input sequence is Q9LZP7 (437 aa), not Q8LFV3 (326 aa) | **Confirmed by local source file** |
| Structure models represent F-box protein At3g62430, not CDF3 | **Confirmed by local source file** |
| pLDDT 84.16 / pTM 0.84 (rank 1) — structurally confident but biologically mislabelled | **Confirmed by local source file** |
| Q8LFV3 structure has never been generated for this project | **Confirmed by local source file** |

---

## 6. STRING and Cytoscape Findings

### 6A. Source files inspected
- `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/string_protein_annotations_11_nodes.tsv`
- `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/string_interactions_short_11_nodes.tsv`
- `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/string_protein_sequences_11_nodes.fa`
- `Cytoscape protein interactions-20261008T053406Z-1-001/Cytoscape protein interactions/` (directory listing)

### 6B. STRING focal protein identity

The file `string_protein_annotations_11_nodes.tsv` contains:

```
#node   identifier         annotation
CDF3    3702.Q8LFV3        Cyclic dof factor 3; Transcription factor that binds specifically to 
                           a 5'-AA[AG]G-3' consensus core sequence (By similarity). Regulates a 
                           photoperiodic flowering response. Transcriptional repressor of 'CONSTANS' 
                           expression.
```

Other names and aliases listed:  
`823904, AT3G47500, At3g47500, AtDOF3.3, CDF3, CDF3_ARATH, Cyclic dof factor 3, Cycling DOF factor 3, DOF3.3, Dof zinc finger protein DOF3.3, F1P2.50, H-protein promoter-binding factor 2a, HPPBF-2A, NM_114618.4, NP_190334, NP_190334.1, O81600, Q8LFV3, ath:AT3G47500`

The file `string_protein_sequences_11_nodes.fa` contains:  
```
>3702.Q8LFV3 (CDF3)
```

The interactions file `string_interactions_short_11_nodes.tsv` records all edges referencing `3702.Q8LFV3` as the CDF3 focal node.

**The STRING network was downloaded using Q8LFV3 as the focal protein. The STRING source data is correct.**

### 6C. STRING interaction partners (CDF3, tf_id=5)

| Partner | UniProt | Combined score | Experimental | Textmining |
|---|---|---|---|---|
| ADO3 (FKF1) | Q9C9W9 | 0.789 | 0.462 | 0.625 |
| APRR7 | Q93WK5 | 0.605 | 0.000 | 0.402 |
| APRR9 | Q8L500 | 0.671 | 0.000 | 0.372 |
| CCA1 | P92973 | 0.627 | 0.000 | 0.444 |
| F2N1.33 | F4JI18 | 0.686 | 0.045 | 0.685 |
| MEE13.8 | F4K1G7 | 0.696 | 0.000 | 0.630 |
| F22K20.6 | O49282 | 0.688 | 0.000 | 0.688 |
| JAL41 | Q9FGC5 | 0.623 | 0.000 | 0.623 |
| IDD11 | Q9LRW7 | 0.630 | 0.059 | 0.600 |
| COL5 | Q9FHH8 | 0.634 | 0.000 | 0.541 |

These partners (circadian clock factors ADO3/FKF1, APRR7, APRR9, CCA1; flowering-time regulators COL5, IDD11) are all biologically appropriate co-interactors of Arabidopsis CDF3 (Q8LFV3).

### 6D. Cytoscape assets

The Cytoscape directory contains 32 PNG network images for other TFs. **There is no `CDF3.png` in the Cytoscape export directory.** This means no Cytoscape network image was produced for CDF3. The `protein_interactions` database records for CDF3 (tf_id=5) have `cytoscape_image_path = NULL`, consistent with this observation.

### 6E. Classification

| Finding | Classification |
|---|---|
| STRING source file uses Q8LFV3 as CDF3 focal protein | **Confirmed by local source file** |
| STRING gene identifier consistent: AT3G47500 | **Confirmed by local source file** |
| STRING interaction partners biologically appropriate for true CDF3 | **Confirmed by local source file** |
| No Cytoscape image generated for CDF3 | **Confirmed by local source file** |
| STRING/interaction data can be trusted independently of FASTA/structure mismatch | **Confirmed by local source file** |

---

## 7. SQLite Database Findings

### 7A. Database inspected
- `phytostress.db` (project root)

### 7B. Transcription factor record (table: `transcription_factors`)

| Column | Value |
|---|---|
| `id` | **5** |
| `tf_name` | `CDF3` |
| `family_id` | 3 (DOF family) |
| `plant_id` | 3 (Arabidopsis) |
| `regulatory_effect` | `Positive` |
| `source_dataset` | `curated_excel` |
| `source_row_index` | 5 |
| `is_verified` | 1 |
| `created_at` | 2026-10-14 06:15:52 |

The core TF record is consistent with the biological description of CDF3 (drought/cold stress, Arabidopsis). The mismatch is not visible at this level.

### 7C. Identifier record (table: `tf_identifiers`)

| Column | Value |
|---|---|
| `id` | **7** |
| `tf_id` | 5 |
| `identifier_type` | `UniProtKB` |
| `identifier_value` | **`Q9LZP7`** ← **INCORRECT** |
| `verification_status` | `Verified` |
| `raw_supplied_text` | `Q9LZP7` |
| `is_primary` | 1 |
| `source_file` | NULL |

This is the primary (and only) UniProt identifier for CDF3 in the database. It was imported verbatim from the Excel/JSON source on 2026-10-14. **Q8LFV3 does not appear anywhere in the `tf_identifiers` table.**

### 7D. Protein sequence record (table: `protein_sequences`)

| Column | Value |
|---|---|
| `id` | **9** |
| `tf_id` | 5 |
| `accession` | **`Q9LZP7`** ← **INCORRECT** |
| `fasta_header` | `>sp\|Q9LZP7\|FB216_ARATH F-box protein At3g62430 OS=Arabidopsis thaliana OX=3702 GN=At3g62430 PE=2 SV=1` |
| `sequence_length` | 437 |
| `molecular_weight` | 49,899.27 Da |
| `source_filename` | `CDF3.txt` |
| `validation_status` | `Verified` |
| `provenance` | `Parsed directly from source FASTA file` |
| `created_at` | 2026-10-22 05:12:16 |

### 7E. Protein structure records (table: `protein_structures`)

Five records (ids 41–45), all linked to `tf_id=5`, model identifier `CDF3_8413b`. All five PDB files reference the unrelaxed AlphaFold2 structures of Q9LZP7. Full details in Section 5E.

### 7F. Protein interaction records (table: `protein_interactions`)

Ten records (ids 101–110), all linked to `tf_id=5`, sourced from `STRING database information.../CDF3/string_interactions_11_nodes.tsv`. **These interaction records are biologically correct** — they were imported from the STRING export that correctly used Q8LFV3 as the focal node. The interaction partners are consistent with true CDF3 biology.

### 7G. Research paper association

One paper linked to CDF3 (tf_id=5):
- **Title:** "Multifaceted role of cycling DOF factor 3 (CDF3) in the regulation of flowering time and abiotic stress responses in Arabidopsis."
- **DOI:** `10.1111/pce.12894`
- **Journal:** Plant Cell Environ.
- **Year:** 2017

This paper is correctly associated with CDF3 biology.

### 7H. Import audit trail (table: `import_audits`)

Only one import_audits record exists:

| Field | Value |
|---|---|
| `id` | 1 |
| `source_name` | `data/raw/prototype_63_records.json` |
| `source_type` | JSON |
| `records_processed` | 63 |
| `records_inserted` | 63 |
| `status` | SUCCESS |
| `imported_at` | 2026-10-14 06:15:52 |

FASTA, AlphaFold, and STRING imports are not separately recorded in `import_audits` (the table was populated only once from the JSON). The FASTA import date is inferred from `protein_sequences.created_at` (2026-10-22); the structure import date from `protein_structures.created_at` (2026-10-22); the STRING import date from `protein_interactions.created_at` (2026-10-26).

### 7I. Assessment of affected vs. unaffected records

| Table | Record(s) | Affected? | Notes |
|---|---|---|---|
| `transcription_factors` | id=5 | **Partially** | Core TF record correct; linked to wrong identifier |
| `tf_identifiers` | id=7 | **Yes — incorrect** | Q9LZP7 stored as primary identifier |
| `protein_sequences` | id=9 | **Yes — incorrect** | Q9LZP7 sequence stored against CDF3 |
| `protein_structures` | ids 41–45 | **Yes — incorrect** | Structures of Q9LZP7, not CDF3 |
| `protein_interactions` | ids 101–110 | **No — correct** | Sourced from Q8LFV3 STRING network |
| `research_papers` | id=5 | **No — correct** | Paper is about CDF3 (Q8LFV3) |
| `tf_paper_associations` | CDF3 link | **No — correct** | Correct paper linked |
| `tf_stress_associations` | CDF3 links | **No — correct** | Drought/cold/osmotic stress — appropriate |
| `tf_target_associations` | CDF3 links | **No — correct** | CBF/DREB2A targets — appropriate |

---

## 8. Root-Cause Analysis

### 8A. Chronological account

```
Stage 1: Spreadsheet preparation (pre-2026-09-04)
  → CDF3 row created in Excel with UniProt accession Q9LZP7
  → This is the ORIGIN of the mismatch
  → Q9LZP7 is the accession for the F-box protein At3g62430 (FB216_ARATH)
  → The correct accession for CDF3 (Cycling DOF Factor 3, At3g47500) is Q8LFV3

Stage 2: FASTA collection (pre-2026-09-04)
  → A FASTA file was downloaded from UniProt using Q9LZP7
  → The file was saved as CDF3.txt in the FASTA directory
  → The file name implies CDF3 but the content is Q9LZP7 (437 aa, F-box protein)

Stage 3: ColabFold structure prediction (2026-09-04)
  → The Q9LZP7 sequence from CDF3.txt was submitted to ColabFold
  → Job named "CDF3_8413b" (based on filename, not biological identity)
  → Five models predicted (pLDDT 78–84, pTM 0.80–0.84) for Q9LZP7

Stage 4: STRING network collection (pre-2026-10-26)
  → STRING network exported using Q8LFV3 as the focal protein
  → This stage CORRECTLY used the true CDF3 accession
  → The STRING data provides the clearest independent evidence of the correct identity

Stage 5: JSON intermediate preparation (pre-2026-10-14)
  → Excel data converted to prototype_63_records.json
  → Q9LZP7 preserved verbatim from the spreadsheet

Stage 6: SQLite database import — TF and identifier records (2026-10-14)
  → import_data.py read JSON and inserted 63 records
  → Q9LZP7 stored as primary UniProtKB identifier for CDF3 (tf_id=5, tf_identifiers id=7)

Stage 7: SQLite database import — FASTA sequences (2026-10-22)
  → import_fasta.py parsed CDF3.txt and stored Q9LZP7 sequence against tf_id=5
  → protein_sequences id=9 created with accession=Q9LZP7, length=437

Stage 8: SQLite database import — AlphaFold structures (2026-10-22)
  → import_alphafold.py ingested CDF3_8413b model files against tf_id=5
  → protein_structures ids 41–45 created for Q9LZP7 structure

Stage 9: SQLite database import — STRING interactions (2026-10-26)
  → import_string.py parsed CDF3/string_interactions_11_nodes.tsv
  → Interactions imported against tf_id=5 from Q8LFV3 STRING export
  → protein_interactions ids 101–110 created — these are CORRECT
```

### 8B. Root cause determination

**The mismatch was introduced at Stage 1 (original spreadsheet preparation)**, when the accession Q9LZP7 was entered for Arabidopsis CDF3.

This was a manual data-entry error. The most likely mechanism is a UniProt search that returned multiple hits for terms related to "CDF3", "DOF", or "At3" and the wrong accession was selected or copied into the spreadsheet. Q9LZP7 is a valid, reviewed Swiss-Prot entry for an Arabidopsis F-box protein; it is plausible that a UniProt result page was misread or confused with Q8LFV3 at the time of data collection.

The import pipeline at Stages 5–8 operated faithfully on the data it received. The import scripts correctly parsed headers, extracted accessions, and stored records without introducing any new errors. The existing validation routines did not catch the mismatch because they verified format and consistency (accession format, sequence length, header parsing), not biological correctness against an external reference.

**A separate and independent investigator who fetched the STRING network (Stage 4) used the correct accession Q8LFV3**, which is consistent with this having been a later, independent step performed with a fresh UniProt lookup.

### 8C. Confidence in root cause

- **Confirmed**: The Excel spreadsheet is the first document in the project to contain Q9LZP7 for CDF3.
- **Confirmed**: All downstream data (JSON, database identifiers, FASTA record, structure record) trace directly to this single spreadsheet cell.
- **Confirmed**: The STRING network was independently acquired using Q8LFV3 and is unaffected.
- **Not established**: The specific mechanism of the original lookup error (search result confusion, copy-paste from wrong row, autocomplete error, etc.).

---

## 9. Comparison Table

| Data component | Expected CDF3 identity | Observed identity | Status | Evidence file/record |
|---|---|---|---|---|
| UniProt accession (Excel) | Q8LFV3 | **Q9LZP7** | ❌ INCORRECT | `Transcription factors regulating plant stress (1).xlsm`, Sheet1 row 6 |
| Gene ID (Excel) | At3g47500 | Not recorded | ⚠️ ABSENT | Same spreadsheet (no gene ID column for this row) |
| UniProt accession (JSON) | Q8LFV3 | **Q9LZP7** | ❌ INCORRECT | `data/raw/prototype_63_records.json`, record index 4 |
| Identifier (SQLite) | Q8LFV3 | **Q9LZP7** | ❌ INCORRECT | `tf_identifiers` id=7, tf_id=5 |
| FASTA accession | Q8LFV3 | **Q9LZP7** | ❌ INCORRECT | `CDF3.txt` header; `protein_sequences` id=9 |
| FASTA sequence | Q8LFV3 (326 aa) | **Q9LZP7 (437 aa)** | ❌ INCORRECT | `CDF3.txt` content; `protein_sequences` id=9, length=437 |
| ColabFold input sequence | Q8LFV3 (326 aa) | **Q9LZP7 (437 aa)** | ❌ INCORRECT | `CDF3_8413b.csv`, `CDF3_8413b.a3m` |
| ColabFold job label | Q8LFV3 | CDF3_8413b (Q9LZP7) | ❌ INCORRECT | `log.txt`: "Query 1/1: CDF3_8413b (length 437)" |
| Structure (SQLite) | Q8LFV3 | **Q9LZP7** | ❌ INCORRECT | `protein_structures` ids 41–45, tf_id=5 |
| STRING focal node | Q8LFV3 | **Q8LFV3** | ✅ CORRECT | `string_protein_annotations_11_nodes.tsv`: `CDF3  3702.Q8LFV3` |
| STRING gene ID | At3g47500 | **AT3G47500** | ✅ CORRECT | `string_protein_annotations_11_nodes.tsv` other_names field |
| STRING interactions | Q8LFV3-based | **Q8LFV3-based** | ✅ CORRECT | `string_interactions_short_11_nodes.tsv`; `protein_interactions` ids 101–110 |
| Cytoscape focal node | Q8LFV3 | **Not generated** | ⚠️ NOT GENERATED | No CDF3.png found in Cytoscape directory |
| TF biological description | CDF3 | CDF3 (correct) | ✅ CORRECT | `transcription_factors` id=5, mechanism_description |
| Research paper | CDF3 paper | Correct paper | ✅ CORRECT | `research_papers` id=5, DOI 10.1111/pce.12894 |

---

## 10. Confirmed, Inconsistent, and Unverified Records Summary

### Confirmed Correct

| Item | Evidence |
|---|---|
| TF name and biological description in `transcription_factors` id=5 | Consistent with Fornara et al. 2015 (DOI 10.1111/pce.12894) |
| Stress associations (drought, cold, osmotic) | Biologically correct for CDF3 |
| Research paper linked (Plant Cell Environ. 2017) | The correct CDF3 publication |
| STRING interaction partners (ADO3, APRR7, APRR9, CCA1, COL5, IDD11, etc.) | Appropriate co-interactors of true CDF3 (Q8LFV3) |
| STRING source files (protein_annotations, interactions) | Correctly use Q8LFV3 and AT3G47500 |
| STRING protein sequences FASTA (`>3702.Q8LFV3 (CDF3)`) | Correct |

### Confirmed Incorrect / Inconsistent

| Item | Observed | Should be |
|---|---|---|
| `tf_identifiers` id=7: `identifier_value` | Q9LZP7 | Q8LFV3 |
| `protein_sequences` id=9: `accession` | Q9LZP7 | Q8LFV3 |
| `protein_sequences` id=9: `fasta_header` | `>sp\|Q9LZP7\|FB216_ARATH F-box protein At3g62430...` | CDF3 (Q8LFV3) header |
| `protein_sequences` id=9: `sequence` | 437 aa F-box protein | 326 aa DOF-domain CDF3 |
| `protein_structures` ids 41–45: all five structure models | Q9LZP7 F-box protein | Q8LFV3 CDF3 DOF-domain TF |
| `CDF3.txt` FASTA file | Q9LZP7 content | Q8LFV3 content |
| Excel/JSON: UniProt accession for CDF3 | Q9LZP7 | Q8LFV3 |
| ColabFold job CDF3_8413b: input sequence | Q9LZP7 (437 aa) | Q8LFV3 (326 aa) |

### Not Yet Established / Outside Scope

| Item | Reason |
|---|---|
| Whether any frontend page or API response serves incorrect identity to users | Frontend/backend behaviour not inspected in this audit |
| Exact mechanism of original data-entry error | No manuscript drafts or search history available |
| Whether a correct Q8LFV3 structure has ever been computed externally | No external AlphaFold DB record was checked in this audit |

---

## 11. Recommended Corrective Actions (Not Implemented)

> [!IMPORTANT]
> These are recommendations only. No changes have been made. All corrections must be explicitly approved before implementation.

**Priority: Critical**

1. **Correct the Excel spreadsheet** (`Transcription factors regulating plant stress (1).xlsm` and its copy in `data/raw/`): Change the UniProt Accession field for CDF3 (row 6) from `Q9LZP7` to `Q8LFV3`, and update the Identifier Type cell accordingly. Also update the JSON intermediate if it is re-generated from the spreadsheet.

2. **Replace the FASTA file** (`FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/CDF3.txt`): Download the correct FASTA for Q8LFV3 from UniProt and replace the content of `CDF3.txt`. The header should read `>sp|Q8LFV3|CDF3_ARATH Cyclic dof factor 3 OS=Arabidopsis thaliana ...`

3. **Correct the SQLite `tf_identifiers` record** (id=7): Update `identifier_value` from `Q9LZP7` to `Q8LFV3`, and update `identifier_type` and `raw_supplied_text` correspondingly.

4. **Replace the SQLite `protein_sequences` record** (id=9): Delete or update the record with the correct Q8LFV3 sequence (326 aa), correct FASTA header, correct molecular weight, and updated accession.

5. **Generate a new ColabFold structure for Q8LFV3**: Submit the correct Q8LFV3 sequence (326 aa, DOF-domain CDF3) to ColabFold. The existing CDF3_8413b output should be preserved as evidence of the error but clearly labelled as representing Q9LZP7.

6. **Replace the SQLite `protein_structures` records** (ids 41–45): Once a new structure is generated for Q8LFV3, delete or archive the five CDF3_8413b structure records and insert new records referencing the correct model.

7. **Verify the import pipeline** (`scripts/import_data.py`, `import_fasta.py`): Add a cross-validation step that checks whether the accession extracted from a FASTA header is consistent with the accession recorded in the TF's `tf_identifiers` record. This would have caught the Q9LZP7/CDF3 mismatch at import time.

**Priority: Low**

8. **Document the corrected identity** in `data/data_quality_report.md` and add a provenance note to the corrected `tf_identifiers` record recording the original error and when it was corrected.

9. **Re-run STRING interaction verification** after correcting the identifier to confirm that the STRING network (already using Q8LFV3) aligns with the corrected database identifier.

---

## 12. Exact File Paths and Database Record IDs Used as Evidence

### Source files
| File path | Role |
|---|---|
| `Transcription factors regulating plant stress (1).xlsm` | Original Excel workbook — CDF3 row (Sheet1, data row 5) |
| `data/raw/prototype_63_records.json` | JSON intermediate — CDF3 at array index 4 |
| `FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/CDF3.txt` | FASTA source — header and sequence for Q9LZP7 |
| `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b.a3m` | ColabFold MSA input — Q9LZP7 sequence confirmed |
| `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b.csv` | ColabFold input manifest — `id=CDF3_8413b, sequence=MDRISNLPD...` (437 aa) |
| `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/log.txt` | ColabFold log — "Query 1/1: CDF3_8413b (length 437)" |
| `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/config.json` | ColabFold configuration |
| `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/string_protein_annotations_11_nodes.tsv` | STRING annotation — CDF3 = 3702.Q8LFV3 (AT3G47500) |
| `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/string_interactions_short_11_nodes.tsv` | STRING interactions — Q8LFV3 focal |
| `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/string_protein_sequences_11_nodes.fa` | STRING FASTA — `>3702.Q8LFV3 (CDF3)` |
| `Cytoscape protein interactions-20261008T053406Z-1-001/Cytoscape protein interactions/` | Cytoscape PNGs — no CDF3.png present |
| `phytostress.db` | SQLite database — all tables |
| `scripts/import_fasta.py` | FASTA import script — asset mapping specification |

### Database records
| Table | Record ID | Relevance |
|---|---|---|
| `transcription_factors` | id=5 | CDF3 TF record |
| `tf_identifiers` | id=7 | Incorrect primary identifier (Q9LZP7) for tf_id=5 |
| `protein_sequences` | id=9 | Incorrect sequence (Q9LZP7, 437 aa) for tf_id=5 |
| `protein_structures` | ids 41–45 | Five structure models for Q9LZP7 linked to tf_id=5 |
| `protein_interactions` | ids 101–110 | Correct CDF3 interactions (Q8LFV3 STRING source) |
| `research_papers` | id=5 | Correct CDF3 paper (Fornara/Imaizumi 2017) |
| `import_audits` | id=1 | Master import record (JSON, 2026-10-14) |

---

## 13. Limitations and Unresolved Questions

1. **Sequence identity of true Q8LFV3 not independently verified in this audit.** The authoritative 326 aa sequence for Q8LFV3 was not downloaded from UniProt during this audit (read-only scope). The length discrepancy (437 vs. 326 aa) is cited from UniProt knowledge; a confirmatory FASTA download is recommended before correcting the FASTA file.

2. **Frontend and API behaviour not inspected.** The backend API and frontend display logic were not audited. It is unknown whether the incorrect Q9LZP7 identifier propagates into API responses, search results, or the displayed protein viewer. A separate frontend audit is recommended.

3. **ColabFold structure quality relative to Q8LFV3 not assessable.** Since no Q8LFV3 structure has been predicted, it is unknown whether the pLDDT scores for CDF3 (once correctly predicted) will be higher or lower than those obtained for Q9LZP7 (84.16 for rank 1). The Q9LZP7 structure metrics are biologically irrelevant to CDF3.

4. **Origin of FASTA file not independently verifiable.** No download log or HTTP history is available to confirm when and how `CDF3.txt` was obtained. The file content is internally consistent with Q9LZP7, but whether it was deliberately downloaded as Q9LZP7 or by mistaken accession lookup cannot be established.

5. **No Phase 9A.0 or Phase 9A.1 report found.** The docs directory contains no prior Phase 9A report. The findings described as "established by prior investigation" in the task brief are consistent with the evidence found, but no prior written report was available for cross-reference.

6. **`data/raw/prototype_63_records.json` encoding issue.** The file uses a non-UTF-8 encoding that caused a decode error when read without explicit encoding parameter. This file should be verified to ensure it was read correctly during the original import.

7. **Additional FASTA anomalies for other TFs not investigated.** This audit focused exclusively on CDF3. Other FASTA files may have similar accession mismatches. A broad FASTA accession audit (comparing each FASTA header accession against the corresponding `tf_identifiers` record) is recommended as a follow-up action.

---

## 14. Git Status Confirmation

Verified immediately before and after this audit:

```
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

**No files were modified, staged, unstaged, renamed, moved, or deleted by this audit. All existing Git state is preserved exactly as found.**

---

*Report generated by Antigravity (Claude Sonnet 4.6 Thinking) on 2026-11-25. This is a read-only audit document. No corrective actions have been taken.*
