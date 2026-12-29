# Phase 8H.1 — Deployment Readiness Gap Report

**Review date:** 2026-11-02
**Status:** Verification only. No deployment, repository connection, upload, database/data write, candidate change, application change, or Git index operation was performed.

## Executive summary

Phase 8H's isolated candidate remains intact: its 73-file manifest matches the report exactly (72 deployable source files plus one local-only DB copy outside `source`). The canonical DB and biological/prototype fingerprints also match their recorded baselines. Existing Git state was preserved; this report is the only intended addition.

Linux compatibility is **NOT VERIFIED** because there is no installed WSL distribution or available Docker/Podman runtime. Browser visual verification is **PARTIALLY BLOCKED / NOT VERIFIED**: the existing canvas initially showed a dashboard snapshot with API-reported health and totals, but navigation to the catalogue failed with `ERR_CONNECTION_REFUSED`; catalogue, profile, interaction, responsive, console, and network checks could not be completed.

Production remains blocked on (1) owner confirmation of database/source redistribution and attribution rights, (2) authoritative Render ingress-proxy trust guidance or an approved alternative, and (3) Linux verification. No license terms or proxy CIDRs were inferred.

## 1. Linux compatibility

### Environment availability

| Probe | Result |
|---|---|
| WSL | `wsl.exe` is present, but `wsl --list --quiet` returned WSL usage/error output (exit 1); no usable installed distribution was available. |
| Docker | Not available on `PATH`. |
| Podman | Not available on `PATH`. |
| Python / Node tooling in this shell | Python is installed on Windows; `node` and `npm` are not available on `PATH`. |
| System changes | None. No Linux distribution, container runtime, or system-wide software was installed. |

### Required Linux checks

All Linux-specific checks are **NOT VERIFIED**: expected Python version in Linux; installation of the pinned backend requirements; production-command startup; liveness/readiness and DB-backed endpoint responses; rate limiting; production CORS; `npm ci`; production build; and the production API base URL in built output. No Linux test result is claimed.

Phase 8H's earlier Windows-only checks are not Linux evidence: it reported Python 3.14.6, a clean install of pinned backend requirements, `pip check`, app import, Node.js 22.16.0/npm 10.9.2, `npm ci`, Vite build, and local API/proxy checks. These remain prior Windows results, not a substitute for this requested Linux verification.

## 2. Browser visual verification

The existing browser canvas was available at `http://127.0.0.1:4173/`. Its initial page snapshot showed the dashboard shell, “Backend connected,” and API totals of 63 transcription factors, 30 plants, 23 TF families, 21 stress conditions, 60 publications, 46 sequences, 60 structures, and 489 interactions. This is evidence of the page state visible in that snapshot only; it does not establish that the service remained available for further tests.

Navigation to `http://127.0.0.1:4173/transcription-factors` then failed. The browser screenshot showed the browser's connection error, `127.0.0.1 refused to connect` / `ERR_CONNECTION_REFUSED`; subsequent page read and JavaScript inspection timed out. No candidate file was changed, and no server was restarted because the candidate must not be modified.

| Requested flow | Result |
|---|---|
| Dashboard | Initial browser snapshot available; displayed the API-reported status and totals listed above. Full fresh reload/interaction **NOT VERIFIED** after the service refused connections. |
| Catalogue search, filters, pagination | **NOT VERIFIED**; route navigation failed. |
| Representative TF profiles; sequence/structure metadata | **NOT VERIFIED**. |
| Interaction table and filtering | **NOT VERIFIED**. |
| Unknown TF identifier | **NOT VERIFIED**. |
| Desktop/mobile-width layouts | **NOT VERIFIED**; no responsive comparison was possible. |
| Browser console and failed application requests | **NOT VERIFIED**; the browser exposed only the connection-refused failure, not application console/network diagnostics. |
| Screenshot evidence | Browser canvas captured the connection-error page; no usable application screenshot was captured during this phase. |

## 3. Scientific database redistribution review

### Verified database inventory and provenance

Read-only inspection found 17 tables. The database contains transcription factors and identifiers, plants, TF families, stress conditions and associations, target genes and associations, pathways and associations, research-paper metadata and associations, protein sequences, structure metadata, protein interactions, and import-audit metadata. Current table counts are recorded in the integrity section.

The `research_papers` table has 60 rows and columns for title, journal, year, DOI/DOI URL, PubMed ID, authors, and raw citation text. All 60 rows have non-empty DOI values; **0 of 60** have non-empty `authors`. No database column name contains `license`, `licence`, or `attribution`. The single `import_audits` row identifies `data/raw/prototype_63_records.json`, its SHA-256, 63 records processed/inserted, and a successful import. This establishes that import's file provenance, not the underlying source rights or per-record provenance. Phase 8H also documented that its scoped scan found no absolute local paths, common secret-pattern matches, or email matches; such a scan does not establish data rights or prove absence of all personal data.

No source-specific redistribution license or attribution terms were verified in the reviewed project reports. The reports explicitly leave data redistribution unresolved. This is **not** a finding that any source is licensed or unlicensed.

### Owner-facing rights and attribution checklist

Complete and retain this checklist before public hosting or external transfer:

| Content / source group | Known project evidence | Owner review required |
|---|---|---|
| Curated TF records, identifiers, plant/family/stress relationships, target genes, pathways, and associated annotations | Database has 63 TFs and related records. The one import audit traces a 63-record import to `data/raw/prototype_63_records.json`; no row-level license/attribution fields were found. | Identify the original source for each content group, creator/rights holder, source version/date, applicable license or terms, permitted derivative/public redistribution, and required attribution. Confirm who curated or authored original annotations. |
| Research-paper metadata | 60 paper rows have DOI values; author field is empty for all 60. Citation text and DOI are present but do not by themselves establish permission for the compiled metadata or attribution completeness. | Manually review every paper row: recover/check authors and canonical citation, resolve DOI/PubMed identity, identify any copied abstract/description or other expressive text, and record source-specific citation/terms and required attribution. |
| FASTA/protein sequence records | 46 sequence records are in the DB; the project also retains an original FASTA source tree. | Map each sequence to accession/source organism/provider and version; verify sequence-data terms and whether public redistribution is permitted; check the database record's provenance and attribution. |
| AlphaFold structures and metadata | 60 structure records; original PDB files, metadata, inputs, and archives are retained in the AlphaFold source tree. The runtime API serves metadata, not arbitrary local PDB paths. | Identify the model/resource and version for each record, applicable model/database terms, attribution/citation requirements, provenance of inputs, and whether serving metadata differs in permission from distributing PDB files. |
| STRING and FunCoup interactions | 489 interaction rows; the project retains STRING/FunCoup source materials and import-related files. | Separate records by provider/source/version, verify each provider's current redistribution and attribution conditions, and document score/identifier provenance and any required citation. |
| Cytoscape network images and other visual outputs | Original Cytoscape images are in the source inventory; no arbitrary image-serving API was identified in Phase 8H. | Identify source records, authorship, included third-party data, image license/permissions, and any public-use/redistribution requirements if the images are ever published. |
| Original workbook and research archives | The source inventory includes the original Excel workbook and research files/archives. They are excluded from the deployment candidate. | Confirm creator/owner, provenance, source terms, retention obligations, and whether each file may be transferred to a hosting provider or published. Keep research archive transfer separate from API/database distribution approval. |
| Compiled database and API exposure | No database-level license/attribution column; current API is anonymous/read-only. Source-specific permissions are unresolved. | Decide explicitly whether the compiled database and each API-exposed data category may be publicly hosted, whether access is public or restricted, and what attribution/notice is required in the UI/API/downloads. Approve an exact release manifest. |

**Manual-review priority:** all 60 paper records because author fields are empty; all 63 TF records and their derived associations because the audit records a single aggregate import but no per-record rights/provenance; and every sequence, structure, and interaction record whose provider/version/attribution cannot be traced from existing record fields. Preserve unresolved entries as blocked from public release rather than filling rights information by inference.

## 4. Render trusted-proxy documentation

Official Render pages were fetched on 2026-11-02:

- [Web Services](https://render.com/docs/web-services) — states that Render's load balancer terminates SSL for inbound HTTPS and forwards requests to the web service over HTTP; the reviewed page does not publish ingress proxy CIDRs or a stable ingress source-address range.
- [Outbound IP Addresses](https://render.com/docs/outbound-ip-addresses) — describes region-associated **outbound** ranges and their dashboard discovery. These ranges govern connections initiated by a Render service and do not identify inbound load-balancer peers.
- [Dedicated IPs](https://render.com/docs/dedicated-ips) — describes dedicated **outbound** IP sets for allowlisting Render service egress; it is not an ingress-proxy range.
- [Environment Variables](https://render.com/docs/configure-environment-variables) — documents service environment configuration but not an ingress CIDR or trusted-forwarded-address mechanism.
- [Health Checks](https://render.com/docs/health-checks) and [Disks](https://render.com/docs/disks) were also reviewed for adjacent deployment operation; neither supplies ingress-proxy trust data.

**Finding:** no authoritative ingress-proxy CIDR list or documented mechanism to discover the source CIDRs of the intended Render web-service proxy was found in the official documentation reviewed. The docs confirm an inbound load balancer and TLS termination, but do not supply a CIDR suitable for `TRUSTED_PROXY_CIDRS`. The outbound ranges and dedicated IP sets are explicitly egress controls and must not be substituted. No CIDR was guessed, and no setting was changed.

**Decision/blocker:** before production, obtain written, service-relevant guidance from Render Support or another authoritative Render source specifying the trusted incoming proxy address/header behavior, or explicitly approve a safe alternative trust design. Confirm how that design interacts with the application's production requirement for a non-empty, validated `TRUSTED_PROXY_CIDRS`, `--no-proxy-headers`, and per-client rate limiting. Do not configure production or claim client-IP-aware rate limiting until verified.

## 5. Final integrity and Git verification

### Canonical database

- SHA-256: `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` — **matches required hash**.
- Read-only SQLite `PRAGMA integrity_check`: `ok`.
- All 17 table counts match the established baseline:

| Table | Rows | Table | Rows |
|---|---:|---|---:|
| `alembic_version` | 1 | `import_audits` | 1 |
| `pathways` | 110 | `plants` | 30 |
| `protein_interactions` | 489 | `protein_sequences` | 46 |
| `protein_structures` | 60 | `research_papers` | 60 |
| `stress_conditions` | 21 | `target_genes` | 75 |
| `tf_families` | 23 | `tf_identifiers` | 92 |
| `tf_paper_associations` | 63 | `tf_pathway_associations` | 121 |
| `tf_stress_associations` | 89 | `tf_target_associations` | 76 |
| `transcription_factors` | 63 |  |  |

### Research assets, prototypes, and candidate

- Four biological source roots: **864 files**, **207,905,575 bytes**. Recomputed the documented sorted manifest (`relative_path NUL byte_length NUL file_SHA256 LF`) as `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`, matching the Phase 8H/8F baseline. Git status reported no changes within any of the four roots.
- `reference/PhytoStress_TF_Atlas.html` and `frontend/prototype-reference/index.html`: each **78,038 bytes**, SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`; both match.
- `data/raw/Transcription factors regulating plant stress (1).xlsm`: **27,923 bytes**, SHA-256 `9c128717a4a6aad9f9c2abf992f620cd0c69120cf4e0e3745e4fb1059cc39c6d`; matches.
- `data/raw/prototype_63_records.json`: **67,975 bytes**, SHA-256 `5ba11e541a405acc3ecff2283079598adeee26afc7619779c8106ef51ed7e9d9`; matches.
- `data/test/test_records.json`: **5,122 bytes**, SHA-256 `7a9be95e2950f821f0d9437ebf58a9d5edb4ea282335f81a2bd33b15667528a6`; matches.
- Deployment candidate: all **73** files, relative paths, byte sizes, and SHA-256 values match the complete Phase 8H report manifest; **72** are under `source/`, and `local-test-data/phytostress.db` is outside deployable source. No candidate file was changed.

### Git state

- Branch: `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`.
- Before this report, `git status --porcelain=v1 -z` contained **158** status entries: 62 staged, 51 unstaged, and 45 untracked. Its SHA-256 was `53cf9c2a86a3605233a0056f294d7be0b6973a0d06ad99be8ea2dfb05c63a325`.
- Existing staged, unstaged, and untracked work was not staged, unstaged, reset, stashed, or discarded. No commit, push, merge, or branch operation was performed.
- Final status contains **159** entries: 62 staged, 51 unstaged, and 46 untracked. Removing this report's exact `??` status entry reproduces the pre-report status fingerprint above. `git diff --check`, `git diff --cached --check`, and a report trailing-whitespace check pass.

## Remaining blockers and owner decisions

1. **Scientific data rights:** confirm source-by-source and compiled-database redistribution rights, attribution, paper metadata review, and whether public anonymous API exposure is approved. Review the checklist above and decide treatment for records with incomplete provenance.
2. **Render ingress trust:** obtain authoritative inbound proxy/header guidance or approve a safe alternative; provide no CIDR until verified.
3. **Linux compatibility:** provide an approved Linux/CI/container environment and complete the backend install/start/API/CORS/rate-limit checks plus frontend `npm ci`/build from the isolated candidate.
4. **Browser verification:** restore a reachable test preview from the unchanged candidate in a separately authorized test environment; then exercise all catalogue/profile/interaction/responsive/console flows.

Do not begin Phase 8I until these decisions and verification gaps are resolved and the owner explicitly approves the next phase.
