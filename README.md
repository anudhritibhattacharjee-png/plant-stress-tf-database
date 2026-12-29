# PhytoStress TF Atlas

PhytoStress TF Atlas is a research website and FastAPI API for exploring
curated plant transcription factors and the stress-response literature and
biological records associated with them. Protein sequences, AlphaFold
structure metadata, and STRING/FunCoup interaction records are served as
database-backed data; the frontend does not contain a separate biological
dataset.

## Application features

- React/Vite dashboard with totals retrieved from API pagination metadata.
- Searchable, filterable, paginated transcription-factor catalogue.
- Individual TF profiles with plant/family metadata, stress associations,
  papers, identifiers, sequences, structure metadata, interactions, targets,
  and pathways where data are available.
- Search, source filtering, and client-side sorting of the records already
  returned for a TF profile.
- Accessible loading, error, empty, retry, and unavailable-data states.

The current frontend routes are `/`, `/transcription-factors`, and
`/transcription-factors/:tfId`. The legacy `/explorer` route redirects to the
catalogue. Separate plant, family, stress, paper, target, or pathway catalogue
pages are not implemented.

## Technologies

- **Frontend:** React, React DOM, React Router, Vite.
- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic, SQLite.
- **Migrations and tests:** Alembic and pytest.

The package lockfiles and dependency manifests are in `frontend/`; no frontend
state-management, charting, or visualization package is currently required.

## Project layout

```text
backend/
  app/
    routers/       FastAPI routers
    schemas/       Public Pydantic request/response schemas
    models/        SQLAlchemy models
    config.py
    database.py
  tests/           Backend tests, including isolated-database fixtures
  requirements.txt
frontend/
  src/
    components/
    hooks/
    pages/
    services/      API client and endpoint wrappers
    styles/
  prototype-reference/index.html
  index.html
  package.json
  package-lock.json
  vite.config.js
migrations/        Alembic environment and revision history
scripts/
  importers/       Data import implementations
  validators/      Read-only data validation scripts
docs/              Phase and deployment-readiness reports
phytostress.db     Canonical development database
```

The original HTML prototype is preserved at
`frontend/prototype-reference/index.html`; it is not the active React entry
point.

## Run locally

Use Python 3.14.6 with the packages in `backend/requirements-dev.txt`, and
Node.js 20.19+ or 22.12+ (required by the installed Vite 8 toolchain).

Install the pinned development, test, import and migration dependencies from
the repository root:

```powershell
python -m pip install -r backend\requirements-dev.txt
```

For the API runtime only, install `backend\requirements.txt`.

Start the API from the repository root:

```powershell
uvicorn backend.app.main:app --reload
```

The compatibility entry point remains available:

```powershell
uvicorn backend.api.main:app --reload
```

The liveness endpoint is `/api/health/live`; database readiness is checked at
`/api/health/ready`. The existing `/api/health` route remains as a
backward-compatible readiness check. Interactive API documentation is at
`/docs`, and its OpenAPI document is at `/openapi.json`.

Install frontend dependencies and start Vite from `frontend/`:

```powershell
npm ci
npm run dev
```

Vite listens on `http://127.0.0.1:4173` and proxies `/api` requests to
`http://127.0.0.1:8000` without removing the `/api` prefix. To create a
production frontend bundle, run this from `frontend/`:

```powershell
npm run build
```

The generated static bundle is `frontend/dist/`. A production static host must
serve the built files and return `index.html` for frontend routes while
forwarding `/api/*` to FastAPI. No production host or deployment configuration
is included in this repository.

## Configuration and data

The canonical development database is `phytostress.db` in the repository
root. The API resolves its default SQLite path independently of the current
working directory. `backend/.env` is optional and is excluded from Git; use
`backend/.env.example` as the setting reference. Do not copy secrets into
example files.

| Backend variable | Development | Production |
|---|---|---|
| `ENVIRONMENT` | Optional; defaults to `development`. Accepted values are `development` and `production`. | Required; set to `production`. |
| `DEBUG` | Defaults to `true`. | Required to be explicitly `false`; startup rejects `true`. |
| `DATABASE_URL` | Optional; defaults to the repository-root `phytostress.db`. Relative SQLite paths resolve from the repository root. | Must be explicitly set to the durable production database URL/path. |
| `CORS_ORIGINS` | Optional. Local origins for ports 3000, 4173, and 5173 on `localhost` and `127.0.0.1` are allowed. Additional exact origins may be supplied. | Required: a non-empty list of exact trusted frontend origins. |
| `API_V1_PREFIX` | Optional; defaults to `/api`. | Optional; defaults to `/api`. |
| `RATE_LIMIT_REQUESTS` | Defaults to 120 API requests per client IP per 60 seconds. | Defaults to 120 API requests per client IP per 60 seconds. |
| `RATE_LIMIT_WINDOW_SECONDS` | Defaults to 60 seconds. | Defaults to 60 seconds. |
| `HEALTH_RATE_LIMIT_REQUESTS` | Defaults to 240 health requests per client IP per window. | Defaults to 240 health requests per client IP per window. |
| `TRUSTED_PROXY_CIDRS` | Optional; forwarded headers are ignored when absent. | Required: set only to verified ingress proxy CIDRs. |

`CORS_ORIGINS` accepts a comma-separated string or JSON array of origins,
for example `http://localhost:4173,http://127.0.0.1:4173` or
`["https://atlas.example.invalid"]`. Each entry must be an exact `http` or
`https` origin: no wildcard, path, query, fragment, or embedded credentials.
Production startup fails with a configuration error if origins are missing
or invalid, `DATABASE_URL` is not explicit, or debug mode is enabled. Replace
the `.invalid` placeholder with the exact operator-controlled frontend
origin(s); do not add a trailing slash or path.

The current frontend makes unauthenticated JSON `GET` requests and explicitly
omits browser credentials. Cross-origin credentials/cookies are not needed.
The API therefore disables credentialed CORS, allows only `GET`, and permits
only `Accept` and `Content-Type` request headers. CORS is not authentication.

Anonymous `GET` requests under the API prefix are limited in-process to 120
requests per client IP per 60-second fixed window by default. Liveness and
readiness share a separate 240-request allowance. Excess requests receive
HTTP 429 and a `Retry-After` header. The limits reset when the process restarts
and are not shared across instances; deployment must remain single-instance
or use an approved shared rate-limit store later. `OPTIONS` preflights are not
counted. `X-Forwarded-For` is ignored unless the direct peer belongs to a
configured `TRUSTED_PROXY_CIDRS` network. Confirm Render's ingress proxy
addresses and configure only those trusted ranges; without them requests are
bucketed by the direct peer address. Production startup fails until at least
one verified proxy network is supplied. Run Uvicorn with
`--no-proxy-headers` so the application can validate the immediate peer
itself; do not set Uvicorn's forwarded-address trust to `*`.
The Vite `/api` development proxy is same-origin from the browser and remains
the recommended local workflow.

The Vite development proxy uses the default frontend API base `/api`. Set
`VITE_API_BASE_URL` in `frontend/.env` only when the API is served from a
different URL; for example, use
`https://api.example.invalid/api` for a separately hosted API and allow the
exact frontend origin in backend `CORS_ORIGINS`. `VITE_API_BASE_URL` is
compiled into public frontend code and must not contain secrets. The backend
`.env` file and its values must never be exposed to Vite.

Structure, diagnostic, STRING, and Cytoscape source assets are local project
files and are not delivered by the API. No PDB viewer, network image gallery,
or structured network graph is available. Do not copy the database or
biological source archives into a public frontend/static directory. The
canonical and duplicate SQLite databases are Git-tracked, as are 117 biological
source assets (44 FASTA files, 60 PDB files, and 13 `.gz` archives). Their
inclusion in any public repository or release artifact requires a separate
data-distribution and licensing decision.

## Tests and read-only validation

Run the backend tests from the repository root:

```powershell
python -m pytest backend\tests -q
```

The test fixtures use an isolated temporary database. Do not run imports or
migrations against the production/canonical database for routine testing.

The read-only validators can be run from the repository root:

```powershell
python scripts\validators\validate_data.py
python scripts\validators\validate_fasta.py
python scripts\validators\validate_alphafold.py
python scripts\validators\validate_string.py
```

The frontend package defines `dev`, `build`, `preview`, and `test` scripts.
`npm test` uses Node's built-in test runner to check the Vite API proxy
configuration; it does not replace component or browser-based feature tests.
Browser checks for a feature or release are performed separately and should
be reported as manual browser verification.

## Known limitations

- The TF-list API does not provide a TF-by-publication-year filter or
  whole-result sorting.
- Related biological resource catalogue pages are not yet implemented.
- Interaction sorting and filtering are client-side and apply only to the
  complete interaction array for the loaded TF profile; repeated source
  records are retained.
- Interaction focal-protein identity and source mappings do not support a
  scientifically reliable graph.
- Local PDB and network image assets are not served; structure pages show
  metadata only, not a 3D viewer.
- No production deployment, authentication layer, public media service, or
  production database backup process is configured.
