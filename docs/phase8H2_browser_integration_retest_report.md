# Phase 8H.2 — Local Browser Integration Retest Report

**Review date:** 2026-11-03
**Result:** Local desktop browser integration passed against the isolated candidate's application snapshot and test database copy. No application or candidate change was made.

## Executive summary

The prior `ERR_CONNECTION_REFUSED` was caused by the preview servers not listening when the browser tried to navigate, rather than a reproduced catalogue/application failure. At this retest's start, ports 8000 and 4173 had no listener. FastAPI started successfully on `127.0.0.1:8000`; Vite could not bind its configured `127.0.0.1:4173` port (`EACCES`), but started successfully on `127.0.0.1:5173` using a CLI port override. Port 5173 is included in the documented development CORS allowlist. Once both services were listening, dashboard and catalogue routes rendered and the Vite `/api` proxy returned live FastAPI responses.

Browser checks passed for dashboard data, catalogue search, plant/family/stress filters, pagination, an AtDOF5.8 profile, sequence and structure metadata, interaction search/sorting, and the unknown-TF state. Desktop screenshots were captured in the browser canvas. Narrow/mobile-width verification remains **NOT VERIFIED** because the browser canvas did not permit resizing its 1280×720 viewport.

## Preservation and test environment

- The original repository was not used as the server working tree. A temporary copy of the isolated Phase 8H candidate's 72 `source/` files was made under `%TEMP%`; the separate candidate `local-test-data\phytostress.db` was copied to the same temporary workspace for API reads. No canonical root database was configured.
- The candidate source file manifest still matched all 73 files in the Phase 8H report (72 source files plus the local-only database). The candidate database and temporary database copy were both 786,432 bytes with SHA-256 `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`.
- Candidate sentinel fingerprints remained unchanged: frontend lockfile SHA-256 `66ae4a068eccb00c5461153a53d5b712bd4b05ed3d6f98bde028d066e3424324`; Vite config SHA-256 `2b969a2dda628f2f724d392ffded09efdbb6220374bd55ac3662b623f951fba2`.
- Runtime setup was temporary only: Python 3.14.6 virtual environment installed the exact candidate `backend/requirements.txt`; `pip check` reported no broken requirements. Portable Node.js v22.16.0/npm 10.9.2 was checksum-verified from the official Node.js distribution. `npm ci --no-audit --no-fund` installed 25 packages in the temporary candidate copy.
- Temporary server processes were stopped after testing; the exact temporary verification directory was removed. The candidate itself was not modified.

## Commands and startup results

From the temporary candidate copy:

```powershell
python -m venv <temp>\venv
<temp>\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
<temp>\venv\Scripts\python.exe -m pip check
<portable-node>\npm.cmd ci --no-audit --no-fund
```

Backend environment used `ENVIRONMENT=development`, `PYTHONPATH=<temp>\candidate-copy`, and `DATABASE_URL` pointing to the temporary copy of the candidate's local test database. The documented FastAPI entry point was started with:

```powershell
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000 --no-proxy-headers
```

Uvicorn started without application startup errors; its log reported “Application startup complete.” Port 8000 was listening on `127.0.0.1`.

The documented Vite command was first attempted:

```powershell
npm run dev -- --host 127.0.0.1
```

It failed with `Error: listen EACCES: permission denied 127.0.0.1:4173`. No process was listening on 4173, and the read-only Windows excluded-port listing did not include 4173; the available evidence does not establish why this environment denied that bind. No Vite configuration change was made. Starting Vite with a documented-port override succeeded:

```powershell
npm run dev -- --host 127.0.0.1 --port 5173
```

Vite 8.3.5 reported ready at `http://127.0.0.1:5173/`. Ports 8000 and 5173 were verified listening before browser navigation. The Vite proxy remained configured for `http://127.0.0.1:8000` and forwarded `/api` without changing the prefix. `VITE_API_BASE_URL=/api` was used in the temporary process; the API client also defaults to `/api` and sets `credentials: "omit"`.

## Endpoint and proxy results

Actual HTTP requests through Vite's `/api` proxy returned:

| Request | Result |
|---|---|
| `GET /api/health/live` | 200 |
| `GET /api/health/ready` | 200 (`{"status":"ready"}`) |
| `GET /api/plants?page=1&page_size=1` | 200 |
| `GET /api/transcription-factors?page=1&page_size=1` | 200 |
| `GET /api/families?page=1&page_size=1` | 200 |
| `GET /api/stress-conditions?page=1&page_size=1` | 200 |
| `GET /api/sequences?page=1&page_size=1` | 200 |
| `GET /api/structures?page=1&page_size=1` | 200 |
| `GET /api/interactions?page=1&page_size=1` | 200 |
| `GET /api/transcription-factors/3/full` | 200 |
| `GET /api/transcription-factors/999999/full` | 404, expected unknown-record response |

A direct backend request with `Origin: http://127.0.0.1:5173` returned 200 and `Access-Control-Allow-Origin: http://127.0.0.1:5173`. Browser requests used the same-origin Vite proxy. The unknown TF 404 was rendered as “Transcription factor not found”; it was not a connection failure.

## Browser checks

The browser canvas used `http://127.0.0.1:5173/`; its viewport was 1280×720. The following desktop checks completed:

| Flow | Result/evidence |
|---|---|
| Dashboard | Rendered “Backend connected” and API totals: 63 TFs, 30 plants, 23 families, 21 stress conditions, 60 publications, 46 sequences, 60 structures, 489 interactions. A dashboard screenshot was captured. |
| TF catalogue route | Loaded with 63 records and all three filter controls. Catalogue screenshot captured; document width was 1265 CSS pixels at a 1280-pixel viewport, with no page-level horizontal overflow. |
| Search | Entering `AtDOF5.8` returned one matching record and one card. |
| Plant filter | Tomato (`Solanum lycopersicum`) returned 8 matching records. |
| Family filter | DOF returned 15 matching records. |
| Stress filter | Salt stress returned 25 matching records. |
| Pagination | Next changed the route to `?page=2`, displayed page 2 of 4 and records 21–40 of 63. |
| TF profile | AtDOF5.8, database ID 3, opened successfully. |
| Sequence metadata | One sequence was shown for Q9FGD6; sequence length 225 amino acids, source file `AtDOF5.8.txt`, and provenance/validation fields rendered. |
| Structure metadata | Five AlphaFold2 structure metadata records rendered, including rank, mean pLDDT, and notes. No structure file/viewer was expected or tested. |
| Interactions | Ten records rendered. Searching `NAC69` reduced the table to one row; ascending score sort placed TCP14 at score 0.434 first. Interaction-section screenshot captured. The source selector offered only “All sources” and “STRING” for this profile, so no alternate source category was available to test. |
| Unknown identifier | `/transcription-factors/999999` displayed the not-found message and back link. |
| Narrow/mobile layout | **NOT VERIFIED.** `window.resizeTo(390,844)` had no effect; the browser remained at 1280×720. No mobile-width claim is made. |

Screenshots are available in the browser canvas history; no screenshot files were added to the repository.

## Console, network, and startup diagnostics

- Browser page instrumentation recorded no application `console.error`, uncaught `error`, or `unhandledrejection` events during the instrumented catalogue/profile navigation. No script/link/image resource errors were recorded.
- API requests made by the application returned successfully. Some in-flight requests were aborted when navigating between routes; these were `AbortError` cancellations during route transitions, followed by successful replacement requests, not failed API responses.
- The unknown-record API 404 is expected application behavior. No unexpected failed application API request was observed.
- Vite emitted repeated development-console warnings from the browser preview host's Tauri IPC bridge: `IPC custom protocol failed, Tauri will now use the postMessage interface instead`. The warning describes fallback to the preview host's `postMessage` path; it did not prevent the page or API proxy from working and was not an application console error.
- The only server startup error was Vite's EACCES bind on configured port 4173. The override to 5173 started successfully; backend startup had no error.

## Resolution of the previous refusal

At this retest's initial probe, neither 4173 nor 8000 had a listener. That matches the browser's earlier `ERR_CONNECTION_REFUSED`: the browser had no running frontend server to connect to, so it could not test catalogue behavior. Starting FastAPI and Vite on the usable ports made dashboard, catalogue navigation, API proxy requests, and profile pages work. The previous refusal is therefore attributable to unavailable preview services at that time, not evidence of an application route defect. Port 4173 separately remains unavailable to bind in this shell due to the observed `EACCES`; changing the port at process launch was sufficient for local verification without editing configuration.

## Git preservation

- Branch: `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`.
- Immediately before creating this report, Git status had 159 paths: 62 staged, 51 unstaged, and 46 untracked. `git status --porcelain=v1 -z` SHA-256 was `dab4c83e3ef991bb3fb0ddec563c9df856baac051056f68c5b1de5d0d2b0e1fe`.
- No Git index, staging, commit, push, branch, reset, stash, or discard operation was performed.
- The only intended repository change is this report. Final status comparison and whitespace checks are recorded after report creation.

## Verified versus unresolved

**Verified:** Windows candidate-copy backend startup, readiness, representative scientific GET endpoints, Vite startup on port 5173, actual `/api` proxy responses, desktop browser flows listed above, candidate manifest and DB-copy hashes, and the absence of an application route failure after server startup.

**Not verified:** Linux compatibility; mobile/narrow viewport; filter behavior for non-STRING interaction sources (none were offered for this profile); production hosting or ingress; and the reason Windows denied Vite's bind on port 4173.

No Phase 8I work was started.
