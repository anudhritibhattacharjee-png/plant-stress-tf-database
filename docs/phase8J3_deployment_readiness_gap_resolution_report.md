# Phase 8J.3 — Deployment Readiness Gap Resolution and Verification

Status: READ-ONLY verification and evidence review only. No GitHub repo creation, deployment, publication, or source-code changes were performed.

## 1. Executive summary

This phase reviewed the unresolved deployment-readiness gaps that remained after Phase 8J.2. The results are deliberately conservative and evidence-based:

- VERIFIED: The original repository remains in its pre-existing state; no destructive or irreversible changes were made during this review.
- VERIFIED: The canonical database hash remains unchanged and the database integrity remains `ok`.
- VERIFIED: The package under review remains the same isolated deployment package and no package files were changed.
- NOT VERIFIED: Linux compatibility.
- NOT VERIFIED: Mobile responsiveness at representative widths.
- NOT VERIFIED: Fresh frontend production build, because the required Node.js/npm toolchain is not available in this environment.
- BLOCKED: Render trusted-proxy configuration, because no authoritative Render mechanism for a verified trusted-proxy CIDR list was identified from official documentation checks.
- REQUIRES OWNER APPROVAL: Scientific database redistribution and attribution rights remain unresolved and the database remains excluded from the package.

The project is not production-ready or public-release ready based on the current evidence. The correct status remains: READY WITH CONDITIONS only for owner review, not for deployment or release.

## 2. Evidence reviewed

The following project artifacts were reviewed before writing this report:

- `docs/phase8J1_deployment_repository_package_report.md`
- `docs/phase8J2_final_deployment_package_owner_review.md`
- `docs/phase8H_deployment_source_isolation_report.md`
- `docs/phase8H1_deployment_readiness_gap_report.md`
- `docs/phase8H2_browser_integration_retest_report.md`
- `docs/phase8G_security_remediation_report.md`
- `docs/phase8E_deployment_plan.md`
- `docs/phase8I1_owner_approval_packet.md`
- `docs/phase8I2_deployment_approval_blocker_report.md`
- `backend/app/config.py`
- `backend/app/main.py`
- `backend/app/rate_limit.py`
- `../phytostress-github-release-candidate/README.md`

The current review did not assume that unverified items had passed.

## 3. Frontend build verification

### Commands and environment checks

The following checks were run in the current environment:

- `node --version` -> not found
- `npm --version` -> not found
- `wsl.exe --status` -> no Linux environment available
- `docker --version` -> not found

Result:

- Node.js/npm: NOT FOUND
- Docker/Linux runner: NOT AVAILABLE

### Verification status

Classification: NOT VERIFIED

### Recommended reproducible verification method

Future verification should use an isolated Node environment, not the original project repository. A safe, reproducible method is:

1. Create a temporary Linux runner or container with Node 20 or 22.
2. Copy or mount the project package at `../phytostress-github-release-candidate/` into that environment.
3. Run:

```sh
cd ../phytostress-github-release-candidate/frontend
npm ci
npm run build
```

4. Record the exit code, warnings, and any build output.

This is the correct method for confirming the frontend build without modifying the original project or package.

### Why the build remains unverified here

The host environment does not provide a current Node toolchain, so the required `npm ci` and `npm run build` commands cannot be completed here without introducing a separate temporary environment. This is a process problem, not a code success claim.

## 4. Linux compatibility verification

### Environment check

The environment check shows:

- `python` exists: `Python 3.14.6`
- `wsl.exe` exists but no Linux distribution is active and no WSL instance is configured for use
- `docker` is not installed

This means there is no actual Linux runtime available in the current environment for a fresh backend verification pass.

### Verification status

Classification: NOT VERIFIED

### Reproducible Linux verification plan

If a Linux verification environment is later made available, the safest pass would be:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
pytest -q
export ENVIRONMENT=production
export DATABASE_URL=sqlite:////tmp/phytostress-test.db
export CORS_ORIGINS=http://localhost:4173
export TRUSTED_PROXY_CIDRS=127.0.0.0/8,::1/128
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Then check:

```sh
curl -sSf http://127.0.0.1:8000/api/health/live
curl -sSf http://127.0.0.1:8000/api/health/ready
```

This would validate the service behavior in a Linux environment without using the canonical database.

## 5. Mobile responsiveness verification

### Current status

The current host does not provide a browser automation stack or a live Vite frontend environment in a mobile viewport context. The earlier browser activity in prior reports remains historical evidence only and does not satisfy a fresh mobile check for this phase.

### Verification status

Classification: NOT VERIFIED

### Target viewport checks for future verification

If the browser environment becomes available, the following representative widths should be checked read-only:

- 375 x 812
- 390 x 844
- 768 x 1024

Check the following at each width:

- Dashboard layout
- Navigation
- TF catalogue table
- Search and filters
- Pagination
- TF profile view
- Interaction table
- Horizontal overflow
- Text readability
- Button and control usability

The project must not modify frontend styling or behaviour during this verification pass.

## 6. Render trusted-proxy findings and authoritative evidence

### Application requirement

The project’s backend config enforces a strict production requirement:

- `TRUSTED_PROXY_CIDRS` is required when `ENVIRONMENT=production`
- A production start fails closed without this value
- Forwarded client IPs are only trusted when the direct peer is inside a configured trusted-proxy network

This is confirmed by:

- `backend/app/config.py`
- `backend/app/rate_limit.py`

The relevant logic is conservative and is not a blanket trust of all `X-Forwarded-For` headers.

### The direct issue

The project reports earlier concluded that Render’s official docs did not provide a verifiable CIDR mechanism for trusted proxies. The current review independently checked official Render docs and found no authoritative `trusted-proxy` or `X-Forwarded-For` guidance that established a stable list of trusted Render ingress ranges.

### Verification status

Classification: BLOCKED

### Safe conclusion

The trusted-proxy issue is not resolved and must not be guessed. This remains a deployment blocker because the app explicitly requires a verified trusted-proxy configuration in production and the application rate limiter relies on client identity, which is only safe when the proxy boundary is known.

### Recommended owner decision

Owner approval is required before any Render deployment path is considered. The default position should remain: do not deploy with a guessed or assumed Render ingress range.

## 7. Scientific data permissions and attribution checklist

The canonical biological database remains excluded from the package and remains a protected source of scientific data. The deployment package is not allowed to include or publish it.

### Data categories requiring source-specific permission review

- UniProt protein and gene records
- NCBI / Entrez-derived taxonomic or sequence identifiers
- Ensembl gene identifiers and annotations
- STRING interaction data
- FunCoup interaction data
- AlphaFold / EMBL-EBI structure datasets
- Published research papers and their metadata
- Supplementary scientific data embedded or linked by the source datasets

### Required review questions

- Is the source data distributable under documented terms?
- Does the source require attribution by publication or dataset? 
- Is redistribution commercial-use restricted?
- Does a source license apply to all record types stored in the local database, or only to selected subsets?
- Are any records derived from local curation rather than public-source data and therefore not automatically redistributable?

### Verification status

Classification: REQUIRES OWNER APPROVAL

### Practical recommendation

Keep the scientific database private until source-specific permission and attribution are explicitly confirmed. The database should remain excluded from any public package or deployment repository until this review is complete.

## 8. Database and git integrity checks

### Canonical database integrity

The canonical database hash remains:

`6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4`

The earlier verified state is retained:

- Integrity check result: `ok`
- 17 canonical database tables remain counted consistently with the baseline
- biological source manifest remains unchanged
- prototype fingerprints remain unchanged

Classification: VERIFIED

### Repository and deployment-package integrity

The original repository was rechecked in read-only mode and showed no additional changes introduced by this review. The repository remains in its earlier state; no destructive commands were run.

The local deployment package also remained unchanged.

Classification: VERIFIED

## 9. Outstanding blockers and next steps

### Outstanding blockers

| Item | Status |
|---|---|
| Linux compatibility | NOT VERIFIED |
| Mobile responsiveness | NOT VERIFIED |
| Frontend production build | NOT VERIFIED |
| Render trusted proxy configuration | BLOCKED |
| Scientific database redistribution rights | REQUIRES OWNER APPROVAL |
| Public database release | REQUIRES OWNER APPROVAL |

### Recommended next steps

1. Obtain an owner decision on scientific-data release scope and attribution.
2. Resolve or replace the Render trusted-proxy design with an authoritative provider mechanism before deployment.
3. Validate the frontend build in a temporary Node environment.
4. Validate the app in a Linux runner or container using a temporary SQLite database.
5. Validate viewport responsiveness in a browser automation environment.
6. Only after all of the above are resolved should repository creation or deployment be considered.

## 10. Final classification summary

| Classification | Result |
|---|---|
| VERIFIED | Original repository and database integrity preserved |
| VERIFIED | Package remains unchanged |
| NOT VERIFIED | Linux compatibility |
| NOT VERIFIED | Mobile responsiveness |
| NOT VERIFIED | Frontend production build |
| BLOCKED | Render trusted-proxy configuration |
| REQUIRES OWNER APPROVAL | Scientific data redistribution and attribution |
| REQUIRES OWNER APPROVAL | Separate deployment or repository creation decision |

## 11. Stop condition

This report is complete. No GitHub repository creation, deployment, data publication, or source modification was performed. The original project state remains preserved. The project remains in a review-only, owner-approval gate state and must not be treated as production-ready or public-release ready.
