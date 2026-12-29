# Phase 7F — Protein Interaction and Cytoscape Integration

## Outcome

The transcription-factor profile now presents its interaction records in a
searchable, source-filterable, sortable table. It uses only the existing
full-profile API response. No interaction records are fabricated, deduplicated,
or inferred from Cytoscape images. No backend, API, database, dependency, or
asset-delivery changes were made.

The available interaction records are useful as a record-level evidence table,
but the current data and public response do not define reliable focal-protein
identities for every row. A graph visualization is therefore not implemented.
The 32 Cytoscape PNGs are valid image assets with explicit importer mappings,
but the API does not deliver them and the frontend does not disclose or request
their local paths.

## Existing API and profile behaviour

The page uses `GET /api/transcription-factors/{tf_id}/full`. Its
`TFFullOut.interactions` array contains all interaction records linked to that
TF in the database; it is not the paginated `/api/interactions` collection.
Loading, request errors, and unknown TF IDs continue to use the profile's
existing request states.

The interaction table displays the existing public fields:

- Record ID, partner name, partner identifier (`partner_uniprot` in the
  response), source database, combined score, experimental/database/text
  mining/coexpression subscores, validation status, and notes.
- Search by record ID, partner name, or partner identifier.
- Source filtering using source values returned for the current TF.
- Sort by score ascending/descending or record ID ascending.

Filtering and sorting happen locally against the complete interaction array
already returned for the profile. The table count reports the total API records
and a separate status reports the number currently visible. Empty profile data
and a search with no matches have separate messages. Scores are not rounded.
STRING combined scores and FunCoup PPVs are identified as source-specific
measures and are not represented as a common calibrated scale. Rows are
preserved as returned; repeated partner/source mappings are not silently
collapsed.

The public output schema continues to omit `source_file`,
`cytoscape_image_path`, and `string_image_path`. The table does not render these
paths, make requests from them, or expose local media. No structure/network
viewer, Cytoscape.js dependency, or network graph was added.

## Structured interaction data audit

The production database was queried read-only. Its 489 interaction rows cover
45 TF records:

| Source | Rows | TF records | Distinct focal-TF/partner identifiers |
|---|---:|---:|---:|
| STRING | 482 | 44 | 450 |
| FunCoup | 7 | 1 | 7 |

All rows have a non-null score and partner identifier. The partner identifier
field is called `partner_uniprot` in the model/API, but STRING import derives it
from the suffix of a STRING protein identifier; it should be presented
neutrally as a partner identifier rather than asserted to be a UniProt
accession in every case. The FunCoup records are for OsDOF18 and contain
FunCoup PPV values, not STRING evidence subscores. STRING and FunCoup records
are distinguished in the table and must not be interpreted as the same score
type.

### Why a graph is not supported yet

Each interaction row has one database `tf_id`, partner name/identifier, source,
score and optional evidence fields. It has no dedicated source-protein
identifier or edge-direction field. The importer identifies focal proteins
from the source-package files but does not persist a normalized focal protein
identifier for each interaction. The full TF dossier's identifiers are not a
reliable row-level substitute: some source packages map to multiple database
TF IDs, while others are combined under one TF record.

The importer maps the `OsNLP1`, `OsNLP2`, and `OsNLP3` packages to the same
database TF record 28 (“NLP family”); maps `SLNLP1` and `SlNLP5` to record 33
(“NLP1 / NLP5”); and maps `VOZ1` and `VOZ2` to record 44 (“VOZ1 / VOZ2”).
Other packages, including `NLP7` and `OsMADS25`, are mapped to multiple TF
records. The database contains 32 excess STRING rows across 25 repeated
focal-TF/source/partner keys (17 for TF 28, 10 for TF 33, and 5 for TF 44);
the distinct package source files remain recorded internally but are not part
of the public API response. The source data also combines STRING association-confidence edges
with FunCoup PPV records; these do not establish a uniform physical-interaction
semantics or direction.

These are not reasons to alter the records. They mean a graph rooted only in
the current database TF record could merge different focal proteins, duplicate
edges, and imply direction or physical binding that the API does not encode.
Before adding a graph, a separately scoped data/API design should preserve the
source's focal protein ID and organism, partner identifier namespace, source
package, edge semantics/direction (where available), and a documented
deduplication policy. Until then, the table is the supported representation.

## Cytoscape PNG inventory

The importer declares mappings for 32 PNGs and 32 package names. Each mapping
below was checked against the database's stored association and the
deterministic package-to-TF mapping in the importer. “Linked records” counts
database rows whose stored image association names that asset; it is not a
count of unique biological edges.

| PNG asset | Source package | TF record ID(s) | Linked records |
|---|---|---|---:|
| `AHL10.png` | AHL10 | 60 | 10 |
| `AtC3H14.png` | AtC3H14 | 63 | 10 |
| `AtC3H15.png` | AtC3H15 | 62 | 10 |
| `AtDOF5.8.png` | AtDOF5.8 | 3 | 10 |
| `AtNLP8.png` | NLP8 | 39 | 10 |
| `AtPLATZ2.png` | AtPLATZ2 | 54 | 10 |
| `AtPLATZ4.png` | AtPLATZ4 | 55 | 10 |
| `BZR1.png` | ZmBES1-BZR1 | 58 | 10 |
| `BnCDF1 similar protein.png` | BnCDF1 | 9 | 10 |
| `CAMTA3.png` | CAMTA3 | 43 | 10 |
| `EIN3.png` | EIN3 | 45 | 10 |
| `MtNLP1.png` | MtNLP1 | 31 | 10 |
| `NLP1.png` | OsNLP1 | 28 | 10 |
| `NLP2.png` | OsNLP2 | 28, 37 | 20 |
| `NLP3.png` | OsNLP3 | 28 | 10 |
| `NLP7.png` | NLP7 | 29, 30, 34, 35 | 40 |
| `OsADR3.png` | OsADR3 | 51 | 10 |
| `OsC3H47.png` | C3H47 | 61 | 10 |
| `OsDOF1 similar protein.png` | OsDOF1 | 12 | 10 |
| `OsDOF18.png` | OsDOF18 | 15 | 7 |
| `OsMADS25.png` | OsMADS25 | 21, 22 | 20 |
| `OsMADS3.png` | OsMADS3 | 20 | 10 |
| `OsNLP4.png` | OsNLP4 | 38 | 10 |
| `SlMBP11.png` | SlMBP11 | 16 | 10 |
| `SlMBP8.png` | SlMBP8 | 17 | 10 |
| `SlNLP1.png` | SLNLP1 | 33 | 10 |
| `SlNLP5.png` | SlNLP5 | 33 | 10 |
| `TDR6.png` | TDR6 | 23 | 10 |
| `TaMADS51 similar protein.png` | TaMADS51 | 19 | 10 |
| `TaZNF.png` | TaZNF | 2 | 10 |
| `VOZ1.png` | VOZ1 | 44 | 10 |
| `VOZ2.png` | VOZ2 | 44 | 10 |

All 32 files have PNG signatures, valid IHDR dimensions and IEND markers; no
file failed this structural check. The dimensions range from 600 × 354 to
4585 × 2780. There are 122 interaction rows without an associated Cytoscape
asset. Several asset names explicitly say “similar protein”; the names are
preserved and are not treated as proof of exact protein identity.

The filename-and-content SHA-256 manifest for these 32 files at audit time is:

`03331c8c24cbe17680512b6672cffb2650a9a608eacef8dc0d901f889eb31057`

The asset files were not moved, modified, served, or interpreted as structured
network data.

## Files changed

Modified:

- `frontend/src/pages/TranscriptionFactorProfile.jsx` — replaced interaction
  cards with the searchable/filterable/sortable API-backed table.
- `frontend/src/styles/global.css` — styled the controls, table caption, and
  horizontally scrollable table layout.

Created:

- `docs/phase7F_interaction_cytoscape_report.md` — this audit and verification
  report.

No files were removed. The existing staged, unstaged, and untracked Phase 6.5
through 7E work was preserved and not staged or committed.

## Verification

| Check | Result |
|---|---|
| Database access | Read-only SQLite connection; production database unchanged. |
| Database SHA-256 before/after | `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` before and after. |
| Database table counts | All 17 table counts matched the Phase 7E baseline (shown below). |
| Cytoscape inventory | 32 mapped PNGs; all passed PNG chunk CRC, IHDR/dimensions, IEND, and compressed pixel-stream verification. |
| Cytoscape manifest | SHA-256 matched the audit manifest above. |
| Interaction API schema | Path fields remain absent; only the existing public interaction fields are used. |
| API availability | `/api/health`, `/docs`, `/openapi.json`, and the TF 28 full dossier returned HTTP 200; no profile interaction record contained a filesystem path field. |
| Frontend build | Vite 8.3.5; 38 modules transformed; build passed. |
| Browser checks | TF 15 displayed 7 FunCoup rows; TF 28 displayed all 30 STRING rows. Searching identifier `Q0DIK0` returned 3 source records, an unmatched query showed the no-results state, and ascending-score sorting put 0.565 first. |
| Backend pytest suite | `90 passed`, `0 failed`, `0 skipped`, `0 errors`; 1,237 warnings. |
| `git diff --check` | Passed. |

| Database table | Rows |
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

## Remaining limitations

- Interaction record focal protein IDs are not represented as a normalized
  field in the public API, and package-to-TF mappings can be many-to-one or
  one-to-many. A biologically faithful graph requires explicit identity and
  edge-semantics work.
- The 32 Cytoscape PNGs are local source assets with no approved HTTP delivery
  route; the frontend therefore cannot render them.
- Some partner identifiers and FunCoup PPVs are source-specific and should not
  be relabeled as uniformly normalized UniProt accessions or STRING scores.
