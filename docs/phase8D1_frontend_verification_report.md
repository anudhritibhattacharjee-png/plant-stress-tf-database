# Phase 8D.1 — Frontend Toolchain Setup and Verification

## Summary

Frontend verification is complete. Node.js was obtained as a checksum-verified
portable runtime in a temporary directory, not installed system-wide. Frontend
dependencies were installed from the existing npm lockfile into a temporary
copy of `frontend/`; the worktree's frontend files and existing `node_modules`
were not replaced or staged.

## Toolchain and dependency installation

- Frontend lockfile: `frontend/package-lock.json`, lockfile version 3.
- Locked Vite: 8.3.5; its engine requirement is Node `^20.19.0 || >=22.12.0`.
- Locked React plugin: `@vitejs/plugin-react` 6.1.2; its engine requirement
  matches Vite.
- Runtime used: Node.js **v22.16.0**, npm **10.9.2**.
- The official Node.js Windows x64 archive was downloaded from the Node.js
  distribution site and verified against its published SHA-256:
  `21c2d9735c80b8f86dab19305aa6a9f6f59bbc808f68de3eef09d5832e3bfbbd`.
- `npm ci --no-audit --no-fund` succeeded in the temporary frontend copy
  (`added 25 packages`). It used the existing package lock without changing
  package versions or the repository's dependency files.
- The portable runtime and temporary frontend copy were kept outside the
  repository. No system-wide installation or machine-level configuration
  change was made.

## Frontend verification

| Check | Result |
|---|---|
| Vite proxy configuration test (`npm test`) | **Passed: 1 test.** Confirms host `127.0.0.1`, port `4173`, strict port behavior, and `/api` proxy target `http://127.0.0.1:8000` with `changeOrigin`. |
| Production build (`npm run build`) | **Passed.** Vite 8.3.5 transformed 38 modules; JavaScript bundle 213.48 kB (67.52 kB gzip), CSS 17.81 kB (4.34 kB gzip). |
| Actual `/api` proxy request | **Passed.** A request to `http://127.0.0.1:4173/api/health` returned `{"status":"ok","database":"connected"}` through Vite to FastAPI. |
| Expected paginated API response | **Passed.** A proxied `GET /api/transcription-factors?page=1&page_size=1` returned HTTP 200 with `items`, `total`, `page`, `page_size`, and `total_pages`; one item was returned and `total` was 63. |
| Browser catalogue | **Passed.** The catalogue rendered its API-backed filters and records; navigating to page 2 and page 3 loaded the expected records. |
| Browser API credentials | **Passed.** Instrumenting the browser's real `fetch` during pagination showed the API request options used `credentials: "omit"`. |
| Browser runtime events | No `window` errors or unhandled promise rejections were captured during the page-navigation check. The browser canvas does not expose a complete developer-console log. |

The local Vite proxy is same-origin from the browser, so the real frontend
request did not depend on cross-origin CORS headers. The backend integration
server used a temporary copy of the canonical SQLite database; the canonical
database was not used for the live proxy request.

## CORS compatibility

- The configured development origin `http://127.0.0.1:4173` received an
  `OPTIONS` preflight response with HTTP 200, exact
  `Access-Control-Allow-Origin`, and `Access-Control-Allow-Methods: GET`.
- No `Access-Control-Allow-Credentials` header was returned.
- An untrusted origin received HTTP 400 and no allow-origin header.
- A server start attempt with the shell's inherited wildcard origin setting
  was rejected by settings validation before the server could start. The
  integration server was then launched with explicit local origins scoped to
  that process only; no inherited or machine-level environment setting was
  changed.
- The complete backend suite passed, including tests for wildcard/malformed
  origin rejection, required production origins, explicit production
  `DATABASE_URL`, `DEBUG=false`, GET-only preflights, and disabled credentialed
  CORS.

No CORS policy or API contract was weakened to enable frontend testing.

## Backend regression suite

`python -m pytest backend\tests -q` completed with **104 passed, 0 failed,
0 skipped**. Pytest reported 1,237 deprecation warnings: one Starlette/httpx
warning and existing SQLAlchemy `datetime.utcnow()` warnings in schema and
import tests.

## Git and preservation

No commit, push, merge, staging, reset, stash, or discard operation was
performed. Existing staged, unstaged, and untracked work was preserved. The
temporary dependency installation, production build, and server-side
integration database were outside the repository. `git diff --check` and
`git diff --cached --check` passed.

The only new repository file for this phase is this report. Application
functionality, backend code, CORS configuration, databases, and biological
assets were not modified for frontend toolchain setup.

## Remaining limitations

No production deployment or end-to-end testing against a production host was
performed. Browser verification covered the catalogue and paginated API
requests; browser console logs were not directly available from the canvas,
although no runtime `window` errors or unhandled rejections were observed.
