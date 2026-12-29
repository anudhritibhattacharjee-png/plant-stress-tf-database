# Phase 9A - Frontend and API Integration Audit

## Scope and method

This was a read-only source audit of the existing React/Vite frontend and FastAPI routes, response schemas, and ORM fields. No database values were queried and no application was started. The endpoint checks described by the project owner are treated as supplied evidence, not as tests repeated during this audit. Findings about the CDF3 payload are therefore distinguished from findings about what the UI is programmed to render.

## 1. Frontend architecture overview

The frontend is a React application using React Router and Vite. Its current routes are:

| Route | Page / behavior |
|---|---|
| `/` | Dashboard with backend health and database totals |
| `/transcription-factors` | Searchable, filterable, paginated TF catalogue |
| `/transcription-factors/:tfId` | Single TF dossier, including sequence, structure and interaction sections |
| `/explorer` | Redirects to the TF catalogue |

The dashboard, catalogue, and TF profile are the primary data-backed pages. Sequence, structure, and interaction views are subcomponents inside `TranscriptionFactorProfile.jsx`; there are no separate pages for them. The API client uses `VITE_API_BASE_URL` when configured and otherwise sends relative requests under `/api`. Vite's development server proxies `/api` to `http://127.0.0.1:8000`.

Relevant frontend files:

- `frontend/src/App.jsx` - navigation and route registration.
- `frontend/src/pages/DashboardPage.jsx` - health and resource totals.
- `frontend/src/pages/TranscriptionFactorCatalogue.jsx` - TF search, filters, and pagination.
- `frontend/src/pages/TranscriptionFactorProfile.jsx` - dossier fields and the sequence, structure, and interaction views.
- `frontend/src/components/TranscriptionFactorCard.jsx` - catalogue summaries and availability indicators.
- `frontend/src/components/RequestStates.jsx`, `HealthStatus.jsx`, and `PaginationControls.jsx` - request feedback, health status, and catalogue paging.
- `frontend/src/hooks/useApiResource.js`, `useHealthStatus.js`, and `useDebouncedValue.js` - request lifecycle, health checks, and debounced search.
- `frontend/src/services/apiClient.js` and `atlasApi.js` - shared fetch/error handling and API route functions.
- `frontend/src/styles/global.css` - responsive layout and profile/table styling.
- `frontend/vite.config.js` - local `/api` proxy.

## 2. Existing API integration map

The backend defaults to the `/api` prefix and mounts the routers in `backend/app/main.py`.

| Frontend surface | Frontend request | Backend route / response | Finding |
|---|---|---|---|
| Dashboard health | `GET /api/health` | Health router | Used to show connection and database status. |
| Dashboard totals | First-page requests to TF, plant, family, stress, paper, sequence, structure, and interaction list routes | Paginated list routes | Requests one record per endpoint and reads each `total`. A failure in any request fails the combined summary. |
| TF catalogue | `GET /api/transcription-factors?page=...&page_size=...&search=...&plant=...&family=...&stress=...` | `GET /transcription-factors`, `PaginatedResponse[TFSummaryOut]` | Frontend query parameters and pagination shape match the backend. Search is debounced; filters load plant, family, and stress options separately. |
| TF dossier | `GET /api/transcription-factors/{id}/full` | `GET /transcription-factors/{tf_id}/full`, `TFFullOut` | One composite response supplies profile data and nested sequence, structure, and interaction arrays. |
| Generic resource counts/lists | `GET /api/sequences`, `/api/structures`, `/api/interactions` | Corresponding paginated routers | Used for dashboard totals. These frontend functions do not call the TF-scoped routes for a profile. |

The backend also exposes the TF-scoped routes `GET /api/transcription-factors/{id}/sequence`, `/structures`, and `/interactions`, as well as `GET /api/transcription-factors/{id}`. The profile page does **not** call those four routes: it calls `/api/transcription-factors/{id}/full`. The owner-reported successful tests of `/5`, `/5/sequence`, `/5/structures`, and `/5/interactions` therefore do not by themselves verify the exact request made by the frontend. The backend source contains the `/full` route, but its runtime response for TF ID 5 was not re-tested in this audit.

## 3. CDF3 profile integration findings

The profile is data-driven rather than hard-coded to CDF3. It renders `profile.tf_name` as the page title and fetches the profile using the numeric route parameter. If the ID 5 `/full` response contains the expected CDF3 record, the name will be displayed; this source audit did not verify the live ID 5 response or its `tf_name`.

The sequence section iterates `profile.sequences` and renders:

- `accession` (so Q9LZP7 will be shown if that is the value in the `/full` response);
- FASTA header and sequence text;
- sequence length and molecular weight;
- source filename, validation status, and provenance;
- a copy-sequence action.

The code has bindings for all the requested sequence fields, but the exact CDF3 values and correct association between ID 5 and Q9LZP7 were not independently confirmed from a live `/full` response. Molecular weight is displayed without an explicit unit or formatting.

The structure section displays model identifier, structure type, model rank, mean pLDDT, template/homolog, validation status, and notes. Mean pLDDT is the only explicit numerical confidence metric in the public structure output schema. There are no UI bindings for pAE, coverage, or per-residue confidence data.

The interaction section renders partner name, partner UniProt identifier, source database, combined score/PPV, experimental, database, text-mining and coexpression scores, validation status, and notes. It supports client-side partner search, source filtering, and sorting. These bindings will display STRING rows and their available scores when present in the `/full` response. The table also accepts FunCoup rows; its combined-score sorting applies to all returned rows, although the UI correctly cautions that STRING scores and FunCoup PPVs are source-specific measures.

## 4. Missing or incomplete frontend components

- The frontend does not consume the exact per-TF sequence, structure, or interaction routes that the owner reported testing. It depends on `/api/transcription-factors/{id}/full` returning all related arrays.
- No standalone sequence or structure route/page exists. The `/explorer` path currently redirects to the TF catalogue.
- The profile has no partial-data loading model: it requests one full dossier. A failure of that request makes the whole profile unavailable rather than showing whichever data sections might still be retrievable independently.
- The frontend currently has no dedicated data-contract tests for the dossier response or CDF3's expected identifiers/values. The existing `frontend/tests/vite-config.test.js` only checks the development API proxy. Runtime confirmation of the `/full` route and ID 5 payload remains outstanding.
- Dashboard total requests are grouped with `Promise.all`; one failed resource makes the full summary unavailable. Catalogue filter choices and TF results do have separate request states.

## 5. Data-display and visualisation gaps

- Protein sequences are displayed as text and can be copied, but there is no download/export action, sequence annotation, or accession link.
- AlphaFold metadata is displayed, but coordinates are not rendered or downloadable and the PDB, PAE, pLDDT-image, and coverage-image assets are not served through a frontend media endpoint.
- Only `mean_plddt` is available in the public structure output schema. Additional confidence metrics cannot be shown until a safe API data contract supplies them.
- Interactions are presented as a table; no Cytoscape graph, network image, or interactive network visualization is rendered. The current public interaction schema supplies selected score components, not every possible STRING evidence channel.
- The interaction table intentionally has a wide minimum width and a horizontally scrollable, keyboard-focusable wrapper. CSS also makes the profile section navigation horizontally scrollable. This is evidence of an intended narrow-screen interaction pattern, not a result of device/browser testing.
- The catalogue exposes TF name, plant, family, regulatory effect, stresses, and linked-record counts. It does not currently display a dedicated identifier search/filter or provide cross-page sorting; the UI itself notes these constraints.

## 6. Security and filesystem-path observations

The frontend's only observed network primitive is the shared `fetch`-based API client. No frontend code was found reading local filesystem paths or requesting `file://` URLs.

The backend models contain internal asset/source fields, but the public response schemas control which ORM fields are serialized:

| Data | Internal/model or base-schema fields | Public output behavior |
|---|---|---|
| Protein sequence | `source_filename`, `fasta_header`, `provenance` | `ProteinSequenceOut` includes all three; the profile displays them. `source_filename` is source-file metadata and is not explicitly an absolute path field, but its actual stored values were not inspected. Free-text header/provenance values could also contain location-like text; this was not established from source alone. |
| AlphaFold structure | `pdb_file_path`, `pae_image_path`, `plddt_image_path`, `coverage_image_path` | These fields are present on `ProteinStructureBase` and in the ORM model, but are absent from `ProteinStructureOut`. The TF full dossier and structure routes use `ProteinStructureOut`, so those path fields are excluded from their declared response models. |
| Protein interaction | `source_file`, `cytoscape_image_path`, `string_image_path` | These fields are present on `ProteinInteractionBase` and in the ORM model, but are absent from `ProteinInteractionOut`. The TF full dossier and interaction routes use `ProteinInteractionOut`, so those path fields are excluded from their declared response models. |

No explicitly named absolute filesystem-path field was found in the public output schemas for structures or interactions. The sequence API does expose `source_filename`, and the profile displays it; confirm that stored values are only safe, intended labels. Before public release, consider omitting this field from public output or replacing it with a curated label, and review `fasta_header` and `provenance` values for path-like content. The API currently provides no safe media-serving mechanism for structure or network assets; do not make those assets accessible by exposing raw database paths. If media serving is later added, use an allowlisted record/asset identifier and server-side path resolution rather than accepting arbitrary client paths.

## 7. Recommended Phase 9B implementation plan

1. **Verify the actual frontend contract first.** Request `/api/transcription-factors/5/full` from the backend using the same environment as the frontend. Confirm status, response shape, `tf_name`, sequence accession and metrics, structure metadata, and interaction records. Add a focused API contract test for the full dossier and a frontend test that checks those fields render.
2. **Harden public provenance output.** Review actual values for source filenames, FASTA headers, provenance, and notes. If any location information is present or unnecessary, remove it from the public response or expose only a sanitized/curated label. Add regression tests that assert internal structure and interaction paths are absent from serialized responses.
3. **Implement only approved data features.** If the owner wants structure files, confidence plots, Cytoscape images, or graph visualization, first define a safe backend media contract and verify scientific redistribution rights. Add frontend components only after that API is available.
4. **Improve labels and format where appropriate.** Add molecular-weight units/formatting and source-appropriate interaction score labels. Keep score comparisons explicitly scoped to the source database.
5. **Validate the finished flow.** Test loading, error, empty, retry, and invalid-ID behavior for the dossier and subresources, then perform browser checks for the profile and wide interaction table at target viewport widths.

## 8. Files likely to change in Phase 9B

Confirmed likely frontend files:

- `frontend/src/pages/TranscriptionFactorProfile.jsx` - dossier rendering, provenance display, and any sequence/structure/interaction visual components.
- `frontend/src/services/atlasApi.js` and `frontend/src/services/apiClient.js` - API contract or media requests, if the design changes.
- `frontend/src/styles/global.css` - new structure/network visualizations and responsive layout.

Conditional backend files, depending on the approved scope:

- `backend/app/schemas/sequences.py`, `structures.py`, and `interactions.py` - public output fields and safe asset metadata.
- `backend/app/routers/transcription_factors.py`, `sequences.py`, `structures.py`, and `interactions.py` - dossier/media behavior, if required.
- `backend/app/models/sequence.py`, `structure.py`, and `interaction.py` - only if the underlying stored contract needs a change.
- `backend/tests/test_api.py` and focused schema/API tests - response-contract and path-exclusion coverage.
- `frontend/tests/vite-config.test.js` is the existing frontend test location; add focused dossier rendering and API-contract tests there or alongside it.

## Audit conclusion

The frontend is connected to the backend for TF catalogue and profile data. Sequence, AlphaFold metadata, and protein interaction fields are wired into the profile through the composite `/api/transcription-factors/{id}/full` endpoint, but the exact CDF3 payload for that endpoint was not verified here. File paths for structure and interaction assets are held in internal model/base-schema fields and excluded from their public output schemas; the sequence source filename remains exposed. No code, database, frontend, deployment package, or existing Git change was modified as part of this audit.
