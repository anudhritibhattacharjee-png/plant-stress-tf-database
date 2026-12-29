# Phase 8J5 — Frontend, Linux and Mobile Verification Report

**Status:** Verification complete for available environments. No application source, deployment package, database, research file, or Git index state was modified.

## 1. Executive summary

Phase 8J5 produced the following results:

| Check | Classification | Result |
|---|---|---|
| Windows/Node environment | VERIFIED | Node.js v26.13.0 and npm 11.20.0 were available. |
| WSL/Linux environment | VERIFIED | Ubuntu 24/26 WSL environment was running. `wsl --status` reported Ubuntu Running, WSL 2. |
| Frontend dependency installation | VERIFIED | `npm ci` installed 25 packages and found 0 vulnerabilities in a temporary copy. |
| Frontend production build | VERIFIED | Vite 8.3.5 built 38 modules successfully. |
| Linux backend dependency installation | VERIFIED | Python 3.14.4 installed the pinned runtime requirements successfully; `pip check` reported no broken requirements. |
| Linux core API/schema/CORS/rate-limit tests | VERIFIED | 54 tests passed with 0 failures. |
| Linux API smoke tests | VERIFIED | Liveness, readiness, TF pagination, plants, families, stress conditions, and unknown-TF 404 behavior passed. |
| Mobile 375 x 812, 390 x 844, and 768 x 1024 | NOT VERIFIED | The available browser canvas provided a fixed 250 x 588 viewport and no device-width or viewport-resize control. |
| 72-file package integrity | VERIFIED | 72 files matched 72 manifest entries, with no missing, extra, or hash-mismatched files. |
| Canonical database and biological-source integrity | VERIFIED | Canonical database hash and integrity, 17 table counts, 864-file manifest, and prototype/workbook fingerprints remain unchanged. |
| Original Git state | VERIFIED | Pre-existing repository changes remain unchanged; only this report was added. |

The frontend build gap reported by earlier phases is resolved. Linux compatibility is partially verified: dependency installation, core backend tests, application startup, and representative API smoke tests passed. A full regression suite was also attempted, but the research-ingestion and validator portions cannot be considered complete in an isolated package copy because source archives and some fixtures are excluded by the 72-file package.

## 2. Environment details

### Windows tools

- Node.js: `v26.13.0`
- npm: `11.20.0`
- npm invocation used the npm CLI entry point directly because PowerShell script execution blocked `npm.ps1`.
- Python: `3.14.6` in Windows
- WSL: installed, Ubuntu distribution running under WSL 2
- Docker: NOT AVAILABLE

### Linux tools

- Linux distribution: Ubuntu 26.04.1 LTS
- Linux Python: `3.14.4`
- Virtual environment: created successfully under `/tmp/`
- Browser: shared browser canvas; fixed width only

The browser canvas did not expose device emulation or viewport resizing. It reported an actual page viewport of `250 x 588` pixels and no ability to change this to 375, 390, or 768 pixels.

## 3. Frontend dependency installation

All frontend operations were performed in a temporary copy of the approved package:

```powershell
Copy-Item -Path $approvedPackage -Destination $env:TEMP\phyto-frontend-verify -Recurse
Set-Location $env:TEMP\phyto-frontend-verify\frontend
node C:\Program Files\nodejs\node_modules\npm\bin\npm-cli.js ci
```

Exact package state:

- Existing `frontend/package.json`: present.
- Existing `frontend/package-lock.json`: present.
- Dependency installation command: `npm ci`
- Result: 25 packages installed, 26 packages audited.
- Vulnerability result: 0 vulnerabilities found.
- Lockfile/package versions: unchanged.
- Approved package: not modified.

## 4. Frontend production build

The temporary copy used the existing build script:

```powershell
node C:\Program Files\nodejs\node_modules\npm\bin\npm-cli.js run build
```

Result:

- Vite: `8.3.5`
- Modules transformed: 38
- Exit: success
- Build time: 193 ms in the initial clean build
- Generated temporary assets:
  - `dist/index.html` 0.60 kB
  - `dist/assets/index-C9O81cy8.css` 17.81 kB
  - `dist/assets/index-CSnuU1LV.js` 213.48 kB

Classification: **VERIFIED**.

No package version or lockfile update was performed.

## 5. Linux backend dependency installation

The approved package was copied to `/tmp/phyto-linux-package` in WSL. A temporary virtual environment was created and dependencies were installed from the package:

```bash
python3 -m venv /tmp/phyto-linux-venv
source /tmp/phyto-linux-venv/bin/activate
python -m pip install -r /tmp/phyto-linux-package/backend/requirements.txt
python -m pip check
```

Result:

- Linux Python: `3.14.4`
- FastAPI `0.142.2`
- Uvicorn `0.54.0`
- SQLAlchemy `2.1.3`
- Pydantic `2.13.5`
- Pydantic Settings `2.15.0`
- Installation: succeeded
- `pip check`: no broken requirements

Classification: **VERIFIED**.

## 6. Linux backend test results

The existing test suite was copied only into a temporary Linux test workspace. A disposable copy of the isolated candidate database was placed there. The canonical database was not opened or written.

### Core deployment-relevant tests

Executed:

- `backend/tests/test_api.py`
- `backend/tests/test_database_schema.py`
- `backend/tests/test_cors_config.py`
- `backend/tests/test_health_and_rate_limit.py`

Result:

- 54 passed
- 0 failed
- 21 warnings

Coverage included API endpoints, database schema behavior, CORS behavior, liveness/readiness behavior, and rate limiting.

Classification: **VERIFIED**.

### Additional validator subset

A broader deployment-relevant subset including validators returned:

- 56 passed
- 3 failed
- Failures were limited to validator tests that require the excluded original FASTA/AlphaFold source context

Classification: **FAILED** for the three validator cases, **NOT VERIFIED** for a complete validator suite in the isolated package. The failures do not demonstrate a core application regression and are recorded as source-environment limitations.

### Full-suite attempt

The first complete test collection attempt could not complete because the temporary test workspace initially lacked `scripts/` and data fixtures. After copying the scripts and JSON fixture directories, the suite reached execution:

- 89 passed
- 21 failed
- 8 errors

The result was not a clean pass. Failures/errors were concentrated in importer/validator tests that need excluded source directories and research fixtures. This full-suite attempt does not establish Linux failure for the 72-file runtime package, and it is not a valid package-only test result because the package intentionally excludes importer and research inputs.

Classification: **NOT VERIFIED** for the research-ingestion suite.

## 7. Linux API smoke-test results

The approved package backend was started in WSL on loopback port `8011` and later loopback port `8000` using a disposable SQLite copy and explicit environment values.

| Check | Result |
|---|---|
| `GET /api/health/live` | 200, `{"status":"ok"}` |
| `GET /api/health/ready` | 200, `{"status":"ready"}` |
| Paginated TF collection | 200; page 1 returned the requested 5-record payload |
| Plants collection | 200 |
| Families collection | 200 |
| Stress-condition collection | 200 |
| Unknown TF ID `999999` | 404 with “Transcription factor with id 999999 not found” |

Classification: **VERIFIED**.

The smoke test did not use the canonical database.

## 8. Mobile viewport verification

The temporary frontend preview was started with `VITE_API_BASE_URL=http://127.0.0.1:8000/api` and verified in the browser canvas. The dashboard and TF catalogue loaded successfully with API data.

Verified browser behavior:

- Dashboard loaded with backend connected.
- TF catalogue loaded 63 records.
- Search for `DOF` returned 11 matching records.
- Plant/family/stress filter controls were present.
- Catalogue pagination controls were present.
- TF profile `OsDOF18` loaded with sequence, stress, publication, identifier, target, pathway and interaction data.
- Interaction search for `Q7FAN8` filtered the interaction table from 7 to 1 record.

The available browser canvas provided only a 250 px wide viewport and 588 px height. It exposed no device toolbar or resize action. Therefore checks at the three required sizes could not be performed:

| Required viewport | Classification |
|---|---|
| 375 x 812 | NOT VERIFIED |
| 390 x 844 | NOT VERIFIED |
| 768 x 1024 | NOT VERIFIED |

A screenshot capture was made from the browser canvas for the dashboard and catalogue at the actual 250 px canvas width. Because no persistent screenshot export path was provided by the canvas action, no screenshot file was added to the repository or package.

Visual checks at this actual width did not reveal a detected horizontal document overflow; the canvas reported `document.documentElement.scrollWidth` equal to `235` and `clientWidth` equal to `235`. This is not equivalent to verification at the required mobile widths.

## 9. Package manifest verification

The deployment package at `..\phytostress-github-release-candidate\` was rechecked against `docs/phase8J1_deployment_repository_package_report.md`.

Results:

- Package files: 72
- Manifest entries: 72
- Missing files: 0
- Unexpected files: 0
- SHA-256 mismatches: 0
- `backend/requirements.txt` present
- `backend/requirements.txt` SHA-256: `1723e86477c09614dc6afb02418fb26392f1f74c2bdba2ffd80b91f0822a32bd`

No database, `.env`, credential, Git history, cache, build output, or research archive was added to the package. Temporary `node_modules` and `dist` output existed only in the temporary verification copy.

Classification: **VERIFIED**.

## 10. Database and Git integrity verification

### Canonical database

- SHA-256: `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`
- SQLite `PRAGMA integrity_check`: `ok`
- 17 table counts matched the established baseline:

| Table | Count |
|---|---:|
| alembic_version | 1 |
| import_audits | 1 |
| pathways | 110 |
| plants | 30 |
| protein_interactions | 489 |
| protein_sequences | 46 |
| protein_structures | 60 |
| research_papers | 60 |
| stress_conditions | 21 |
| target_genes | 75 |
| tf_families | 23 |
| tf_identifiers | 92 |
| tf_paper_associations | 63 |
| tf_pathway_associations | 121 |
| tf_stress_associations | 89 |
| tf_target_associations | 76 |
| transcription_factors | 63 |

Classification: **VERIFIED**.

### Biological-source manifest

The four biological source roots recomputed to:

- File count: 864
- Combined size: 207,905,575 bytes
- Manifest SHA-256: `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`

Both HTML prototypes remained 78,038 bytes with SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.

Additional source fingerprints also remained unchanged:

- Workbook: 27,923 bytes, SHA-256 `9c128717a4a6aad9f9c2abf992f620cd0c69120cf4e0e3745e4fb1059cc39c6d4`
- Curated JSON: 67,975 bytes, SHA-256 `5ba11e541a405acc3ecff2283079598adeee26afc7619779c8106ef51ed7e9d9`
- Test JSON: 5,122 bytes, SHA-256 `7a9be95e2950f821f0d9437ebf58a9d5edb4ea282335f81a2bd33b15667528a6`

### Original Git status

The repository retained all pre-existing staged, unstaged, and untracked work. No staging, reset, stash, clean, commit, push, merge, or file restoration was performed.

The only new in-repository file is `docs/phase8J5_frontend_linux_mobile_verification_report.md`.

Classification: **VERIFIED**.

## 11. Remaining blockers

| Blocker | Status | Required next action |
|---|---|---|
| Required mobile viewport widths | NOT VERIFIED | Use a browser environment with device/viewport emulation for 375 x 812, 390 x 844, and 768 x 1024. |
| Research-ingestion/full validator suite | NOT VERIFIED | Run in a controlled original-repository test environment with all 864 source assets and approved temporary fixtures; do not substitute the canonical database. |
| Render trusted-proxy CIDRs | BLOCKED | Obtain authoritative provider forwarding/CIDR evidence or adopt an approved alternative. |
| Scientific database redistribution and attribution | REQUIRES OWNER APPROVAL | Keep the database private and excluded until source-specific permissions and attribution are approved. |
| Public/private repository and deployment authorization | REQUIRES OWNER APPROVAL | No repository, upload, deployment, or public release was authorized. |

## 12. Recommended corrective actions

1. Complete the three required mobile viewport checks in a browser tool that supports viewport/device emulation and export persistent screenshots.
2. Do not change application code for the current unverified mobile widths without a demonstrated layout defect.
3. For complete research-ingestion testing, prepare a separate controlled test workspace containing the 864 source assets and approved fixtures, then run the suite read-only or against disposable copies. This is distinct from deployment-package verification.
4. Keep the deployment package unchanged until the scientific-data and Render proxy blockers are resolved.
5. After owner approval, create a separate corrective or verification phase for any test failures that reproduce outside temporary-fixture limitations.
