# Phase 9A.1 — Composite API Runtime Verification

**Date:** 2026-11-25  
**Scope:** Read-only verification of the CDF3 (TF ID 5) profile flow and composite API response.

## Executive summary

**NOT VERIFIED THROUGH RUNTIME.** The backend was not listening on port 8000 in either Windows or WSL Ubuntu. A GET request to `http://127.0.0.1:8000/api/transcription-factors/5/full` was refused, so no complete response JSON was obtained and the composite endpoint could not be compared at runtime with the individual endpoints. No service was started, in accordance with the Phase 9A.1 instructions.

**VERIFIED THROUGH STATIC CODE INSPECTION** and read-only database queries: the React profile requests `/api/transcription-factors/5/full`; the FastAPI route serializes the TF and its related records through `TFFullOut`. The current database contains one CDF3 sequence, five AlphaFold2 structures and ten STRING interactions. The sequence length column agrees with the stored sequence's measured length (437), but the FASTA header identifies the sequence as an F-box protein At3g62430, not CDF3. This is a material provenance/identity discrepancy requiring scientific verification before the sequence is treated as CDF3 data.

The current `backend/.env` contains `CORS_ORIGINS=["*"]`, which the configuration validator rejects. This is a likely startup blocker if the application loads that file, but no startup was attempted, so it is not established as the cause of the absent listener. The environment file and all application/configuration/database files were left unchanged.

## 1. Runtime verification

### VERIFIED THROUGH RUNTIME

- Port 8000 was not listening on Windows or WSL Ubuntu.
- WSL could access the workspace at `/mnt/c/Users/abc/.copilot/repos/copilot-worktrees/plant-stress-tf-database/anudhritibhattacharjee-png-animated-spoon`.
- WSL reported Python 3.14.4; the earlier temporary Linux virtual environment at `/tmp/phyto-linux-venv` was not present.
- The attempted read-only GET to `http://127.0.0.1:8000/api/transcription-factors/5/full` failed with **connection refused**.
- No HTTP status or body was returned. Consequently, no live JSON response, live missing/null/empty-array behavior, endpoint-to-endpoint comparison, or frontend rendering against this response is verified.
- No backend or frontend service was started.

### NOT VERIFIED

- Any response from the composite endpoint or its individual TF-scoped endpoints.
- Whether SQLAlchemy serialization completes successfully against the current running service environment.
- Runtime values, JSON nulls, omitted fields, or empty arrays.
- Frontend display of the current live CDF3 record.

## 2. Current frontend-to-backend request flow

**VERIFIED THROUGH STATIC CODE INSPECTION**

1. `frontend/src/pages/TranscriptionFactorProfile.jsx` obtains the profile through `getTranscriptionFactorProfile(numericId, { signal })`.
2. `frontend/src/services/atlasApi.js` calls `/transcription-factors/${encodeURIComponent(tfId)}/full`.
3. `frontend/src/services/apiClient.js` uses `VITE_API_BASE_URL` when configured and otherwise prefixes requests with `/api`. The Vite development proxy forwards `/api` to `http://127.0.0.1:8000`.
4. `backend/app/routers/transcription_factors.py` defines `GET /{tf_id}/full`, returning 404 for an unknown TF and otherwise validating the ORM object as `TFFullOut`.
5. `backend/app/schemas/transcription_factors.py` nests plant, family, identifiers, stresses, papers, targets, pathways, sequences, structures and interactions in that response. SQLAlchemy relationships supply those fields; this route does not specify eager-loading options.

The public nested schema fields are:

- **Sequence:** `id`, `tf_id`, `accession`, `fasta_header`, `sequence`, `sequence_length`, `molecular_weight`, `source_filename`, `validation_status`, `provenance`, `created_at`.
- **Structure:** `id`, `tf_id`, `model_identifier`, `structure_type`, `rank_num`, `mean_plddt`, `template_homolog`, `validation_status`, `notes`, `created_at`.
- **Interaction:** `id`, `tf_id`, `partner_name`, `partner_uniprot`, `combined_score`, `experimental_score`, `database_score`, `textmining_score`, `coexpression_score`, `source_database`, `validation_status`, `notes`, `created_at`.

The structure output does not include PDB, PAE-image, pLDDT-image or coverage-image paths. The interaction output does not include `source_file`, `string_image_path` or `cytoscape_image_path`. The sequence output **does** include `source_filename`; for CDF3 the value is only the basename `CDF3.txt`, not a directory path.

## 3. Read-only database snapshot for CDF3

The following values were obtained directly from `phytostress.db` using a read-only SQLite connection and `PRAGMA query_only=ON`. They are **database observations, not an API response**.

| Record group | Current database values |
|---|---|
| Transcription factor | ID 5, name `CDF3`, regulatory effect `Positive`, dataset `curated_excel`, marked verified |
| Plant / family | *Arabidopsis thaliana* / `DOF / Cycling DOF Factor (CDF)` |
| Identifier | One primary, verified UniProtKB identifier: `Q9LZP7` |
| Stress associations | Drought, Cold and Osmotic stress (all Abiotic; each association is recorded as Positive) |
| Paper | One paper: “Multifaceted role of cycling DOF factor 3 (CDF3) in the regulation of flowering time and abiotic stress responses in Arabidopsis.”, 2017, DOI `10.1111/pce.12894` |
| Target genes | CBF, DREB2A, ZAT10 and ZAT12 |
| Pathways | Osmoprotection; Oxidative-stress metabolism |
| Protein sequences | One row, ID 9 |
| Protein structures | Five rows, IDs 41–45 |
| Protein interactions | Ten rows, IDs 101–110; all `STRING`, no CDF3 FunCoup rows |

### Sequence record and identity warning

The single sequence row has accession `Q9LZP7`, source filename `CDF3.txt`, validation status `Verified`, provenance `Parsed directly from source FASTA file`, sequence length 437 and molecular weight 49,899.27 Da. Independently measuring the stored sequence gives 437 residues, so the length field agrees with the sequence content.

The stored FASTA header is:

```text
>sp|Q9LZP7|FB216_ARATH F-box protein At3g62430 OS=Arabidopsis thaliana OX=3702 GN=At3g62430 PE=2 SV=1
```

The header annotation does not match the record's CDF3 name. Static inspection of `scripts/importers/import_fasta.py` shows that `CDF3.txt` is explicitly mapped to TF ID 5 and accession `Q9LZP7` under the filename-stem rule. The mapping and `Verified` label therefore do not resolve the header mismatch. Confirm the accession, gene locus, FASTA source and structure-to-sequence correspondence against authoritative biological records before presenting this sequence as CDF3.

### AlphaFold2 records

All five rows have `structure_type=AlphaFold2`, model identifier `CDF3_8413b`, validation status `Computed`, and `template_homolog=null`.

| Rank | Row ID | Mean pLDDT | `notes` value (pTM is text, not a separate response field) |
|---:|---:|---:|---|
| 1 | 41 | 84.16 | `Rank 1 model; pTM=0.84; ColabFold AlphaFold2-ptm prediction suite` |
| 2 | 42 | 83.06 | `Rank 2 model; pTM=0.82; ColabFold AlphaFold2-ptm prediction suite` |
| 3 | 43 | 81.68 | `Rank 3 model; pTM=0.82; ColabFold AlphaFold2-ptm prediction suite` |
| 4 | 44 | 79.94 | `Rank 4 model; pTM=0.81; ColabFold AlphaFold2-ptm prediction suite` |
| 5 | 45 | 78.53 | `Rank 5 model; pTM=0.80; ColabFold AlphaFold2-ptm prediction suite` |

These are static database values. The response schema exposes `mean_plddt` and `notes`; it has no separate pTM property. The stored filesystem-related structure paths are excluded from `ProteinStructureOut`.

### STRING interactions

The current ten CDF3 interaction rows are all STRING records. The table shows stored partner identifiers and score fields; it does not represent a runtime response.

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

The importer reads STRING's `combined_score` and the experimental, database, text-mining and coexpression component columns as distinct values. The same importer maps FunCoup `PPV` to `combined_score` and leaves those STRING component fields null for FunCoup rows. The CDF3 records inspected here are STRING only. Do not interpret the combined score as a probability without source-specific scientific context.

## 4. Missing, null and empty-array handling

**NOT VERIFIED THROUGH RUNTIME.** Because no HTTP response was available, it is not possible to say which fields the endpoint actually emits as `null`, omits, or emits as empty arrays.

**STATIC DATABASE OBSERVATIONS:** each of the CDF3 collection relationships listed in the database snapshot has at least one associated record, so the database does not predict an empty array for those collections. Several nullable database values are actually null, including TF `notes`, family `description`, stress `category`, paper `authors` and `pubmed_id`, target descriptions/evidence, pathway type/notes, and structure `template_homolog`. Those are database values, not verified JSON serialization results.

## 5. Score and source-field interpretation

**VERIFIED THROUGH STATIC CODE INSPECTION:** `source_database` distinguishes STRING from FunCoup. For STRING, `combined_score` is read from the STRING combined-score column, while the component fields are populated from the corresponding source columns. For FunCoup, importer code maps `PPV` to `combined_score` and sets STRING component fields to null. The response schema exposes `source_database` and those score fields but omits source-file and network-image paths.

For the CDF3 database rows, `combined_score` spans 0.605–0.789. The frontend and backend's current field names do not make a FunCoup PPV and STRING combined score interchangeable scientific measures; the UI should retain source-specific labeling and interpretation.

## 6. Startup conditions and safe commands

**VERIFIED THROUGH STATIC CODE INSPECTION:** `backend/app/config.py` loads `backend/.env` and rejects wildcard CORS origins. The current `backend/.env` contains `CORS_ORIGINS=["*"]`; `_validate_origin` raises `ValueError` for `*`. The same file is already staged for deletion in the pre-existing Git state, but it remains present in the working directory. This task did not alter either state.

The backend's development defaults point to the root `phytostress.db`. `backend/app/main.py` registers the API and middleware; `backend/app/database.py` creates the SQLAlchemy engine but does not create tables at import time. No startup attempt was made, so no additional dependency or startup failure was established. The absent port listener itself does not prove why the backend was not running.

The following Ubuntu commands are for use **only after explicit owner approval to start the service**. They create an isolated virtual environment under `/tmp`, use the existing root database, and override the invalid CORS value only in the process environment; they do not edit `.env` or project configuration. Starting the API is still not guaranteed to be strictly read-only at the SQLite connection layer, although the requested profile GET route is a read operation and the route has no write operation.

```bash
cd '/mnt/c/Users/abc/.copilot/repos/copilot-worktrees/plant-stress-tf-database/anudhritibhattacharjee-png-animated-spoon'
python3 -m venv /tmp/phyto-phase9a1-venv
source /tmp/phyto-phase9a1-venv/bin/activate
python -m pip install -r backend/requirements.txt
export ENVIRONMENT=development
export DEBUG=true
export DATABASE_URL='sqlite:////mnt/c/Users/abc/.copilot/repos/copilot-worktrees/plant-stress-tf-database/anudhritibhattacharjee-png-animated-spoon/phytostress.db'
export CORS_ORIGINS='http://127.0.0.1:4173,http://localhost:4173'
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers
```

After an approved service start, this read-only request can capture and pretty-print the complete composite response to a temporary file outside the repository:

```bash
curl --fail --silent --show-error \
  'http://127.0.0.1:8000/api/transcription-factors/5/full' \
  | tee /tmp/cdf3-full.json \
  | python -m json.tool
```

The result should then be compared with the accessible individual routes, at minimum `/api/transcription-factors/5`, `/api/transcription-factors/5/sequence`, `/api/transcription-factors/5/structures` and `/api/transcription-factors/5/interactions`. No command above was run.

## 7. Recommended for Phase 9B

1. Verify the CDF3 UniProt accession, gene locus and stored FASTA against authoritative sources; resolve the CDF3/At3g62430 header conflict before displaying this sequence as CDF3.
2. Confirm that AlphaFold model inputs correspond to the verified CDF3 sequence and expose model confidence metrics with clear field meanings. Keep pTM distinct from mean pLDDT.
3. After owner approval to start the backend, capture the complete `/full` JSON and compare it with the individual endpoints. Record which properties are present, explicitly null, omitted or empty arrays.
4. Verify the rendered profile against the live response, including interaction source labels and score definitions. Do not imply that STRING combined scores are probabilities.
5. Treat `source_filename` as a source-file identifier, not a filesystem path. Continue excluding internal structure and interaction paths from public schemas; use a deliberate media-serving design if structure/image assets are later exposed.
6. Preserve explicit loading, empty and API-error states; exercise them during live frontend verification.

## 8. Repository and data integrity

- No application source, API schema, database records, environment values or configuration files were edited.
- The canonical database was queried read-only. No imports, migrations, tests or service startups were run for this phase.
- No files were staged, unstaged, committed, pushed, reset, stashed or discarded.
- The requested report is the only file created by this phase. All other staged, unstaged and untracked state was pre-existing.

## Final status

**NOT VERIFIED THROUGH RUNTIME.** The CDF3 composite endpoint remains unverified because port 8000 is not running. Static code and read-only database inspection establish the request path and current associated records, but they cannot substitute for the endpoint response. The potential CDF3 sequence identity conflict and the wildcard CORS startup blocker remain outstanding. No service was started; wait for explicit owner approval before runtime verification.
