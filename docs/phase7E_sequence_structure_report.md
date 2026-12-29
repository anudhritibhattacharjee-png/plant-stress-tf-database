# Phase 7E — FASTA Sequence and AlphaFold Structure Integration

## Outcome

The existing transcription-factor profile already used
`GET /api/transcription-factors/{tf_id}/full` to render sequence records and
AlphaFold structure metadata. Phase 7E verified those records against the
original source files, retained the existing profile integration, clarified
that neither structure coordinates nor network images are served, and removed
raw local filesystem paths from public structure and interaction response
schemas after explicit approval.

No biological files, database records, migrations, or dependencies were
changed. No file-serving endpoint or protein viewer was added.

## Sequence integration and verification

The profile obtains sequences from the `sequences[]` field in the full TF
dossier. It displays the API-returned accession, FASTA header, unmodified
sequence string, length, molecular weight, source filename, validation status,
and provenance. The sequence uses a monospace, wrapping, scrollable display
with a copy control. An empty array displays a dedicated unavailable message;
request loading and errors are handled by the existing profile request states.

The original source directory is:

`FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/`

It contains 41 source files. The database has 46 sequence records, linked by
`tf_id` and `source_filename`; multiple TF records can reference the same
source file. Each database sequence was compared with the source file after
the importer's documented normalization (remove the FASTA header where
present, remove whitespace, uppercase). All 46 records matched the source
sequence exactly and their stored lengths matched. No external sequence
retrieval or sequence generation was performed.

Available sequence endpoints are:

- `GET /api/transcription-factors/{tf_id}/full` — used by the profile; embeds
  the associated sequence records.
- `GET /api/transcription-factors/{tf_id}/sequence` — returns the TF's
  sequence records; returns 404 when the TF has no sequence.
- `GET /api/sequences` — paginated sequence records, filterable by `tf_id` or
  accession.
- `GET /api/sequences/{sequence_id}` — one complete sequence record.

The profile continues using the full-dossier endpoint rather than issuing
duplicate sequence requests. The existing sequence response contains the
sequence and provenance fields needed by the page.

## AlphaFold metadata and verification

The original structure directory is:

`AlphaFold -20261008T053401Z-1-001/AlphaFold/`

All 60 database `pdb_file_path` values were checked read-only. Each resolves to
an existing `.pdb` file under the repository's AlphaFold source directory;
none resolves outside the repository. No symlinks were found in the FASTA or
AlphaFold source directories.

The profile shows each structure record separately, using the API-provided
model identifier, structure type, rank, mean pLDDT (when present),
template/homolog, validation status, and notes. The TF association is the
profile's database ID. The structure schema does not associate an accession
with each structure record, so no sequence accession is inferred as a
structure accession. The page renders unavailable states when the TF has no
structure records and displays no fabricated identifiers or quality values.

Available structure endpoints are:

- `GET /api/transcription-factors/{tf_id}/full` — used by the profile; embeds
  the associated structure metadata.
- `GET /api/transcription-factors/{tf_id}/structures` — returns structures
  for one TF, rank-sorted.
- `GET /api/structures` — paginated structure records, filterable by TF,
  rank, and model identifier.
- `GET /api/structures/{structure_id}` — one structure metadata record.

After path redaction, public structure responses contain `id`, `tf_id`,
`model_identifier`, `structure_type`, `rank_num`, `mean_plddt`,
`template_homolog`, `validation_status`, `notes`, and `created_at`. The API
does not provide a public file-format field or structure-file URL.

## File mapping and security assessment

The FASTA and AlphaFold source directories are inside the repository root.
The source-to-database mappings are:

- FASTA: `protein_sequences.source_filename` identifies the source basename;
  `protein_sequences.tf_id` identifies each associated TF.
- AlphaFold: `protein_structures.pdb_file_path` identifies a project-relative
  source file internally; `tf_id`, `model_identifier`, and `rank_num`
  identify its database association.

The read-only source audit covered 344 files across these two source trees:
41 FASTA source files and 60 PDB structure files, plus other existing
AlphaFold inputs and diagnostics. The audit found no missing mapped files,
path escapes, wrong PDB extensions, or symlinks. The source-file manifest
SHA-256 was
`ca91b82a4ebed0a0dd2240afd4fdbd4867dda31da63fc0887bca008506866d1b`
before and after verification.

The backend has no `StaticFiles`, `FileResponse`, or arbitrary file-serving
route. No browser request accepts a filesystem path, and the reviewed API
routes do not open files. The earlier public structure schema exposed
project-relative PDB and diagnostic-image paths (LOW severity); the
interaction schema also exposed source and image paths, including absolute
project paths (MEDIUM severity). Following the user's approval, the output
schemas now omit these path fields from list, detail, TF-specific, and nested
dossier responses. Their storage remains in the existing database for
importer/validator use. The OpenAPI response schemas also omit them.

This removes path disclosure from these public response shapes but does not
implement media delivery. A future record-keyed media endpoint would need
separate approval and should:

1. Accept a database record ID, never a path or filename supplied by the
   browser.
2. Resolve the file path from the database, canonicalize it, and enforce
   containment beneath explicitly approved source roots after symlink
   resolution.
3. Allow only the required biological file type(s), verify regular-file
   status, and return a controlled content type and safe download name.
4. Stream files without exposing internal paths, and return 404/403 for
   unknown records or invalid/out-of-root assets.
5. Add tests for traversal, symlink escape, unexpected extensions, absent
   files, and valid record-to-file mappings.

No such route, media URL, static mount, or file copy was added in Phase 7E.
There is therefore no HTTP PDB download or interactive structure rendering.

## Structure viewer assessment

Two candidates were reviewed using their project documentation and current
package registry metadata:

| Candidate | PDB and React fit | Package/maintenance considerations |
|---|---|---|
| [3Dmol.js](https://3dmol.org/doc/) | Explicit PDB support; its documented ES-module/bundler usage can be wrapped in a React component and fed PDB text fetched from a controlled API URL. | NPM listed version 2.5.5, BSD-3-Clause, and an unpacked package size of about 20.7 MB at review time. It is the smaller candidate for a focused viewer, but still adds WebGL, package and testing overhead. |
| [Mol*](https://molstar.org/docs/v5/) | Modern macromolecular viewer ecosystem with established PDBe/RCSB integrations; suitable for richer structure analysis and PDB workflows. | NPM listed version 5.13.1, MIT, and an unpacked package size of about 84.4 MB at review time. Its larger feature surface and package size are not justified for the current simple profile display. |

3Dmol.js is the better initial fit if a later phase approves controlled PDB
delivery and requests an embedded viewer. The package sizes above are NPM
unpacked package sizes, not measured production bundle contributions. Any
future integration should pin a release, lazy-load the viewer, measure the
production bundle, and test using a verified local fixture plus the approved
file endpoint. No viewer dependency was installed and no file was represented
as visualized.

## Files changed

Created:

- `docs/phase7E_sequence_structure_report.md`

Modified during Phase 7E:

- `backend/app/schemas/structures.py` — made the public output model
  explicitly limited to safe structure metadata.
- `backend/app/schemas/interactions.py` — removed raw source/image path fields
  from the public output model.
- `backend/tests/test_api.py` — verifies path omission in list, detail,
  TF-specific, nested dossier, and OpenAPI response shapes.
- `frontend/src/pages/TranscriptionFactorProfile.jsx` — clarified that
  coordinates and network images are not served.

The schema files were already untracked in the worktree before Phase 7E; they
were not staged by this phase. No package manifests, backend routes, models,
database schemas, migrations, source files, or biological records were
modified. No files were removed.

## Verification

| Check | Result |
|---|---|
| Full backend suite | `90 passed`, `0 failed`, `0 skipped`, `0 errors`; 1,237 warnings. |
| Targeted API suite | `20 passed`; includes structure/interaction path-redaction and OpenAPI checks. |
| Frontend production build | Passed with Vite 8.3.5; 38 modules transformed. |
| Sequence/source comparison | 46 of 46 database sequence records exactly match their source sequence and stored length. |
| Structure mapping | All 60 database PDB paths resolve to existing `.pdb` files beneath the repository AlphaFold source directory. |
| Browser profile | TF ID 3 displayed one sequence and five ranked structures; TF ID 1 showed separate no-sequence and no-structure states. |
| Copy sequence | Browser clipboard test shim received the exact 225-character displayed sequence. |
| Dashboard and catalogue | Both loaded after API response redaction; dashboard totals and TF catalogue records remained API-backed. |
| API and OpenAPI redaction | Structure PDB/diagnostic paths and interaction source/image paths are absent from public output and schemas. |
| Source integrity | 344-file source manifest hash matched before/after; original FASTA/PDB assets were not changed. |
| Prototype integrity | `frontend/prototype-reference/index.html` SHA-256 remains `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`. |
| Database integrity | SHA-256 and all 17 table counts matched the pre-test baseline. |
| `git diff --check` | Passed. |

Production database SHA-256 before and after:

`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

| Table | Rows |
|---|---:|
| `alembic_version` | 1 |
| `import_audits` | 1 |
| `pathways` | 110 |
| `plants` | 30 |
| `protein_interactions` | 489 |
| `protein_sequences` | 46 |
| `protein_structures` | 60 |
| `research_papers` | 60 |
| `stress_conditions` | 21 |
| `target_genes` | 75 |
| `tf_families` | 23 |
| `tf_identifiers` | 92 |
| `tf_paper_associations` | 63 |
| `tf_pathway_associations` | 121 |
| `tf_stress_associations` | 89 |
| `tf_target_associations` | 76 |
| `transcription_factors` | 63 |

## Outstanding requirements and Phase 7F

- PDB and image delivery remain unavailable. A record-keyed, canonical-path-
  checked endpoint needs a separately approved design before implementation.
- The frontend therefore displays structure metadata only; no 3D viewer or
  image gallery is implemented.
- Interaction rows remain structured API records. STRING/FunCoup visualizations
  and Cytoscape image integration are not part of this phase.
- No dependencies were introduced. The current profile still uses the
  existing full-dossier endpoint for sequence and structure data.

Phase 7E stops here. Further media delivery, structure viewing, and
interaction/Cytoscape work require separate approval.
