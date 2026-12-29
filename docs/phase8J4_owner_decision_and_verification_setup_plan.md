# Phase 8J.4 — Final Owner Decision and Verification Setup Plan

**Status:** Planning and documentation only. No installation, system configuration, package change, repository creation, upload, or deployment was performed.

## 1. Executive summary

Phase 8J.3's classifications remain unchanged. The frontend build, Linux compatibility, and mobile responsiveness have not been verified. Render trusted-proxy configuration is blocked, and scientific-data redistribution and attribution require owner approval. The project is not ready for public release or production deployment.

The approved 72-file application package remains separate from the original research repository and excludes the biological database and source archives. An independent check for this report found 72 files, 72 entries in the Phase 8J.1 manifest, no missing or unexpected paths, and no SHA-256 mismatches.

This plan describes a beginner-friendly way to complete technical checks in temporary copies of the package. It does not authorize installing tools or changing Windows settings in this phase. Keep the canonical database private and excluded.

## 2. Current readiness status

| Area | Status | Evidence / next action |
|---|---|---|
| Frontend production build | **NOT VERIFIED** | Node.js and npm were not available during Phase 8J.3. Install a compatible Node LTS release later and build in a temporary package copy. |
| Linux compatibility | **NOT VERIFIED** | No WSL Linux distribution or Docker environment was available during Phase 8J.3. Verify with WSL in an isolated copy. |
| Mobile responsiveness | **NOT VERIFIED** | No checks were completed at the required viewport dimensions. Use browser developer tools in a local preview after the frontend build. |
| Render trusted-proxy configuration | **BLOCKED** | The application requires `TRUSTED_PROXY_CIDRS` in production. Reviewed Render evidence did not establish authoritative ingress CIDRs or a client-IP forwarding trust contract. |
| Scientific data redistribution and attribution | **REQUIRES OWNER APPROVAL** | Rights and attribution are unresolved across mixed scientific sources. Keep the database private and excluded pending a source-by-source decision. |
| Application package integrity | **VERIFIED** | Current package matches all 72 Phase 8J.1 manifest entries and hashes. |

Phase 8H's prior Windows integration and desktop-browser results are historical evidence; they do not establish Linux, mobile, or a fresh build result for this phase.

## 3. Windows Node.js and npm setup guide

These are instructions for a later verification session, not commands executed in Phase 8J.4.

### A. Install Node.js

1. Open the official Node.js download page: <https://nodejs.org/en/download/>.
2. Select a current supported **LTS** release and the Windows installer that matches the computer (most Windows computers use x64). Avoid the “Current” release for this reproducibility check.
3. Run the installer with its standard options. Keep the option that adds Node.js to `PATH`.
4. Close and reopen PowerShell so Windows reloads the updated `PATH`.
5. Confirm the tools are available:

   ```powershell
   node --version
   npm --version
   ```

   Record both version strings. Phase 8H previously reported a successful frontend check with Node.js 22.16.0 and npm 10.9.2; use that pair if it remains supported and available, or record the current supported LTS pair instead.

### B. Build without changing the approved package

`npm ci` installs exactly from `package-lock.json`; do not run `npm install`, update packages, or regenerate the lockfile. To keep even generated `node_modules` and `dist` out of the approved package, first make a temporary copy of the package. For example, in PowerShell:

```powershell
$source = "C:\Users\abc\.copilot\repos\copilot-worktrees\plant-stress-tf-database\phytostress-github-release-candidate"
$verify = Join-Path $env:TEMP "phyto-frontend-verify"
Copy-Item -Path $source -Destination $verify -Recurse
Set-Location (Join-Path $verify "frontend")
npm ci
npm run build
```

Before and after the check, compare the approved package to the Phase 8J.1 hashes. Run the commands only in the temporary copy. Save the Node/npm versions, exact commands, exit codes, full build output, and any warnings. A successful build verifies compilation only; it does not verify Linux behavior, mobile layout, backend connectivity, or production hosting.

If dependency installation or the build fails, preserve the error output. Do not change versions or the lockfile to make the check pass; record the issue for a separately approved correction.

## 4. WSL/Linux setup guide

These are later setup instructions. They were not executed and do not change the current verification classification.

### A. Check Windows and WSL support

1. Open Start, type `winver`, and note the Windows edition and version.
2. Open PowerShell and check the WSL state:

   ```powershell
   wsl --status
   wsl --list --verbose
   ```

3. If WSL is not installed or no Linux distribution is listed, review Microsoft's current installation and requirements instructions first:
   - <https://learn.microsoft.com/windows/wsl/install>
   - <https://learn.microsoft.com/windows/wsl/basic-commands>
4. If the Windows version, virtualization setting, or managed-device policy blocks WSL, stop and ask the device administrator for an approved Linux environment. Do not change firmware, virtualization, or Windows features without authorization.
5. If allowed and the current Microsoft instructions confirm compatibility, list available distributions and install one supported distribution (for example, Ubuntu 24.04 if offered):

   ```powershell
   wsl --list --online
   wsl --install -d Ubuntu-24.04
   ```

   Restart only if Windows requests it. Launch the distribution from Start and create the Linux username/password when prompted. These commands are documented for a later approved setup; they were not run in this phase.

### B. Verify the backend in an isolated Linux copy

Do not install packages into or generate files in the approved package. Copy it into Linux temporary storage, then work only in that copy. In Ubuntu under WSL, the known Windows package location can be copied to `/tmp` with:

```bash
mkdir -p /tmp/phyto-verify
cp -a /mnt/c/Users/abc/.copilot/repos/copilot-worktrees/plant-stress-tf-database/phytostress-github-release-candidate/. /tmp/phyto-verify/
```

Confirm the source and destination paths before copying. The copy leaves the approved package unchanged.

Inside the temporary Linux copy:

```bash
cd /tmp/phyto-verify
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip check
```

The deployment package intentionally excludes the backend test suite and development requirements. Therefore `pytest -q` from this 72-file package is **not** a valid regression-suite check and is not expected to find the project tests. To run the existing backend regression suite, prepare a separate temporary verification copy of the original project test code and its development requirements; first inspect its fixtures and confirm every test uses a disposable test database, never the canonical database. Do not add tests or test dependencies to the approved package as part of this phase.

For application smoke checks, use a separately designated disposable SQLite test database with the expected schema. If the isolated candidate's test-database copy is available and authorized, copy it into `/tmp` and use only that copy. An empty SQLite file is insufficient for a successful readiness check. If no approved test fixture exists, report readiness and data-backed API checks as blocked rather than substituting the canonical database.

Example local development smoke-test setup (replace the database path only with the verified disposable copy):

```bash
export ENVIRONMENT=development
export DATABASE_URL=sqlite:////tmp/phyto-test.db
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```bash
curl -i http://127.0.0.1:8000/api/health/live
curl -i http://127.0.0.1:8000/api/health/ready
curl -i "http://127.0.0.1:8000/api/transcription-factors?page=1&page_size=5"
```

Stop the server with `Ctrl+C`. Record the Python and dependency versions, install output, test command/output, server logs, endpoint status codes, and the test database's path and integrity. Never use a production database path or run tests against the canonical database.

### C. Linux regression-suite acceptance criteria

For a complete Linux result, record separately:

- Dependency installation and `pip check`.
- Existing regression test count and pass/fail/skip totals from the temporary test copy.
- FastAPI startup and shutdown without errors.
- Liveness response.
- Readiness response against the disposable schema-compatible DB.
- Representative paginated TF API response.
- Any warnings, failures, or platform-specific behavior.

Linux compatibility remains **NOT VERIFIED** until these results are actually obtained.

## 5. Mobile browser verification guide

After a frontend build, serve the temporary build locally using the Vite preview command documented by the package's `frontend/package.json` (run `npm run` first in the temporary copy to confirm the available script). Use a browser's Developer Tools, open the device/responsive toolbar, and set a custom viewport and 100% page zoom for each size:

- 375 × 812 pixels
- 390 × 844 pixels
- 768 × 1024 pixels

Use the same disposable test database and local API if testing data-dependent pages. Do not use the canonical database or publish the preview. At each viewport, check:

- Dashboard layout and metric cards.
- Navigation visibility, menu behavior, and reachability of catalogue/profile pages.
- Catalogue table/cards, search field, plant/family/stress filters, and filter reset behavior.
- Pagination controls and ability to reach next/previous pages.
- A representative TF profile, including sequence and structure metadata.
- Interaction table/filter controls and legibility of long values.
- No unintended horizontal page overflow; distinguish intentional scrollable data tables from overflow of the whole page.
- Readable text without clipping, overlapping, or excessive truncation.
- Touch-sized controls that can be used without accidental adjacent activation.

Capture a screenshot of the dashboard, catalogue, and a TF profile (including interactions if visible) at each viewport. Record browser name/version, viewport dimensions, route, test DB used, observed defects, and console/network errors. Keep screenshots in a temporary location unless the owner explicitly approves adding them to a project artifact.

Mobile responsiveness remains **NOT VERIFIED** until the checks are performed and evidence is recorded. Do not adjust CSS during this verification phase.

## 6. Render trusted-proxy decision requirements

### Why the configuration is blocked

The production backend requires a non-empty `TRUSTED_PROXY_CIDRS`. The rate limiter only uses forwarded client IP information when the direct peer belongs to one of these configured networks; otherwise it falls back to the direct peer address. Behind a shared ingress proxy, that fallback could make requests from many users share one limiter identity. Conversely, trusting arbitrary forwarded headers or an overly broad network would let clients influence their apparent identity and evade per-client rate limits.

Phase 8I.2 and Phase 8J.3 found no authoritative Render documentation establishing a stable ingress CIDR list and a precise forwarded-client-IP trust/chain contract suitable for this application. Render egress addresses are not evidence of inbound proxy addresses and must not be used as substitutes.

### Evidence required before resolving

Using current official Render documentation or written Render support confirmation, establish:

1. Which source IP the service observes as its direct network peer for inbound requests.
2. Whether that peer range is stable, service/region-specific, and suitable for an allowlist; how changes are announced.
3. Which client-IP header Render sets, whether it overwrites or appends to client-supplied values, and the exact trusted-chain parsing rule.
4. Whether the service can obtain the client address through another authenticated or platform-supported mechanism.
5. Whether provider-side edge rate limiting is available and how it can be configured and monitored.
6. Whether the app's one-instance in-memory limiter and single-instance SQLite design remain acceptable for the approved traffic profile.

Archive the documentation URLs, access date, relevant quoted sections, and any provider support response. Do not infer CIDRs from outbound IP tables, DNS resolution, observed transient connections, or another customer's setup.

### Questions and safe options

- Can Render document ingress peer ranges and forwarding behavior authoritatively? If not, keep this blocker open.
- Can a provider-supported edge/WAF rate limiter provide the required protection without trusting unverified application headers?
- Would a different host or a controlled reverse proxy with documented, tightly scoped peer networks be safer?
- Does a safe aggregate limiter keyed only to the direct peer meet requirements, or does the application need an engineering change to support the selected proxy contract?

Possible paths for separate review are: obtain authoritative Render ingress guidance; use a provider edge rate-limiting control; choose infrastructure with verifiable proxy peers; or design a separately reviewed application change. None is approved by this plan. Do not trust all proxies, use guessed ranges, disable validation, or weaken rate limiting.

**Classification: BLOCKED.** The evidence-gathering decision belongs to the owner/operator; any code or architecture change requires a separate engineering approval.

## 7. Scientific data permissions and attribution checklist

The canonical database must remain private and excluded from the deployment package. For every category below, record the exact upstream source and version, data subset used, applicable official license/terms, attribution/citation language, redistribution and commercial-use conditions, evidence URL/date, and unresolved questions. A public website or identifier namespace alone does not establish permission.

| Category | Sources / material to identify | Permission and attribution questions | Exclude pending review? |
|---|---|---|---|
| Biological database records and project curation | Curated TF, plant, family, stress, pathway, target-gene, identifier, and literature-association records; original workbook/prototype inputs; any records composed from external databases. | Who created/owns each record? What source and version support it? Are project-authored and third-party-derived fields separable? What license/permission and attribution applies to the compiled records? | **Yes** — keep the whole canonical database private until source/ownership review is complete. |
| Protein sequences | Sequence rows and external identifiers; possible UniProt/NCBI/other sequence sources and locally curated inputs. | Identify source accession and version per sequence, source-specific redistribution terms, required attribution/citation, and whether sequence data are third-party submitted. | **Yes** — embedded sequences are data even though the original FASTA archive is excluded. |
| AlphaFold structures | Project-generated AlphaFold2/ColabFold structure outputs and associated metadata; distinguish these from records downloaded from the AlphaFold DB. | Identify input-sequence rights, model/software/weight/database versions, output terms, publication citation, and any applicable database-specific license. Do not apply AlphaFold DB terms to locally generated predictions without provenance. | **Yes** — keep structure files and associated database records private pending source-specific review. |
| STRING interactions | Imported STRING interaction records, scores, versions, and 44 source files noted in the prior provenance review. | Establish the data license for the exact STRING versions and subsets, attribution/citation format, commercial/redistribution terms, and constraints from any aggregated third-party inputs. | **Yes** — keep the records and source archives excluded until resolved. |
| FunCoup interactions | Seven imported interaction rows associated with FunCoup v5 source material, plus upstream evidence sources. | Verify applicable FunCoup v5 data terms, required paper citation, upstream data terms, and whether the imported fields can be redistributed together. Citation alone is not permission. | **Yes** — keep records and source archive excluded until resolved. |
| Research-paper metadata and citations | 60 paper rows, DOI links, bibliographic metadata, and literature-derived annotations; no article full text is included. | Complete author/title/journal/year/DOI validation; review the license displayed for each article and rights to third-party figures/supplements separately. Distinguish citation of an article from permission to redistribute its content or associated data. | **Yes** for the database and derived annotations pending review; do not include full text or supplements. |
| Cytoscape images and project visualisations | Cytoscape network images and other research-generated graphics in the original assets. | Determine authorship, underlying network-data permissions, embedded third-party material, attribution, and permission to publish image files. | **Yes** — keep the images and source assets private pending review. |

The package may be considered separately as application source, but this checklist does not establish the application's code license or third-party dependency notices. Owner approval of code ownership, licensing, and visibility is still required before repository creation or upload.

## 8. Explicit owner approval checklist

Each item is an open decision. No prior package preparation, silence, or this plan constitutes approval. Record a clear **Approve**, **Do not approve**, or **Defer** answer for each item.

| # | Owner decision | Current safe position | Owner response |
|---:|---|---|---|
| 1 | Install Node.js LTS and set up WSL/Linux later to complete isolated verification? | Defer installation until explicitly approved; neither tool setup nor Windows configuration changes are authorized in this phase. | **Approve / Do not approve / Defer:** ______ |
| 2 | Perform the mobile browser checks at the listed sizes? | Not yet performed; use only a local temporary preview and disposable test database. | **Approve / Do not approve / Defer:** ______ |
| 3 | Keep the initial GitHub repository private? | No repository exists. Private visibility is the safer option if creation is later approved, but it does not resolve rights or transfer concerns. | **Approve / Do not approve / Defer:** ______ |
| 4 | Approve uploading only the 72-file application package to a separate repository? | Not approved. First review code ownership/license, dependency notices, README, repository visibility, and the final file set. | **Approve / Do not approve / Defer:** ______ |
| 5 | Keep the biological database permanently separate until redistribution permissions are confirmed? | Keep it private and excluded now. “Permanently” is an owner policy decision; re-evaluation would require documented source-specific permission and attribution evidence. | **Approve / Do not approve / Defer:** ______ |
| 6 | Continue considering Render as the hosting provider? | Hosting is not approved; trusted-proxy and SQLite operations remain unresolved. | **Approve / Do not approve / Defer:** ______ |
| 7 | Postpone public release until scientific licensing/attribution and security blockers are resolved? | Recommended. The database and public API must not be released while permissions are unresolved. | **Approve / Do not approve / Defer:** ______ |

Repository creation and public data release are separate decisions. A private code repository would still require explicit approval to upload the source package; public access to the code or database requires its own visibility and rights review. Neither action is authorized by this report.

## 9. Recommended phase sequence

Proceed only after the owner responds to the relevant decision above. Keep technical checks, rights review, repository creation, and hosting decisions as separate gates.

1. **Phase 8J.5 — Complete frontend, Linux, and mobile verification.** After approval to set up Node.js/WSL or another controlled environment, run the checks in Sections 3–5 on temporary copies. Verify the existing backend test suite separately because tests are not part of the 72-file package. Preserve logs, version numbers, screenshots, and package hashes. Resolve failures only in a separately approved change phase.
2. **Phase 8J.6 — Resolve or formally document trusted-proxy blocker.** Obtain authoritative Render evidence or present safe alternatives (provider edge controls, a host with verifiable proxy peers, or an approved engineering design). Do not configure production or deploy until the trust boundary is validated.
3. **Phase 8J.7 — Complete scientific source licensing and attribution review.** Inventory record-level provenance, verify applicable terms, complete citation corrections, and obtain owner approval for any proposed release scope. Keep the full database private until the review identifies a defensible, documented scope.
4. **Phase 8K — Consider private GitHub repository creation.** Only after explicit approval to upload the exact application-only package, code-license/ownership review, dependency notice review, and final manifest confirmation. Do not include the database or research archives. Public visibility requires a separate explicit decision.
5. **Phase 8L — Consider hosting and deployment.** Only after the owner approves the provider, proxy/security design, a separately provisioned database and its rights, persistent storage/backup/recovery procedures, and required verification. Deployment remains a separate authorization; no provider connection or service is created by these phases.

Phase ordering may allow code-only repository preparation after the owner approves it while scientific-data review continues privately, but such repository work must not imply permission to publish data or deploy the API.

## 10. Restrictions and stop condition

This plan does not authorize:

- Installing Node.js, WSL, Linux distributions, Docker, or other tools, or changing Windows/firmware settings.
- Modifying the original repository, the isolated 72-file package, the canonical database, biological source files, prototype files, or existing Git changes.
- Staging, unstaging, committing, pushing, resetting, stashing, cleaning, discarding, or overwriting files.
- Creating a GitHub repository, connecting an account, adding a remote, or uploading/publishing any files.
- Creating Render services, uploading a database, distributing research data, or deploying the application.
- Guessing proxy CIDRs, trusting arbitrary forwarded headers, or weakening security controls.

This phase creates only this owner decision and setup plan. Stop after verifying the report and confirming that the original Git status and package manifest remain unchanged. Wait for explicit owner instructions before proceeding.
