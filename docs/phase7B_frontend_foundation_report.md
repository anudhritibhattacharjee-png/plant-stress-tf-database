# Phase 7B — React/Vite Frontend Foundation Report

## Outcome and scope

Phase 7B establishes a React/Vite application in the existing `frontend/`
directory and connects its dashboard to the existing FastAPI health endpoint.
It is a foundation, not the full frontend integration: the data explorer is a
placeholder, and biological catalogue/profile views, search, filters, sequence
and structure viewers, interaction displays, and API-backed records have not
been implemented.

The React source contains no hardcoded transcription factor records, sequences,
structures, or interaction records. The original HTML prototype is preserved
byte-for-byte at `frontend/prototype-reference/index.html`; its SHA-256 is
`63B8013D87AA5947C89AC6E4FCCFC19A9A85A200FCEF2C4CBB5EE8FDA2C1CD95`, matching
the preserved reference HTML. The new `frontend/index.html` is the Vite host
document.

No backend source, API contract, production database, migration, biological
source file, or asset was changed in this phase. No files were staged,
committed, pushed, or merged.

## Frontend structure

```text
frontend/
├── .env.example
├── .gitignore
├── index.html
├── package.json
├── package-lock.json
├── prototype-reference/
│   └── index.html
└── src/
    ├── App.jsx
    ├── main.jsx
    ├── components/
    │   └── HealthStatus.jsx
    ├── hooks/
    │   └── useHealthStatus.js
    ├── pages/
    │   ├── DashboardPage.jsx
    │   ├── ExplorerPlaceholder.jsx
    │   └── NotFoundPage.jsx
    ├── services/
    │   └── apiClient.js
    └── styles/
        └── global.css
```

`public/`, `assets/`, and additional feature-specific folders were not added:
the prototype is a single HTML document with inline styling and JavaScript and
has no separate image, icon, or asset files to migrate. The generated
`node_modules/` and `dist/` folders are ignored by `frontend/.gitignore`.

## Implementation details

- **React and routes:** `main.jsx` mounts the app under `BrowserRouter`.
  `App.jsx` provides the overview, data-explorer placeholder, and not-found
  routes, plus shared navigation and footer.
- **Dashboard and visual styling:** The dashboard introduces the atlas and
  displays backend connection state. The responsive dark-green styling in
  `src/styles/global.css` follows the prototype's scientific theme. It does not
  yet recreate the prototype's biological-data interface.
- **API service:** `src/services/apiClient.js` uses `VITE_API_BASE_URL`, default
  `/api`, and exposes `getHealth()` through a reusable JSON request helper. It
  reports network errors, HTTP/API errors, and invalid JSON distinctly, and
  supports abort signals.
- **Connection state:** `useHealthStatus.js` checks for
  `{"status":"ok","database":"connected"}`, distinguishes checking, connected,
  unavailable, and request-failed states, and supports retry. The component
  announces state changes accessibly.
- **Development configuration:** Vite listens on `127.0.0.1:4173` with strict
  port selection and proxies `/api` unchanged to `http://127.0.0.1:8000`.
  FastAPI already serves health at `/api/health`, so no path rewrite is needed.
  Port 5173 could not be bound in this environment (`EACCES`); 4173 was
  verified and is the configured development port.
- **Environment and package management:** `.env.example` documents the
  frontend API base URL. Dependencies are React/React DOM 18.3, React Router
  DOM 7, Vite 8, and `@vitejs/plugin-react` 6. The lockfile records the
  resolved install. The updated dependency set passed `npm audit` with zero
  reported vulnerabilities.

Run the development server from `frontend/`:

```powershell
npm run dev
```

The default API base is the same-origin `/api` path. Set
`VITE_API_BASE_URL` when the frontend must contact another API origin. The Vite
development proxy avoids browser cross-origin requests during local
development. A deployment that serves the frontend and API on different
origins must configure the backend's CORS allowed origins for the deployed
frontend; this phase does not change backend CORS settings.

## Verification

| Check | Result |
|---|---|
| `npm run build` | Passed with Vite 8.3.5; 28 modules transformed. |
| `npm audit` | Passed; 0 info, low, moderate, high, or critical advisories. |
| Vite homepage | HTTP 200 on `http://127.0.0.1:4173/`; served the React entry. |
| Vite `/api/health` proxy | HTTP 200; returned `{"status":"ok","database":"connected"}` from FastAPI. |
| API client scenarios | Healthy response, network failure, HTTP 503, and HTTP 500 handling exercised through the Vite module loader. |
| Backend pytest suite | 89 passed, 0 failed, 0 skipped, 0 errors; 1,237 deprecation warnings. |
| Production database | SHA-256 and all 17 table counts matched the pre-test baseline. |
| Prototype preservation | Original and preserved-copy SHA-256 hashes match exactly. |
| `git diff --check` | Passed. |

The 89-test backend result was obtained during this Phase 7B work against the
isolated test database. The health smoke test used the existing backend server;
the temporary Vite process used for the proxy check was stopped afterward.

### Production database integrity

Pre- and post-test SHA-256:

`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

The final read-only table-count check returned the following values; each
matched the recorded pre-test count:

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

## Files created or modified for Phase 7B

Created:

- `frontend/.env.example`
- `frontend/.gitignore`
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/prototype-reference/index.html`
- `frontend/src/App.jsx`
- `frontend/src/components/HealthStatus.jsx`
- `frontend/src/hooks/useHealthStatus.js`
- `frontend/src/main.jsx`
- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/pages/ExplorerPlaceholder.jsx`
- `frontend/src/pages/NotFoundPage.jsx`
- `frontend/src/services/apiClient.js`
- `frontend/src/styles/global.css`
- `frontend/vite.config.js`
- `docs/phase7B_frontend_foundation_report.md`

Modified:

- `frontend/index.html` — now the Vite host document; the former prototype
  content is preserved in the byte-identical copy above.

No files were removed by Phase 7B. Existing staged and unstaged changes from
earlier phases remain in the worktree and index; the phase's new files were
not staged.

## Limitations and next implementation boundary

- The explorer route is a placeholder and does not fetch biological data.
- The health endpoint is the only API endpoint called by the new frontend.
- The previous prototype's embedded records remain only in the preserved HTML;
  they are not React application data.
- The backend currently returns local PDB/PNG paths and does not serve these
  files as HTTP media. A later phase must decide and implement a safe media
  delivery approach before adding structure-file downloads/viewers or Cytoscape
  image views.
- A transcription-factor-by-publication-year filter is not currently exposed
  by the TF API; adding it would require an approved backend/API change.
- A full React conversion of the prototype and its planned API-backed pages is
  outside Phase 7B and remains for subsequent implementation.
