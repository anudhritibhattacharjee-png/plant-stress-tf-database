# Phase 9C.1 - CDF3 Q8LFV3 Structure Regeneration Preparation

**Date:** 2026-12-01
**Scope:** Read-only preparation for a future approved CDF3 Q8LFV3 structure-prediction phase.

## Executive summary

**INPUT FASTA: NOT VERIFIED / MISSING.** `CDF3_Q8LFV3_colabfold_input.fasta` is not present in the current repository. The corrected 448-aa Q8LFV3 FASTA and the repository's named remediation reports are therefore not available as local phase artifacts. Do not use `CDF3.txt` or `CDF3_8413b.csv` as replacements.

**LOCAL COLABFOLD: UNAVAILABLE.** Python 3.14.6 is present on Windows, but the `colabfold_batch` command and the `colabfold`, `jax`, and `torch` Python modules are not available. No NVIDIA/CUDA device was detected by `nvidia-smi`, and no GPU was available in WSL. Local ColabFold prediction is not recommended for this phase. Google Colab is the fallback, subject to its runtime/GPU availability.

**TEST FAILURE: CURRENT TARGETED TEST PASSES; ORIGINAL FULL-RUN FAILURE IS NOT RECOVERABLE FROM CURRENT ARTIFACTS.** The targeted `test_sequence_to_structure_residue_concordance` test passed in 0.32 seconds. It used a temporary copy of `phytostress.db`, not the production database. No saved pytest traceback or log for the earlier full-run failure was found, so the exact prior assertion/exception cannot be established.

**PRODUCTION DATABASE: UNCHANGED.** `phytostress.db` remains SHA-256 `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`, with SQLite integrity `ok`. The current database has not been remediated in this checkout: TF 5 still points to Q9LZP7 and has a 437-aa sequence and old structure records.

## 1. Documentation and repository-state reconciliation

The requested prior reports were checked by exact filename:

- `docs/phase9A2_cdf3_biological_identity_and_provenance_audit.md` - not found.
- `docs/phase9A2_cdf3_biological_identity_audit.md` - present and covers the prior biological discrepancy.
- `docs/phase9A3_cdf3_corrective_action_plan.md` - not found.
- `docs/phase9B1_cdf3_remediation_preparation.md` - not found.
- `docs/phase9B2_cdf3_database_remediation_report.md` - not found.
- `docs/phase9C1_cdf3_structure_regeneration_preparation.md` - not found before this report.

This repository state therefore does **not** contain evidence that the approved sequence/remediation phase was completed. The Phase 9A.2 audit and the direct database check show that TF 5 remains associated with Q9LZP7. The Phase 9C.1 task treats the user's established target identity as the planned corrected identity, but it does not infer that the repository already contains the correction.

## 2. Existing input FASTA verification

The exact file `CDF3_Q8LFV3_colabfold_input.fasta` was not found.

The repository contains only:

- `FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/CDF3.txt`
- `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/CDF3_8413b.csv`

The present `CDF3.txt` is Q9LZP7/At3g62430, 437 aa. It must not be reused for Q8LFV3.

For a future file, all of the following checks must pass before any prediction:

1. Header contains `Q8LFV3`, `CDF3`, `At3g47500`, and *Arabidopsis thaliana*.
2. Sequence length is exactly 448 amino acids.
3. Sequence is the standard 448-aa Q8LFV3 sequence.
4. Normalized sequence SHA-256 is `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`.
5. The sequence matches the approved TF 5 database record after remediation.
6. No whitespace or header-only characters enter the normalized sequence.

The approved checksum must be reproduced from the normalized FASTA sequence, not from the raw file bytes, because line wrapping and headers affect raw-file hashes.

**Decision:** Stop. A missing input file is a blocker for generating the CDF3 Q8LFV3 structures. Do not synthesize or silently rename an existing file for this phase.

## 3. Local ColabFold environment assessment

### Windows

- Python: `3.14.6`
- `colabfold_batch`: not found
- `colabfold` module: not found
- `jax` module: not found
- `torch` module: not found
- NVIDIA `nvidia-smi`: not found
- CUDA: not detected
- Compatible GPU: not detected
- Visible physical memory: approximately 11.6 GB
- Free physical memory: approximately 4.26 GB
- C: total: 199.4 GB
- C: free: 55.59 GB

### WSL Ubuntu

- Python: `3.14.4`
- `colabfold_batch`: not found
- NVIDIA command/GPU: not detected
- Memory: approximately 5.6 GB visible
- C: free on `/mnt/c`: approximately 56 GB
- WSL root: approximately 237 GB free
- Network reachability: GitHub API HTTP 200

The public ColabFold MSA server may be reachable, but that is insufficient for local structure prediction because no CUDA/JAX/GPU setup is available. A local CPU-only ColabFold install is not a practical or appropriate execution path for this model and would require software installation, package compatibility work, model downloads and substantial resources.

**Local execution conclusion:** Not possible with the current inspected environment. No package, model, CUDA or runtime installation was attempted.

## 4. Recommended prediction environment

Use Google Colab with a GPU runtime, or an owner-approved WSL/Windows environment after a separate software-setup approval.

Recommended notebook:

- ColabFold AlphaFold2 batch notebook: `https://colab.research.google.com/github/sokrypton/ColabFold/blob/main/batch/AlphaFold2_batch.ipynb`
- ColabFold README/installation reference: `https://github.com/sokrypton/ColabFold`
- ColabFold current main README was checked on 2026-12-01 and reports ColabFold v1.6.3.

Google Colab setup:

```python
# Run in one Colab Python cell.
# Confirm GPU first:
import torch
print("CUDA available:", torch.cuda.is_available())
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none")

# Installation belongs in Colab only and must not be run in this repository.
!pip install -q "colabfold[alphafold,openmm]"
```

Upload the corrected input file and run:

```python
from google.colab import files
uploaded = files.upload()

# Confirm this exact filename in the runtime after upload.
!colabfold_batch CDF3_Q8LFV3_colabfold_input.fasta \
  CDF3_Q8LFV3_predictions \
  --model-type alphafold2_ptm \
  --num-recycle 3 \
  --num-models 5
```

The option spellings above should be rechecked in the selected ColabFold runtime with:

```bash
colabfold_batch --help
```

Do not remove or override an unsupported option merely to make the command run. If the selected ColabFold version does not provide `--rank`, `--num-recycle`, `--num-models`, or `--model-type`, use the notebook UI controls or another version explicitly supported by that runtime. Preserve unrelaxed PDBs and all JSON/PAE/pLDDT outputs.

Alternative batch-notebook workflow:

1. Open the ColabFold AlphaFold2 batch notebook.
2. Select a GPU runtime.
3. Run the installation/runtime cells.
4. Upload `CDF3_Q8LFV3_colabfold_input.fasta`.
5. Set query type to protein/monomer.
6. Set model type to `alphafold2_ptm`.
7. Set recycles to `3`.
8. Set number of models to `5`.
9. Rank/rerank by pLDDT.
10. Preserve unrelaxed structures and all score/diagnostic files.
11. Download the complete output directory without deleting or overwriting repository state.

## 5. Backend test-failure investigation

### Target test source

`backend/tests/test_alphafold_import.py`, function `test_sequence_to_structure_residue_concordance`, uses:

```python
matched_seq = next((seq for seq in tf.sequences if seq.sequence_length > 0), None)
...
ca_count == matched_seq.sequence_length
```

The assertion is in `backend/tests/test_alphafold_import.py` around line 109. It compares C-alpha atom count in each PDB against the TF's first positive sequence length.

### Current result

The targeted test was run once:

```text
pytest -q backend/tests/test_alphafold_import.py::test_sequence_to_structure_residue_concordance
1 passed in 0.32 seconds
```

### Temporary database behavior

`backend/tests/conftest.py` copies the active database to a temporary directory and sets `DATABASE_URL` to that copy before importing the application. `application_engine.url.database` is checked and must not resolve to the production database. The test fixture `db_session` in `test_alphafold_import.py` uses `SessionLocal` and is therefore attached to the temporary copied database.

No production database modification occurred.

### Exact prior failure

No original full-run traceback, pytest log or shell transcript was found in the repository or session artifacts. The exact assertion value, file, and exception for the reported prior full-run failure are **NOT VERIFIED** and must not be invented.

### Relationship to CDF3 remediation

In the current repository, the test passes because TF 5 remains 437 aa and each CDF3 PDB is 437 residues. After an approved CDF3 remediation, the sequence would become 448 aa while old PDB ranks 41-45 remain 437 residues until replaced. That sequence-length mismatch would make this test fail unless the old structures are removed or replaced and the temporary database is updated.

This is a remediation-related genuine test regression if the sequence and structure records become inconsistent. It is not an application-code failure; it is a data-coherence assertion. It is not evidence of a current pre-existing failure, because the exact targeted test passed with the current data.

## 6. Existing structure inventory

The old CDF3 suite is:

- Directory: `AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b`
- Model type: local ColabFold `AlphaFold2-ptm`
- Input length: 437 aa
- Input sequence identity: Q9LZP7 / At3g62430
- Rank count: 5
- Rank/pLDDT values: 84.16, 83.06, 81.68, 79.94, 78.53
- pTM values: 0.84, 0.82, 0.82, 0.81, 0.80
- PAE maximum: 31.09375
- PAE matrix: 437 x 437
- PDB rank files: 5
- Local generated log: `log.txt`
- CSV input: `CDF3_8413b.csv`
- PDB, PAE, pLDDT, coverage and JSON score files: present

The database structure table has no dedicated recomputation-status field. The current database rows 41-45 have `validation_status="Computed"`; no `Pending Recomputation` value is present in this checkout. The old data must not be re-described as pending or valid CDF3 material merely because the task is being prepared.

## 7. Recommended prediction settings

The settings for a future Q8LFV3 run should be:

| Setting | Recommendation |
|---|---|
| Input | A verified 448-aa Q8LFV3 FASTA |
| MSA | Public ColabFold MSA service, or approved offline databases |
| Model type | `alphafold2_ptm` |
| Recycles | `3` |
| Models | `5` |
| Ranking | pLDDT |
| Relaxation | Preserve unrelaxed structures; separate approved relaxation step if needed |
| Output | Five unrelaxed PDB or CIF structures, JSON score metadata, PAE, pLDDT/coverage plots |
| Provenance | Record sequence source, accession, checksum, ColabFold version, runtime, seed/model identity and date |

The settings follow the available ColabFold README and the old run's proven AlphaFold2-PTM pattern. The exact option names remain runtime-dependent. `--help` from the selected ColabFold version is authoritative.

## 8. Expected output inventory

A future output directory should contain, depending on selected ColabFold version:

- 5 unrelaxed model coordinate files (`.pdb` or `.cif`)
- 5 ranking/score JSON files
- PAE JSON or PNG data
- pLDDT JSON data or confidence arrays
- pLDDT PNG/plot
- PAE PNG/plot
- Coverage/other MSA plots if generated
- MSA/A3M files if retained
- A run log with ColabFold version and runtime/GPU details
- Optional relaxed structures if relaxation is explicitly enabled
- Ranking information used to assign ranks 1-5

The output directory should use a distinct new model identifier, for example `CDF3_Q8LFV3_...`, to prevent accidental reuse of `CDF3_8413b`.

## 9. Structure validation criteria

Before any future database import:

1. PDB/CIF parser validation succeeds and ATOM records exist.
2. Each coordinate chain contains exactly 448 residues.
3. The reconstructed C-alpha sequence is identical to the approved Q8LFV3 normalized sequence.
4. No extra chain or C-alpha sequence divergence remains unexplained.
5. Missing residues are reported explicitly.
6. Chain and residue numbering are coherent.
7. All coordinate files have the expected rank and no filename collisions.
8. The pLDDT array length is 448 and mean pLDDT is in `[0,100]`.
9. pTM is parsed and kept separate from mean pLDDT.
10. PAE is 448 x 448 if matrix data are complete.
11. PAE maximum and dimensions are recorded.
12. Rank 1 is the model selected by the stated pLDDT ranking rule.
13. Model accession is Q8LFV3, gene At3g47500, and organism *Arabidopsis thaliana*.
14. The run provenance identifies the exact input checksum and ColabFold version.
15. Each structure is marked as a prediction, not an experimentally determined structure.

The local PDB B-factor field can confirm per-residue pLDDT, but the ColabFold JSON score and PDB metadata should agree within rounding.

## 10. Database integration strategy

The current `protein_structures` model uses:

- TF foreign key `tf_id`
- `model_identifier`
- `structure_type`
- `rank_num`
- PDB and diagnostic-image paths
- `mean_plddt`
- `template_homolog`
- `validation_status`
- `notes`

The `/api/structures` and `/api/transcription-factors/{tf_id}/structures` routes expose structure metadata and confidence fields but exclude PDB/image paths in `ProteinStructureOut`.

For an approved future integration:

1. Refrain from importing until CDF3 sequence Q8LFV3 and the five coordinate files pass every validation criterion.
2. Replace or remove the old TF 5 rows 41-45 rather than editing their biological meaning in place.
3. Assign a unique Q8LFV3 model identifier.
4. Set TF 5 and accession provenance consistently with the corrected TF record.
5. Set `structure_type="AlphaFold2"` only if it accurately describes the prediction pipeline.
6. Set rank numbers 1-5 according to pLDDT ranking.
7. Set `mean_plddt` from each score JSON.
8. Preserve pTM in `notes` or add a separate schema field only through an approved implementation phase.
9. Store relative PDB/PAE/pLDDT/coverage paths.
10. Set a status such as `Verified` or `Computed` only according to an explicit approved status policy; do not continue to show old records as valid CDF3 structures.
11. Update/import only after copying and checksum-verifying the source outputs.
12. Re-run the residue-concordance test against the temporary test database.
13. Verify `/api/transcription-factors/5/structures`, `/api/structures?tf_id=5`, and `/api/transcription-factors/5/full`.

Do not let the public API continue to serve rows 41-45 as CDF3 structures while the old Q9LZP7 PDBs are still present.

## 11. Risks and unresolved issues

1. The expected CDF3 448-aa Q8LFV3 input FASTA is missing.
2. The named 9A.3/9B.1/9B.2 reports are missing, so no repository-local remediation handoff exists.
3. The current production database is still Q9LZP7/Q9LZP7-sequence backed, contrary to the stated established remediation status.
4. The old 437-aa PDB chain concordance test passes; the new 448-aa sequence will expose it as stale until replaced.
5. Local ColabFold/CUDA is unavailable.
6. Google Colab GPU availability and exact runtime package version are not established.
7. ColabFold MSA server/output behavior should be confirmed by `--help` and a small approved run.
8. The original full-backend-test failure log is unavailable.
9. PDB/CIF choice, relaxation, rank selection and status semantics require implementation approval.

## 12. Exact next execution steps

When the owner authorizes Phase 9C.2:

1. Transfer or restore `CDF3_Q8LFV3_colabfold_input.fasta` into the repository or a temporary external staging location.
2. Verify its 448-aa normalized sequence and SHA-256 `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`.
3. Open the ColabFold AlphaFold2 batch notebook in a GPU runtime.
4. Confirm GPU availability and ColabFold version.
5. Upload the verified FASTA.
6. Set `alphafold2_ptm`, 3 recycles, 5 models, pLDDT ranking.
7. Run prediction and download all output artifacts.
8. Validate sequence, residue coverage, pLDDT, pTM, PAE, rank order and checksum provenance.
9. Use a separate approved database/import phase to replace old structures 41-45.
10. Re-run targeted and relevant full tests only against temporary databases.
11. Verify API structure fields and preserve the production database hash until a later approved data change.

The approved sequence checksum in the task text should be verified exactly before execution: `f54212e7c5abb7749f56cb6e5272bc731666197f91d5efc17506e427de7c4b90`.

## 13. External references

Accessed 2026-12-01:

- ColabFold README and v1.6.3 installation guidance: https://github.com/sokrypton/ColabFold
- ColabFold AlphaFold2 batch notebook: https://colab.research.google.com/github/sokrypton/ColabFold/blob/main/batch/AlphaFold2_batch.ipynb

## 14. Git and repository integrity

This phase created only `docs/phase9C1_cdf3_structure_regeneration_preparation.md`.

No database record, source file, PDB, PAE, pLDDT, JSON, FASTA, backend, frontend, import script, environment variable or migration was modified.

No prediction was generated, no package was installed, no model was downloaded, no service was started, and no Git staging/commit/reset/stash operation was performed.

The repository's pre-existing staged, unstaged and untracked changes remain. The targeted pytest run copied the production database to a temporary location and passed; it did not change `phytostress.db`.
