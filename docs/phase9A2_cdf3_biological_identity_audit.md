# Phase 9A.2 — CDF3 Biological Identity Audit

**Access date for external records:** 2026-11-25  
**Scope:** Read-only comparison of CDF3 (database TF ID 5), its database identifiers, source FASTA, ColabFold structures, paper association, and interaction records.

## Executive finding

**INCONSISTENT:** The CDF3 transcription-factor record is associated with the wrong UniProt accession, sequence, and predicted structure. The local CDF3 FASTA and every local ColabFold rank model match UniProt **Q9LZP7**, which is the Arabidopsis F-box protein At3g62430. Authoritative UniProt and NCBI records identify the Arabidopsis cyclic DOF factor 3 (CDF3; DOF3.3) as **Q8LFV3**, locus **At3g47500**, NCBI Gene **823904**, taxon **3702**. Q8LFV3 is a different 448-residue protein.

This is not a sequence header that merely uses an unexpected name: the original workbook itself records Q9LZP7 for CDF3, the FASTA sequence is the Q9LZP7 sequence, and the ColabFold query and PDB chains reproduce that sequence exactly. The filename-based import mapping then associates those data with TF ID 5. The import process followed the supplied mapping, but the supplied biological identifier was already inconsistent.

**VERIFIED:** The CDF3 STRING source network is internally consistent with the real CDF3 identity: its red focal node is `CDF3`, STRING ID `3702.Q8LFV3`. The ten database interaction rows for TF ID 5 were imported from this network and have the same partners and scores. No FunCoup rows are associated with TF ID 5.

No database, source-data, code, configuration, or Git staging changes were made. This report is the only file created for Phase 9A.2.

## 1. CDF3 database identity

**VERIFIED — database contents** (read using a SQLite read-only connection with `PRAGMA query_only=ON`):

| Field | Current `transcription_factors` row |
|---|---|
| `id` / `tf_name` | `5` / `CDF3` |
| `family_id` / `plant_id` | `3` / `3` |
| Regulatory effect | `Positive` |
| Validation system | `Native Arabidopsis` |
| Evidence summary | `T-DNA mutant analysis; overexpression; transcriptomics; metabolite profiling` |
| Raw name | `CDF3` |
| Raw stress | `Drought, cold, osmotic stress` |
| Raw targets | `CBF/DREB2A-CRT/DRE and ZAT10/12 modules; osmoprotection and oxidative-stress metabolism` |
| Source dataset / row | `curated_excel` / row index `5` (the workbook's row 6) |
| Dataset verification | `is_verified=1` |

The linked plant is *Arabidopsis thaliana* (NCBI taxon 3702); family is `DOF / Cycling DOF Factor (CDF)`.

**INCONSISTENT — stored identifier:** `tf_identifiers` contains one identifier for TF 5: row ID 7, type `UniProtKB`, value `Q9LZP7`, marked `Verified` and primary. It has no stored NCBI Gene ID or Arabidopsis locus identifier. UniProt Q9LZP7 identifies At3g62430, not CDF3.

**VERIFIED — linked literature:** `research_papers` row ID 5 is “Multifaceted role of cycling DOF factor 3 (CDF3) in the regulation of flowering time and abiotic stress responses in Arabidopsis.”, *Plant Cell and Environment*, 2017, DOI `10.1111/pce.12894`. `tf_paper_associations` row ID 5 links paper 5 to TF 5 with evidence notes `T-DNA mutant analysis; overexpression; transcriptomics; metabolite profiling`. The title and cited biological subject are consistent with the CDF3 TF record; the paper link does not validate Q9LZP7 as the encoded protein.

### Authoritative CDF3 identity

**VERIFIED — external records:** UniProt identifies Q8LFV3 (`CDF3_ARATH`) as “Cyclic dof factor 3,” gene `CDF3`, synonym `DOF3.3`, ordered locus `At3g47500`, species *A. thaliana*, taxon 3702, length 448 aa. NCBI Gene identifies Gene ID 823904 as CDF3 / cycling DOF factor 3 and gives `AT3G47500` as an alias. UniProt cross-references NCBI RefSeq protein `NP_190334.1` and transcript `NM_114618.4`, TAIR/Araport `AT3G47500`, and STRING `3702.Q8LFV3`.

The acronym alone can be ambiguous: the UniProt search also returns Q9S7I3, a non-specific lipid-transfer protein with “Protein CELL GROWTH DEFECT FACTOR 3” as an alternative name and `CDF3` among gene names. That entry is not the cyclic DOF transcription factor. The full protein name, DOF function, and At3g47500 locus disambiguate the CDF3 in this project as Q8LFV3.

## 2. Current FASTA record and accession verification

**VERIFIED — local files and database:** `protein_sequences` row ID 9 is associated with TF ID 5. It stores accession `Q9LZP7`, `source_filename=CDF3.txt`, length 437, molecular weight 49,899.27 Da, status `Verified`, provenance `Parsed directly from source FASTA file`, and the following header:

```text
>sp|Q9LZP7|FB216_ARATH F-box protein At3g62430 OS=Arabidopsis thaliana OX=3702 GN=At3g62430 PE=2 SV=1
```

The original file is `FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/CDF3.txt`. It contains this same header and a 437-aa sequence. Its SHA-256 is `df6408ee8cfdd938e67ad7fa362825aaa059086da449fa49e526529951c61c0f`; the normalized amino-acid sequence SHA-256 is `53e4b9aa890eccc412cc33a80d5b99c540329a666c690e0aff298930921a7378`.

**VERIFIED — UniProt Q9LZP7:** UniProt's current record for Q9LZP7 (`FB216_ARATH`) names the protein “F-box protein At3g62430,” lists ordered locus At3g62430, and describes *A. thaliana*, taxon 3702, length 437. Its sequence matches the local FASTA. Thus species and sequence length alone do not reveal the problem; the gene/protein identity does.

**VERIFIED — contrast with CDF3:** UniProt Q8LFV3's FASTA header is `>sp|Q8LFV3|CDF3_ARATH Cyclic dof factor 3 ... GN=CDF3`, and its sequence is 448 aa. This is not the 437-aa local sequence. At3g62430 is not the CDF3 locus At3g47500.

## 3. Where the sequence discrepancy entered

**VERIFIED — original workbook:** The available source workbook `Transcription factors regulating plant stress (1).xlsm` (also present as a byte-identical copy under `data/raw/`) lists `CDF3` on worksheet row 6, but cell K6 is `Q9LZP7` and L6 is `UniProtKB Q9LZP7`. The extracted `data/raw/prototype_63_records.json` repeats that same identifier. The discrepancy therefore predates the FASTA import and is present in the curated source record; this is not evidence that the importer accidentally shifted CDF3 to another TF row.

**VERIFIED — importer behavior:** `scripts/importers/import_fasta.py` maps filename `CDF3.txt` to target TF ID 5 and hard-codes accession `Q9LZP7` under the filename-stem rule. When a mapping supplies an accession, the importer stores it; it does not compare the accession/name in the FASTA header to the curated TF's biological identity. It marks this record `Verified` based on the configured mapping/provenance, not an external identity check.

**INCONSISTENT — consequence:** The map intentionally connects the file to the CDF3 row by filename and ID, but the spreadsheet accession and file content describe At3g62430. The current evidence supports a wrong accession/sequence supplied for the correct named TF record, not a random row-offset error in the import. The underlying origin of the workbook's incorrect accession (source author, spreadsheet editing, or a reference-mapping mistake) cannot be determined from repository evidence.

## 4. AlphaFold/ColabFold structure association

**VERIFIED — local generated models:** The five records IDs 41–45 are linked to TF ID 5, use model identifier `CDF3_8413b`, type `AlphaFold2`, ranks 1–5, and have their PDB paths in `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/`. The `scripts/importers/import_alphafold.py` suite specification explicitly maps `CDF3_8413b` to TF ID 5, accession Q9LZP7, and sequence file `CDF3.txt`; it describes the suite as a ColabFold AlphaFold2-ptm prediction suite.

The suite's `CDF3_8413b.csv` input sequence is 437 aa and exactly equals the local `CDF3.txt` sequence. I independently parsed the C-alpha residues from all five PDB rank files: each has 437 residues and each reconstructed chain sequence exactly matches the local FASTA (same sequence SHA-256 shown above). Therefore the five models represent the Q9LZP7 / At3g62430 sequence, not the 448-aa Q8LFV3 CDF3 sequence.

| Database structure ID | Rank | PDB filename | Mean pLDDT | pTM |
|---:|---:|---|---:|---:|
| 41 | 1 | `CDF3_8413b_unrelaxed_rank_001_alphafold2_ptm_model_4_seed_000.pdb` | 84.16 | 0.84 |
| 42 | 2 | `CDF3_8413b_unrelaxed_rank_002_alphafold2_ptm_model_1_seed_000.pdb` | 83.06 | 0.82 |
| 43 | 3 | `CDF3_8413b_unrelaxed_rank_003_alphafold2_ptm_model_3_seed_000.pdb` | 81.68 | 0.82 |
| 44 | 4 | `CDF3_8413b_unrelaxed_rank_004_alphafold2_ptm_model_2_seed_000.pdb` | 79.94 | 0.81 |
| 45 | 5 | `CDF3_8413b_unrelaxed_rank_005_alphafold2_ptm_model_5_seed_000.pdb` | 78.53 | 0.80 |

Per-rank score JSON files contain 437 pLDDT values and pTM; the recorded mean pLDDT values above agree with both their pLDDT arrays and the PDB C-alpha B-factor means. The suite also contains `CDF3_8413b_predicted_aligned_error_v1.json` with a 437-by-437 predicted-aligned-error matrix and `max_predicted_aligned_error=31.09375`, plus PAE and pLDDT PNGs. These confidence values describe predictions for the Q9LZP7 sequence; they do not establish CDF3 identity.

**INCONSISTENT — association validation gap:** The structure importer checks that the CSV query sequence exactly matches *a* sequence in `protein_sequences` and checks PDB residue count against query length. It then uses the suite's hard-coded TF ID. It does not confirm that the matching sequence accession is the canonical accession for the named TF. Here, that sequence concordance check passed because the wrong sequence had already been imported and associated with TF 5.

**VERIFIED — authoritative AlphaFold DB distinction:** AlphaFold Protein Structure Database's UniProt-keyed endpoint for Q9LZP7 identifies gene At3g62430 and a 437-aa sequence. Its separate Q8LFV3 endpoint identifies gene CDF3, a 448-aa sequence, with global pLDDT 54.38 (DB model `AF-Q8LFV3-F1`, version 6). The local `CDF3_8413b` suite is a locally generated ColabFold rank set, not the AlphaFold DB Q8LFV3 model. The external Q8LFV3 model provides a canonical-identity reference; it does not substitute for validating or replacing local files.

## 5. STRING and FunCoup interaction associations

**VERIFIED — STRING focal identity:** The local original source package is `STRING database information-20261008T053421Z-1-001/STRING database information/CDF3/`. Its `string_coordinates_11_nodes.tsv` marks `CDF3`, identifier `3702.Q8LFV3`, as the red focal node. Its annotations row describes Cyclic dof factor 3 and lists locus AT3G47500. Its interaction TSV records the focal CDF3 node as Q8LFV3. This is consistent with authoritative UniProt, NCBI and the CDF3 biological identity.

The STRING importer maps the `CDF3` directory to TF ID 5, identifies the red focal node from the coordinates TSV, then records direct partners and score components. The database stores partners/source file but not a focal UniProt field per interaction. The source directory and importer map link the records to TF 5; the source TSV independently establishes that the focal protein was Q8LFV3, not Q9LZP7. This is a distinction between the CDF3 interaction network and the incorrect sequence/structure identifier.

The ten database interactions for TF 5 are all `STRING`. Their partner and score fields match the direct CDF3 edges in the source TSV:

| Partner | UniProt | Combined | Experimental | Database | Text mining | Coexpression |
|---|---|---:|---:|---:|---:|---:|
| ADO3 | Q9C9W9 | 0.789 | 0.462 | 0.000 | 0.625 | 0.000 |
| MEE13.8 | F4K1G7 | 0.696 | 0.000 | 0.000 | 0.630 | 0.214 |
| F22K20.6 | O49282 | 0.688 | 0.000 | 0.000 | 0.688 | 0.000 |
| F2N1.33 | F4JI18 | 0.686 | 0.045 | 0.000 | 0.685 | 0.000 |
| APRR9 | Q8L500 | 0.671 | 0.000 | 0.000 | 0.372 | 0.499 |
| COL5 | Q9FHH8 | 0.634 | 0.000 | 0.000 | 0.541 | 0.236 |
| IDD11 | Q9LRW7 | 0.630 | 0.059 | 0.097 | 0.600 | 0.000 |
| CCA1 | P92973 | 0.627 | 0.000 | 0.000 | 0.444 | 0.358 |
| JAL41 | Q9FGC5 | 0.623 | 0.000 | 0.000 | 0.623 | 0.000 |
| APRR7 | Q93WK5 | 0.605 | 0.000 | 0.000 | 0.402 | 0.367 |

These are STRING combined and channel scores, not measurements proving direct physical binding. In UniProt's Q8LFV3 record, the CDF3–ADO3 interaction is also annotated with two experiments (PubMed 16002617); this supports at least that partner association independently of the local network.

**VERIFIED — FunCoup:** No FunCoup interaction rows are associated with TF ID 5. The source-package parser selects FunCoup only for the `OsDOF18` directory; CDF3 uses its STRING TSV. Do not describe the ten CDF3 rows as FunCoup.

## 6. Confirmed findings and remaining uncertainty

| Classification | Finding |
|---|---|
| **VERIFIED** | The TF record, plant, family and paper association identify the intended subject as Arabidopsis cyclic DOF factor 3. |
| **VERIFIED** | Authoritative identity for this CDF3 is UniProt Q8LFV3, At3g47500, NCBI Gene 823904, taxon 3702, 448 aa. |
| **INCONSISTENT** | The curated workbook, TF identifier row, sequence record and source FASTA use Q9LZP7, which authoritative UniProt identifies as F-box protein At3g62430, 437 aa. |
| **INCONSISTENT** | All five local ColabFold structures reproduce the Q9LZP7/At3g62430 sequence but are linked and labeled as CDF3/TF 5. Their excellent sequence-level import concordance confirms only that the model matches the wrong sequence input. |
| **VERIFIED** | The local STRING CDF3 network's focal identifier is Q8LFV3; the ten TF 5 interaction rows are from the correct CDF3 network. No CDF3 FunCoup rows are present. |
| **NOT VERIFIED** | Whether the original workbook's Q9LZP7 was an author-provided mistake, an earlier curation error, or a deliberate but undocumented cross-reference. The repository has no source correspondence explaining it. |
| **NOT VERIFIED** | Whether every STRING association is experimentally supported. STRING combined scores include evidence channels and should not be read as direct-binding proof. |
| **REQUIRES EXTERNAL CONFIRMATION** | Owner approval of the corrected canonical identifier and sequence source before any data migration or replacement. The authoritative identity evidence is strong, but this phase does not change project data. |

## 7. Recommended corrective actions for a future approved phase

1. Keep the current database, FASTA and structure artifacts unchanged until the owner authorizes a correction.
2. Confirm and document Q8LFV3 / At3g47500 as the canonical identifier for TF ID 5, retaining Q9LZP7 only if there is a separate, explicitly justified biological relationship (none was found in the inspected records).
3. Obtain the Q8LFV3 sequence from a recorded authoritative source/version and verify its accession, gene locus, organism, sequence length, and checksum before importing.
4. Rebuild or obtain structure predictions from that verified Q8LFV3 sequence; do not relabel the existing 437-aa Q9LZP7 PDBs. Preserve model provenance and confidence files and distinguish local ColabFold predictions from AlphaFold DB downloads.
5. Keep the existing STRING network only after preserving the Q8LFV3 focal accession in normalized provenance; verify its partner mapping and score semantics. Do not create FunCoup claims for this TF without a source dataset.
6. Strengthen import validation: reconcile the FASTA accession/header against the canonical TF identifier, require the structure-suite accession/sequence to match that TF's approved sequence, and fail loudly on conflicting identifiers rather than treating filename or length concordance as biological verification.
7. After an approved data correction, re-run read-only sequence/structure/network consistency checks and API/frontend verification. Runtime endpoint testing remains a separate task and was not performed here.

## 8. Authoritative external references

All URLs below were accessed on **2026-11-25**. Record payloads may change; preserve retrieval date with any later data import.

| Source | Evidence used | URL |
|---|---|---|
| UniProt Q9LZP7 JSON | F-box protein At3g62430; locus; organism; 437-aa sequence; GeneID and RefSeq cross-references | https://rest.uniprot.org/uniprotkb/Q9LZP7.json |
| UniProt Q9LZP7 FASTA | Accession-labelled sequence and header match the local FASTA | https://rest.uniprot.org/uniprotkb/Q9LZP7.fasta |
| UniProt Q8LFV3 flat file | Reviewed CDF3 entry, DOF3.3 name, locus At3g47500, RefSeq/TAIR/STRING cross-references, annotated ADO3 interaction | https://rest.uniprot.org/uniprotkb/Q8LFV3.txt |
| UniProt Q8LFV3 FASTA | CDF3 accession-labelled 448-aa sequence | https://rest.uniprot.org/uniprotkb/Q8LFV3.fasta |
| UniProt search by CDF3 and taxon 3702 | Distinguishes CDF3_ARATH Q8LFV3 from the separate acronym/alias result | https://rest.uniprot.org/uniprotkb/search?query=%28gene%3ACDF3%29%20AND%20%28organism_id%3A3702%29&format=tsv&fields=accession%2Cid%2Cprotein_name%2Cgene_names%2Corganism_name%2Clength%2Csequence |
| UniProt search by At3g47500 and taxon 3702 | Direct locus-to-CDF3 accession mapping | https://rest.uniprot.org/uniprotkb/search?query=%28gene%3AAt3g47500%29%20AND%20%28organism_id%3A3702%29&format=tsv&fields=accession%2Cid%2Cprotein_name%2Cgene_names%2Corganism_name%2Clength |
| NCBI Gene 823904 | CDF3 official name, At3g47500 alias, species and taxon | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gene&id=823904&retmode=json |
| NCBI Gene search | Resolved At3g47500 to Gene ID 823904 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gene&term=At3g47500%5BGene%20Name%5D%20AND%20Arabidopsis%20thaliana%5BOrganism%5D&retmode=json |
| AlphaFold DB Q9LZP7 prediction API | Q9LZP7's identity as At3g62430; 437-aa model sequence and coordinates/metrics links | https://alphafold.ebi.ac.uk/api/prediction/Q9LZP7 |
| AlphaFold DB Q8LFV3 prediction API | Canonical CDF3 model AF-Q8LFV3-F1; 448-aa sequence; global pLDDT and PAE links | https://alphafold.ebi.ac.uk/api/prediction/Q8LFV3 |
| DOI for linked CDF3 stress paper | Paper reference stored with TF ID 5 | https://doi.org/10.1111/pce.12894 |

## 9. Integrity and stop condition

- The canonical database was accessed read-only; no database contents or schema were changed.
- Original FASTA, PDB, score, PAE, STRING, workbook, application and configuration files were read only.
- No import scripts, migrations, tests, or backend services were run.
- No Git staging, unstaging, commit, push, reset, stash, or discard operation was performed.
- The requested audit report is the only file created for this task.

**Stop:** No correction or runtime API verification was performed. Wait for owner review and explicit approval before changing biological records or proceeding to a subsequent phase.
