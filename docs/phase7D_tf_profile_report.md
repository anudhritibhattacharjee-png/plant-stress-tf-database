# Phase 7D — Transcription Factor Profiles

## Outcome

The React application now has a dynamic profile page for individual
transcription factors. Catalogue records link to `/transcription-factors/:tfId`,
and each profile is populated from the existing FastAPI service; no biological
records are hardcoded in the frontend.

The profile calls `GET /api/transcription-factors/{tf_id}/full` using the
database ID from the catalogue. It presents the API-provided TF description,
plant and family, stress associations, publications, identifiers, protein
sequences, AlphaFold metadata, protein interactions, target genes, and
pathways. Each section shows an explicit empty state when the API returns no
associated records. Loading, request-failure, invalid-ID, and API 404 states
are handled separately.

Catalogue navigation carries the current location into the profile, so its
return link restores the search, filters, and page. A directly opened profile
returns to the unfiltered catalogue.

## Data and scope

- The only profile data source is the existing full-profile endpoint; the
  shared API client handles the request and cancellation signal.
- Sequence text is displayed as returned, with a copy action and accessible
  result/error status.
- DOI links are opened only when the API provides a valid HTTP(S) URL.
- Structure paths and image paths are not rendered or fetched. The page shows
  structure metadata only; it does not provide PDB downloads, a 3D viewer, or
  network visualizations.
- Association-specific evidence is not present in the existing profile
  response. The page calls out this limitation for stress, publication,
  target-gene, and pathway associations rather than inferring missing details.
- Dataset verification is presented as supplied by the API and is not stated
  to prove experimental confirmation of every linked association.

## Files changed

Created:

- `frontend/src/components/ProfileSection.jsx`
- `frontend/src/pages/TranscriptionFactorProfile.jsx`
- `docs/phase7D_tf_profile_report.md`

Modified:

- `frontend/src/App.jsx` — registered the profile route.
- `frontend/src/services/atlasApi.js` — added the full-profile request.
- `frontend/src/components/TranscriptionFactorCard.jsx` — linked TF names by
  stable database ID.
- `frontend/src/pages/TranscriptionFactorCatalogue.jsx` — supplied the
  current catalogue location to the profile route.
- `frontend/src/styles/global.css` — added responsive profile layout and
  section styles.

No files were removed. No backend, migration, biological source, or database
files were changed.

## Verification

| Check | Result |
|---|---|
| Vite production build | Passed; 38 modules transformed. |
| Backend test suite | `89 passed`, `0 failed`, `0 skipped`, `0 errors`; 1,237 warnings. |
| Browser profile | Profile 1 displayed populated and empty sections; profile 3 displayed sequence and structure records. |
| Direct refresh | Profile 3 loaded successfully after a browser refresh. |
| Catalogue return | Returning from a search result restored `?search=SlDOF22` and its matching record. |
| Unknown record | ID 99999 displayed a single not-found state and returned HTTP 404 from the API. |
| Profile API coverage | All 63 current TF IDs returned a full profile with a matching ID. |
| Sequence copy handler | Browser test clipboard shim received the complete 225-character sequence. Host clipboard permissions were not exercised by the browser harness. |
| Production database | Hash and all 17 table counts matched the pre-Phase 7D baseline. |
| Preserved prototype | SHA-256 remains `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`. |
| `git diff --check` | Passed. |

### Database integrity comparison

The production database SHA-256 is unchanged:

`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

All 17 table counts are unchanged:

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

## Remaining limitations

Association evidence and regulatory-role fields require an approved API
response enhancement before the profile can display them. Protein structure
files and Cytoscape/network images remain local assets and are not served by
the current API, so media delivery and interactive visualizations remain
deferred.
