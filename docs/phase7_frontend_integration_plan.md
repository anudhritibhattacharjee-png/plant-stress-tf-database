# Phase 7A — Frontend Audit and React/Vite Integration Plan

**Date:** 2026-10-30
**Repository:** `anudhritibhattacharjee-png/plant-stress-tf-database`
**Branch at review:** `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`

## Status and scope

This is a planning-only audit. No React/Vite files were created, no packages were installed, and no existing frontend, backend, database, or asset files were changed or moved. The existing staged, unstaged, and untracked work was preserved.

The target architecture is a React/Vite client in the existing `frontend/` directory. Biological records must be read from the existing FastAPI API; frontend code must not define a parallel data set.

## 1. Existing frontend audit

### Inventory

`frontend/index.html` is the only file currently under `frontend/` (about 78 KB). It is a single-page HTML document with one inline `<style>` block and one inline `<script>` block. It has no separate CSS, JavaScript, image, icon, or font assets and no local asset references. The leaf emblem is an inline character/CSS treatment. The root-level prototype was moved to this location in Phase 6.5C; `reference/PhytoStress_TF_Atlas.html` is retained separately.

The style block contains the complete layout and responsive styling. Its visual language uses a dark green background and panels, bright green/lime accents, cyan/orange highlights, rounded cards, and breakpoints for tablet and mobile widths. Important existing tokens include `--bg`, `--panel`, `--card`, `--line`, `--text`, `--muted`, `--green`, `--lime`, `--orange`, and `--cyan`. These styles are inline and need to be extracted into frontend stylesheets during implementation without changing their appearance unnecessarily.

### Existing page and behaviors

There is one page with anchor navigation to **Explore**, **Analytics**, and **About**:

| Area | Present behavior | Status |
|---|---|---|
| Header/navigation | Sticky brand header; links scroll to three sections. | Functional, single-page only. |
| Hero and summary cards | Introduces the atlas and shows TF, family, plant, and publication-year counts. | Rendered from embedded data at runtime; initial HTML also contains fallback numbers. |
| TF explore | Renders cards with family, TF name, plant, stress chips, regulatory effect, and a short mechanism. | Functional against an embedded JavaScript `DATA` array, not the API. |
| Search and filters | Searches all fields in each embedded record; filters by family, stress, plant, and year; reset clears controls. | Functional but entirely client-side over static embedded records. |
| Record detail | Opens a modal with stress, effect, validation system, mechanism, targets/pathways, evidence, identifier, journal, year, paper title, and DOI link. Closes by button, backdrop, or Escape. | Functional against the same embedded data. |
| Analytics | Builds a top-nine family bar summary and publication counts by year from the embedded records. | Functional but static-data-derived, not API-backed. |
| About/scientific note | Explains that the prototype presents supplied workbook fields and cautions users to verify scientific details. | Static copy. |
| Loading, pagination, API errors | No API calls, loading state, retry, or server pagination. | Not implemented. |
| Sequence/structure/interactions | No sequence, PDB structure, interaction table, or network image view. | Not implemented. |

The JavaScript embeds a 63-record biological object array with workbook-style field names and values. It hardcodes the initial count labels and derives the final displayed counts/charts from that array. This is the present source of visible data, not a local browser database service. During React integration, all record and count content must instead be requested from the API. The existing content and visual intent can guide presentation, but API field names and values are authoritative.

## 2. Backend API contract observed

The current FastAPI application registers 12 routers under `/api`. The actual OpenAPI schema and router implementations were inspected. All 26 API path/method entries are GET endpoints. Paginated list endpoints use `page` (1-indexed, default `1`) and `page_size` (default `20`, maximum `100`) and return:

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 20,
  "total_pages": 0
}
```

`/api/search` is not paginated: it requires `q` and accepts `limit` (default `20`, range `1..100`, maximum results per entity category). The router returns case-insensitive matches in seven entity arrays. Detail endpoints return HTTP 404 for an unknown ID. The TF sequence endpoint also returns HTTP 404 when the TF exists but has no sequence; the structure and interaction child endpoints return empty arrays when the TF has no linked records.

### Route and response map

| Feature/API | Method and path | Query/path parameters | Response and use |
|---|---|---|---|
| Health | `GET /api/health` | None | `{status, database}`; checks database connectivity. Non-connected database produces HTTP 503. |
| TF list | `GET /api/transcription-factors` | `plant`, `family`, `stress`, `search`, `page`, `page_size` | Paginated `TFSummaryOut`: `id`, `tf_name`, `regulatory_effect`, `family_id/name`, `plant_id/name`, `is_verified`, `identifiers_count`, `stresses`, `has_sequence`, `has_structure`, `interactions_count`. |
| TF overview | `GET /api/transcription-factors/{tf_id}` | Required path `tf_id` | `TFDetailOut`: TF descriptive/source fields, plant, family, identifiers, stresses, papers, targets, pathways, and resource counts. |
| TF dossier | `GET /api/transcription-factors/{tf_id}/full` | Required path `tf_id` | `TFFullOut`: overview plus nested sequences, structures, and interactions. |
| TF sequences | `GET /api/transcription-factors/{tf_id}/sequence` | Required path `tf_id` | Array of `ProteinSequenceOut`; 404 for absent TF or absent sequences. |
| TF structures | `GET /api/transcription-factors/{tf_id}/structures` | Required path `tf_id` | Array of rank-sorted `ProteinStructureOut`; empty array is valid when none exist. |
| TF interactions | `GET /api/transcription-factors/{tf_id}/interactions` | Required path `tf_id` | Array of `ProteinInteractionOut`, sorted by combined score descending. |
| Plants | `GET /api/plants`; `GET /api/plants/{plant_id}` | List: `search`, `page`, `page_size`; detail: `plant_id` | Paginated `PlantOut`; detail adds related TF summaries. |
| TF families | `GET /api/families`; `GET /api/families/{family_id}` | List: `search`, `page`, `page_size`; detail: `family_id` | Paginated `TFFamilyOut`; detail adds related TF summaries. |
| Stress conditions | `GET /api/stress-conditions`; `GET /api/stress-conditions/{stress_id}` | List: `stress_type`, `search`, `page`, `page_size`; detail: `stress_id` | Paginated `StressConditionOut`; detail adds related TF summaries. |
| Papers | `GET /api/papers`; `GET /api/papers/{paper_id}` | List: `journal`, `year`, `search`, `page`, `page_size`; detail: `paper_id` | Paginated `ResearchPaperOut`; detail adds related TF summaries. |
| Pathways | `GET /api/pathways`; `GET /api/pathways/{pathway_id}` | List: `pathway_type`, `search`, `page`, `page_size`; detail: `pathway_id` | Paginated `PathwayOut`; detail adds related TF summaries. |
| Target genes | `GET /api/targets`; `GET /api/targets/{target_id}` | List: `search`, `plant_id`, `page`, `page_size`; detail: `target_id` | Paginated `TargetGeneOut`; detail adds related TF summaries. |
| Sequences | `GET /api/sequences`; `GET /api/sequences/{sequence_id}` | List: `tf_id`, `accession`, `page`, `page_size`; detail: `sequence_id` | Paginated or single `ProteinSequenceOut`; the response includes the sequence text. |
| Structures | `GET /api/structures`; `GET /api/structures/{structure_id}` | List: `tf_id`, `rank_num`, `model_identifier`, `page`, `page_size`; detail: `structure_id` | Paginated or single `ProteinStructureOut`; includes a `pdb_file_path` and optional diagnostic image paths as strings. |
| Interactions | `GET /api/interactions`; `GET /api/interactions/{interaction_id}` | List: `tf_id`, `partner_name`, `source_database`, `min_score`, `page`, `page_size`; detail: `interaction_id` | Paginated or single `ProteinInteractionOut`; includes partner, scores, source, and optional Cytoscape/STRING image path strings. |
| Global search | `GET /api/search` | Required `q`; optional `limit` | `SearchResultOut`: `query`, `total_matches`, and arrays `transcription_factors`, `plants`, `families`, `stress_conditions`, `target_genes`, `pathways`, `research_papers`. |

### Schema fields useful to frontend

| Schema | Fields |
|---|---|
| `PlantOut` / detail | `id`, `display_name`, `common_name`, `scientific_name`, `ncbi_taxonomy_id`, `created_at`; detail adds `transcription_factors[]` with `id`, `tf_name`, `regulatory_effect`. |
| `TFFamilyOut` / detail | `id`, `name`, `description`, `created_at`; detail adds related TF summaries. |
| `StressConditionOut` / detail | `id`, `stress_name`, `stress_type`, `category`, `created_at`; detail adds related TF summaries. |
| `ResearchPaperOut` / detail | `id`, `title`, `journal`, `year`, `doi`, `doi_url`, `pubmed_id`, `authors`, `raw_citation_text`, `created_at`; detail adds related TF summaries. |
| `PathwayOut` / detail | `id`, `pathway_name`, `pathway_type`, `created_at`; detail adds related TF summaries. |
| `TargetGeneOut` / detail | `id`, `gene_symbol`, `description`, `plant_id`, `created_at`; detail adds related TF summaries. |
| `ProteinSequenceOut` | `id`, `tf_id`, `accession`, `fasta_header`, `sequence`, `sequence_length`, `molecular_weight`, `source_filename`, `validation_status`, `provenance`, `created_at`. |
| `ProteinStructureOut` | `id`, `tf_id`, `model_identifier`, `structure_type`, `rank_num`, `pdb_file_path`, `pae_image_path`, `plddt_image_path`, `coverage_image_path`, `mean_plddt`, `template_homolog`, `validation_status`, `notes`, `created_at`. |
| `ProteinInteractionOut` | `id`, `tf_id`, `partner_name`, `partner_uniprot`, `combined_score`, `experimental_score`, `database_score`, `textmining_score`, `coexpression_score`, `source_database`, `source_file`, `cytoscape_image_path`, `string_image_path`, `validation_status`, `notes`, `created_at`. |
| `TFDetailOut` | `id`, `tf_name`, `regulatory_effect`, `mechanism_description`, `validation_system`, `evidence_summary`, `raw_supplied_tf`, `raw_stress`, `raw_targets`, `source_dataset`, `is_verified`, `notes`, `family_id`, `plant_id`, `created_at`, `updated_at`, `plant`, `family`, `identifiers[]`, `stresses[]`, `papers[]`, `targets[]`, `pathways[]`, `sequences_count`, `structures_count`, `interactions_count`. |
| `TFFullOut` | All `TFDetailOut` biological fields, with `sequences[]`, `structures[]`, and `interactions[]` instead of resource counts. |
| `TFIdentifierOut` | `id`, `identifier_type`, `identifier_value`, `verification_status`, `is_primary`, `raw_supplied_text`. |

### Shared frontend request-state behavior

- **Loading:** show page-level skeletons for first loads, and retain existing results with a compact busy indicator during filter/page changes where possible.
- **Empty:** a successful list with `items: []` or search arrays empty is a normal empty state with a clear-filter/reset affordance. A TF with no sequence should render an “unavailable in this dataset” state for the endpoint's 404 rather than a generic crash.
- **Error:** check `response.ok`, parse FastAPI `detail`/validation error payloads where available, show a non-success state with a retry action, and do not turn network/5xx failures into empty data. Distinguish not-found from server/connection errors. Do not retry repeatedly without user input.
- **Pagination:** drive list controls from `page`, `page_size`, `total`, and `total_pages` returned by the API; respect the maximum page size of 100. Reset to page 1 when a filter changes.
- **Search:** debounce type-ahead requests, cancel superseded fetches, and preserve relevant search/filter/page state in the URL.

## 3. Reference architecture comparison

The public `crispin-kenslin/milletgenesdb` repository was inspected via its GitHub tree and frontend package/config files:

- It has one `frontend/` project with `package.json`, `package-lock.json`, `index.html`, `vite.config.js`, `public/`, and `src/`.
- `src/` separates `components/`, `pages/`, app bootstrap (`main.jsx`), `App.jsx`, and a global stylesheet (`index.css`). The visible tree also contains static image/reference files.
- The package uses React 18, React DOM, Vite, the Vite React plugin, and React Router. It includes Axios and several visualization packages. The Vite configuration proxies API and data requests to a local FastAPI server.
- These are architectural observations only. No reference code, data, media, dependencies, or application conventions are to be copied wholesale. PhytoStress can use the same broad project boundaries with a smaller, need-based dependency set.
- The reference proxy rewrites `/api`; PhytoStress's backend routes already include `/api`, so its Vite proxy must **preserve** the prefix rather than copy that rewrite behavior.

## 4. Proposed PhytoStress frontend structure

```text
frontend/
  index.html
  package.json
  package-lock.json
  vite.config.js
  .env.example
  public/
    favicon.svg                 # only if a project-owned icon is approved/created
  src/
    main.jsx                    # React bootstrap
    App.jsx                     # app shell and route declarations
    assets/                     # frontend-only visual assets, if added
    components/
      layout/                   # header, navigation, footer, page shell
      common/                   # loading, error, empty, pagination, DOI link
      atlas/                    # TF cards, filters, evidence/resource sections
      sequence/                 # FASTA display/copy controls
      structure/                # PDB viewer wrapper and model selector
      interaction/              # score table and existing network-image gallery
    pages/
      HomePage.jsx
      TranscriptionFactorsPage.jsx
      TranscriptionFactorPage.jsx
      PlantsPage.jsx
      PlantPage.jsx
      FamiliesPage.jsx
      FamilyPage.jsx
      StressConditionsPage.jsx
      PapersPage.jsx
      PaperPage.jsx
      SequencesPage.jsx
      StructuresPage.jsx
      InteractionsPage.jsx
      TargetsPage.jsx
      PathwaysPage.jsx
    services/
      apiClient.js              # base URL, query encoding, HTTP/error handling
      atlasApi.js               # typed-by-convention endpoint functions
    hooks/
      usePaginatedResource.js
      useResource.js
      useDebouncedValue.js
    styles/
      tokens.css                # extracted existing color/spacing variables
      global.css                # reset, typography, responsive rules
      components.css            # reusable cards/forms/modal/chart styling as needed
    utils/
      formats.js                # DOI/FASTA/score/display formatting only
```

This hierarchy is a proposal, not a requirement to create every file at once. The existing HTML should remain at `frontend/index.html` and become Vite's host document. Its CSS can be extracted and split only as needed. Its inline `DATA` array and DOM-rendering logic should be removed in the implementation phase and replaced by API-driven React components. No new biological dataset should be placed in `public/`, `src/assets/`, or JavaScript constants.

Use the existing design tokens and card/modal visual hierarchy. The number of pages can be consolidated where navigation would otherwise be excessive, while retaining direct URLs and the requested capabilities.

## 5. Page-by-page integration plan

| Page/feature | API/data plan | Loading, empty, and error behavior |
|---|---|---|
| 1. Home/dashboard | `GET /api/health`; page-one requests to TF, plant, family, and paper lists provide their `total`. For family and year charts, fetch the necessary paginated TF/paper records and aggregate in memory; do not seed chart values. | Health indicator distinguishes connected/unavailable. Skeleton stat cards/charts while loading. Empty datasets produce zero/empty chart states. If any data request fails, show a scoped error/retry rather than fabricated counts. |
| 2. TF database | `GET /api/transcription-factors` with `search`, `plant`, `family`, `stress`, `page`, and `page_size`. Use `TFSummaryOut` for cards and resource badges. Populate filter choices from paginated plants, families, and stress-condition lists. | Skeleton cards; API-backed pagination; no-match state with reset; show API error independently from an empty result. |
| 3. Individual TF profile | `GET /api/transcription-factors/{tf_id}/full` returns the complete available dossier: plant/family, identifiers, stresses, papers, targets, pathways, sequences, structures, interactions. Use its component arrays and verification/source fields. | Loading profile shell; 404 not-found page; absent optional arrays show an explicit “no linked records” state. Retry network/5xx errors. |
| 4. Plant species information | `GET /api/plants` for searchable/paginated species; `GET /api/plants/{plant_id}` for names, taxonomy ID, and associated TF summaries. | List skeleton and pagination; empty search state; detail 404; missing optional taxonomy value shown as unavailable. |
| 5. TF family information | `GET /api/families` and `GET /api/families/{family_id}`. Detail contains description and TF summaries. | Same paginated list, zero-result, 404, and retry patterns; a null description is omitted or shown as unavailable. |
| 6. Stress condition filtering | Use `GET /api/stress-conditions` with `stress_type`, `search`, and pagination for the catalogue; use `GET /api/transcription-factors?stress=...` for matching TF cards. Detail uses `/api/stress-conditions/{stress_id}`. | Filter/list loading and empty states; reset controls; 404 for missing detail; server errors remain visibly distinct. |
| 7. Protein sequence viewer | Prefer `GET /api/transcription-factors/{tf_id}/sequence` on a TF profile, or paginated `GET /api/sequences?tf_id=...`. `ProteinSequenceOut` provides actual sequence, header, accession, length, molecular weight, source and provenance. | Show sequence loading; explicit “no sequence available” for the documented 404/empty list; render long sequence in a scrollable, wrapped monospace panel. Copy/download FASTA may be formatted from returned sequence/header, not bundled sequence data. |
| 8. AlphaFold structure viewer | `GET /api/transcription-factors/{tf_id}/structures` or `GET /api/structures?tf_id=...`; use `rank_num`, `model_identifier`, `mean_plddt`, `template_homolog`, and paths to select/display the model and metadata. | Show model selector/loading; no structures is a valid informational state; if metadata exists but asset cannot load, show a distinct media error and metadata fallback. There is no existing interactive 3D viewer. |
| 9. STRING/FunCoup interaction information | `GET /api/transcription-factors/{tf_id}/interactions` or filtered/paginated `GET /api/interactions?tf_id=...&source_database=...&min_score=...`; display partner, accessions, combined/evidence scores, and source. | Table skeleton; no linked interactions is a normal state; explain source and score; retry API failures. External interaction partners are valid and need not be TF records. |
| 10. Cytoscape network images | Display `cytoscape_image_path` values from interaction responses, deduplicated by unique path per focal TF. The same interaction response also contains `string_image_path`. Use existing image files only. | Image skeleton/alt text; no image path is a normal state; broken/unserved image gets a media-specific fallback. Do not parse screenshots or infer nodes/edges from pixels. |
| 11. Research papers and DOI | `GET /api/papers` supports `journal`, `year`, `search`, and pagination; `GET /api/papers/{paper_id}` adds linked TF summaries. Display `title`, authors, journal, year, DOI/URL, PubMed ID, and citation text as available. | Paginated loading; empty search state; no DOI is optional, not an error; 404 and transport errors are explicit. External DOI links use validated API-provided values and safe new-tab attributes. |
| 12. Target genes and pathways | `GET /api/targets` supports `search` and `plant_id`, and `GET /api/targets/{target_id}` adds TF summaries. `GET /api/pathways` supports `pathway_type`/`search`, and `GET /api/pathways/{pathway_id}` adds TF summaries. | Separate resource lists/details with pagination; empty results are normal; unknown detail is 404; null descriptions/types are displayed as unavailable rather than invented. |

The TF list endpoint does not include year as a filter, although the current prototype filters TF records by publication year. The papers API can filter by year, but finding associated TFs from papers would require additional detail requests or client-side association work. This is a genuine API coverage gap for preserving the exact year filter on the TF database page; the preferred resolution is to seek approval for a TF-list `year` parameter (implemented as a relationship filter with distinct TF results) before backend changes. Do not silently imply that `GET /api/transcription-factors?year=...` already works.

## 6. Media and data-serving findings

The current routers do not mount `StaticFiles`, return `FileResponse`, or otherwise serve binary media. They return database path strings. The inspected active database references existing local files:

- 60 PDB paths, all with corresponding files present.
- 36 distinct AlphaFold diagnostic image paths (12 each for PAE, pLDDT, and coverage), all present.
- 32 distinct Cytoscape PNG paths, all present.
- 45 distinct STRING diagram paths, all present.

These are relative repository paths under the existing AlphaFold, STRING, and Cytoscape source/archive directories, not browser URLs. A browser cannot load a local repository path from an API JSON response. A production-ready structure viewer or image gallery therefore needs an approved read-only media delivery arrangement before those features can work: for example, a dedicated static-media host/reverse-proxy mapping, or an explicitly approved backend media route restricted to known data roots and returned as URLs. Do not expose arbitrary filesystem paths or copy the raw archives into the Vite bundle. Preserve the source archives and database paths unless a separate data/hosting plan is approved.

The database contains actual structured interaction rows (`tf_id`, `partner_name`, confidence scores, source); those may be shown as a table. The image assets remain images only. No structured network file was identified in this audit, so no Cytoscape graph should be reconstructed from a screenshot.

## 7. Technical recommendations

### React/Vite and dependencies

- Use a single Vite project rooted at the existing `frontend/` directory, React/React DOM, and the official Vite React plugin. Keep the npm lockfile under version control.
- Use React Router for the page/detail URLs above; route IDs should map to existing integer API IDs.
- Start with the browser `fetch` API in a small shared service layer; Axios is optional and not necessary solely for these JSON GET requests.
- Use local React state and reusable hooks for server requests, filters, pagination, and cancellation. Avoid adding a global state library unless later complexity justifies it.
- Retain the prototype's CSS visual system. Use CSS/SVG icons only if project-owned; no icon asset currently exists.
- For a 3D PDB display, evaluate a maintained browser molecular viewer (for example 3Dmol.js) only after the media URL design is approved. A metadata panel and downloadable/openable PDB fallback are still required. No package is selected or installed in this plan.
- Keep charts lightweight; the current analytics are simple bars and can remain CSS-driven. If a visualization dependency is later proposed, justify it against this small dashboard need.

### API service and environment

- `VITE_API_BASE_URL` should identify the API root ending in `/api`; defaulting to `/api` supports same-origin production and the dev proxy.
- Vite development proxy: proxy `/api` to `http://127.0.0.1:8000` **without rewriting/removing `/api`**, because FastAPI routes include that prefix. Configure a strict or documented development port to match the backend's existing CORS origins.
- In deployment, prefer serving frontend and API on one origin behind a reverse proxy. If they use different origins, configure backend `CORS_ORIGINS` for the actual frontend origin; current CORS defaults already include localhost/127.0.0.1 on Vite's default port 5173.
- Centralize URL/query construction, HTTP status checking, FastAPI error parsing, and abort signals in `services/apiClient.js`; endpoint wrappers should return the backend JSON shape without silently substituting records or counts.
- Do not add a JavaScript data file as a fallback for biological data. If API access is unavailable, show an unavailable/error state.

### Responsive and interaction conventions

Preserve the current mobile breakpoints and color palette. Use accessible labels for search/filter inputs, keyboard-operable controls and routes, focus states, semantic headings, visible focus, and modal focus/escape handling. Keep search/filter state in URL query parameters so views can be bookmarked; reset pagination after filter changes. Use loading skeletons and stable layout to reduce visual shifts.

### API gaps to resolve before dependent features

1. **Media delivery (required):** no PDB/PNG URL endpoint or static mount exists. Approve an architecture for exposing only needed, read-only media before implementing PDB viewing and network/diagnostic images.
2. **TF year filtering (parity):** no `year` filter exists on `/api/transcription-factors`, despite the current prototype having one. Obtain approval for a backend filter or decide to omit/defer that filter in the frontend.
3. **Aggregate analytics (scalability):** no dedicated summary or aggregate endpoint exists. Current totals are available from paginated responses and charts can be computed by reading pages, which is practical for the current dataset but means more requests and full-record transfer as the database grows. A future aggregate endpoint may be considered separately; do not introduce it without approval.

## 8. Implementation order after approval

1. **Baseline and contract tests:** capture current UI behavior and verify frontend endpoint assumptions from `/openapi.json`; keep production database read-only.
2. **Scaffold in `frontend/`:** add Vite/React entry, lockfile, router, environment example, and proxy while preserving the original color tokens, typography, card/modal treatment, and responsive layout. Keep the existing HTML as Vite's document entry; remove embedded record data only when replacing it with API-rendered content.
3. **API client and shared states:** implement URL/query construction, abortable requests, response/error handling, pagination hooks, loading/empty/error/retry components.
4. **Core atlas:** implement navigation, dashboard, paginated TF list, server-backed search/filters, and TF dossier. Use backend results only.
5. **Related catalogues:** implement plant/family/stress/paper/target/pathway list and detail views with direct API-backed links.
6. **Protein and interaction views:** implement sequence display/FASTA formatting and interaction tables from API responses. Start the structure/image viewer only after the media-serving approach has approval and working URLs.
7. **Parity and refinement:** restore charts from API-derived data; resolve the TF/year filter decision; refine responsive, keyboard, accessibility, and scientific provenance presentation.
8. **Verification:** run build/lint/unit tests and browser integration against the running FastAPI app, validate empty/error/loading behavior and media delivery, and rerun the full backend suite.

## 9. Testing strategy

- **Build/lint:** `npm ci`, `npm run build`, and the selected frontend lint command; no dependencies should be installed until implementation approval.
- **Unit tests:** API client URL/query encoding, pagination transitions, response/error parsing, aborted searches, DOI link rendering, FASTA formatting from API-returned values, chart aggregation, and media path-to-URL mapping once defined.
- **Component tests:** TF card, filters, pagination, detail sections, sequence panel, image gallery, and structure viewer states.
- **Integration/E2E:** run Vite against FastAPI; verify health, list filters, pagination, search, route navigation, dossier associations, empty sequence/structure/interactions, 404 detail, unavailable API, and retry. Confirm data displayed is returned from API calls, not embedded mock biological rows.
- **Media tests:** after a media route/host is approved, verify that each allowed file type/path resolves, unsupported paths are denied, returned content types are correct, and PDB/image assets are reachable from the browser.
- **Regression:** preserve the prototype design and its behavior where supported by the API; verify at desktop, tablet, and mobile widths. The existing backend test suite must remain at least the approved baseline of 89 passing tests.

## Risks and dependencies

- Relative database paths are not browser URLs. Media delivery is a prerequisite for PDB and image display.
- Prototype TF-by-year filtering cannot be mapped to the current TF-list query without an API enhancement or a less efficient association strategy.
- Dashboard counts/charts derived from page-by-page API requests can become expensive if the dataset grows.
- Several API fields are optional; components must present unavailable data rather than infer/fabricate it.
- API list endpoints cap `page_size` at 100; client code must follow `total_pages` rather than assuming one-page results.
- Static network images are not structured graph data. Use the actual interaction rows for any tabular display and never infer edges from pixels.
- Existing Git status was already dirty from Phases 6.5B–6.5D before this planning change. Preserve the staged environment/bytecode deletions and prior local work; do not interpret those pre-existing changes as Phase 7A changes.

## Phase 7A conclusion

The existing frontend is a polished but static, single-page workbook prototype with no external assets or backend integration. The FastAPI API already covers most core catalogue, detail, search, sequence, structure metadata, interaction, and literature needs. The two implementation blockers requiring decisions are binary media delivery and TF year filtering. This report is the proposed frontend plan only; implementation awaits approval.
