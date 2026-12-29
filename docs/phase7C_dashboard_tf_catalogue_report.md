# Phase 7C — Dashboard and TF Catalogue Integration

## Outcome

The React dashboard now displays live database totals from FastAPI, and a
dedicated transcription factor catalogue provides API-backed search, filters,
and pagination. Both sections use the existing API as their only source of
biological records. No TF records or totals are embedded in React code.

The implementation is limited to the Dashboard and TF Catalogue. It does not
add TF profiles, detail catalogues, sequence or structure viewers, interaction
visualizations, or media delivery.

## Dashboard

The dashboard includes the atlas purpose statement, the existing `/api/health`
connection status, and a responsive set of eight data-summary cards. Each card
uses the `total` value returned by the corresponding paginated API endpoint:

| Metric | Endpoint |
|---|---|
| Transcription factors | `GET /api/transcription-factors` |
| Plant species | `GET /api/plants` |
| TF families | `GET /api/families` |
| Stress conditions | `GET /api/stress-conditions` |
| Publications | `GET /api/papers` |
| Protein sequences | `GET /api/sequences` |
| AlphaFold structures | `GET /api/structures` |
| Protein interactions | `GET /api/interactions` |

For each metric, the frontend requests `page=1&page_size=1` and uses the API's
authoritative `total`. It does not infer a total from the number of records on a
page or download every record to calculate counts. Requests are made in
parallel. A failed request produces an explicit error and retry state instead
of a fabricated total. The metric cards are the visual summary; no charting
library or additional aggregate endpoint was needed.

`GET /api/health` continues to provide the independent health status shown on
the dashboard.

## TF Catalogue

The catalogue uses:

- `GET /api/transcription-factors` for result records and result pagination.
- `GET /api/plants`, `GET /api/families`, and `GET /api/stress-conditions` for
  filter options. All pages are followed using the API's `total_pages` value
  and its maximum `page_size` of 100; duplicate filter labels are consolidated
  because the TF filters are name-based.

The TF list request sends only supported parameters:
`search`, `plant`, `family`, `stress`, `page`, and `page_size`. The search input
is debounced, superseded requests are aborted, and the query state is reflected
in the URL. Changing search or a filter returns pagination to page 1.

The catalogue displays fields from `TFSummaryOut`: `id`, `tf_name`,
`regulatory_effect`, `family_name`, `plant_name`, `is_verified`, `stresses`,
`identifiers_count`, `has_sequence`, `has_structure`, and
`interactions_count`. Missing optional values are shown as not recorded; no
biological values are synthesized.

Pagination follows the API's `page`, `total_pages`, and `total` fields, with 20
records requested per page. The API's stable order is retained. No sort control
is shown because the endpoint does not expose a sort parameter; client-sorting
one page would misleadingly imply a sort of the complete result set.

### Filter and data limitations

- Plant, family, and stress filters are supported server-side. The UI sends
  the plant's scientific name when available, otherwise its common/display
  name; the endpoint matches common, scientific, or display names. Family and
  stress filters send their API-provided names.
- Search is supported by the endpoint across TF name, mechanism description,
  and raw supplied TF text.
- The TF summary response provides `identifiers_count`, not individual
  identifier values. The catalogue displays the count and does not issue one
  detail request per TF to retrieve identifiers.
- The TF list endpoint has no `year` parameter. No TF-by-year filter is
  presented. The separate papers endpoint's year filter does not provide a
  direct, paginated TF-by-year query.
- No aggregate/breakdown chart is displayed; available paginated totals alone
  do not provide a dependable chart breakdown without retrieving and
  aggregating additional records.

## Shared behavior and routing

The existing API client is reused through `services/atlasApi.js`, which
centralizes query-string construction, validates paginated response metadata,
and passes abort signals through. Shared hooks handle fetch cancellation,
loading/error/retry states, and debounced search.

Navigation now links to Dashboard and TF Catalogue. The existing
`/explorer` placeholder URL redirects to `/transcription-factors`, rather than
showing an unimplemented explorer page. The catalogue and dashboard work at
mobile and desktop widths; the layout also avoids horizontal overflow at
narrow viewport widths.

## Files created and modified

Created for Phase 7C:

- `docs/phase7C_dashboard_tf_catalogue_report.md`
- `frontend/src/components/MetricCard.jsx`
- `frontend/src/components/PageHeading.jsx`
- `frontend/src/components/PaginationControls.jsx`
- `frontend/src/components/RequestStates.jsx`
- `frontend/src/components/TranscriptionFactorCard.jsx`
- `frontend/src/hooks/useApiResource.js`
- `frontend/src/hooks/useDebouncedValue.js`
- `frontend/src/pages/TranscriptionFactorCatalogue.jsx`
- `frontend/src/services/atlasApi.js`

Modified for Phase 7C:

- `frontend/src/App.jsx`
- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/styles/global.css`

The `DashboardPage.jsx` file existed from Phase 7B and was extended here.
Existing health-check files and the Phase 7B prototype copy were retained.
No backend, database, migration, biological asset, or source-data file was
modified or removed.

## Verification

| Check | Result |
|---|---|
| Vite production build | Passed; 36 modules transformed. |
| `npm audit` | 0 vulnerabilities. |
| Backend tests | `89 passed`, `0 failed`, `0 skipped`, `0 errors`; 1,237 deprecation warnings. |
| Live dashboard | Displayed actual API totals for all eight metric endpoints; health status connected. |
| Live catalogue | Loaded actual TF records and API-derived filter options. |
| Search | Search for an existing TF returned the matching API record. |
| Filters | Plant, family, and stress filters were combined; results narrowed to matching records. |
| Pagination | Next-page control requested and displayed page 2 using the API pagination response. |
| Empty result | A search with no matching records displayed the empty state. |
| Loading state | Verified while API requests were delayed. |
| Error state | With the local API unavailable, catalogue and dashboard showed explicit request errors and retry controls. |
| No hardcoded biological data | Searched React source for example record names and hardcoded dataset totals; none found. |
| Prototype preservation | `frontend/prototype-reference/index.html` remains unchanged; its SHA-256 is `63B8013D87AA5947C89AC6E4FCCFC19A9A85A200FCEF2C4CBB5EE8FDA2C1CD95`. |
| Production database | SHA-256 and all 17 table counts matched before and after the backend test run. |
| `git diff --check` | Passed. |

The backend tests use the repository's isolated test-database fixture. The
live API/browser checks used a temporary local Uvicorn process connected to the
existing database for read-only GET requests; the process was stopped after
verification.

### Database integrity comparison

The production database SHA-256 was unchanged:

`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

All 17 production table counts matched the pre-test baseline:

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

- Individual TF profiles and links to detailed entity pages remain out of
  scope.
- The TF summary endpoint provides identifier counts only.
- Publication-year filtering for the TF catalogue is not supported by the
  current TF list API and remains omitted.
- TF list sorting is not exposed by the API and remains omitted.
- PDB and diagnostic/network image paths are still local filesystem paths, not
  browser-accessible media URLs. Structure and Cytoscape/STRING visualization
  therefore remain out of scope.

The next separately approved phase can address TF profile pages and any
additional API/media requirements. No work beyond Phase 7C was started.
