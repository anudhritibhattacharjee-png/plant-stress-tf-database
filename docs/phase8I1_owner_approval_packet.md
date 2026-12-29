# Phase 8I.1 — Deployment Source and Scientific Data Provenance Review

**Review date:** 2026-11-03
**Status:** Read-only owner-approval packet. No repository was created, no data was copied or uploaded, and no deployment or application change was made.

## 1. Executive summary

The isolated Phase 8H candidate contains exactly 72 allowlisted source files. Its relative paths, byte sizes, and SHA-256 values match the Phase 8H manifest. The `source/` directory contains no database, biological research archive, Git history, `.env` file, test suite, dependency installation, or generated build output. This is a content-isolated candidate, not an assurance that every file is licensed for public distribution: the project has no application-code license in the candidate, no source-specific scientific-data licenses were found in the reviewed project records, and `README.md` and the development-only Vite proxy need owner review before public transfer.

The canonical database contains 17 tables and 1,420 rows in total. It has a verified SHA-256 and passes SQLite integrity checking. Its records combine curated project data and material derived from distinct external literature, identifier, sequence, structure, STRING, and FunCoup sources. The database has no license or attribution columns. Its 60 paper rows have DOI URLs but no author values; the raw citation field contains year-only text. There is also a noncanonical DOI value in one row. Rights and sufficient attribution for redistribution of the compiled database or public API remain unresolved; this packet makes no legal conclusion.

Production is additionally blocked on an authoritative, service-relevant Render inbound proxy trust configuration, owner acceptance of the single-instance in-memory rate limiter and SQLite operations, and Linux verification. Phase 8H.2's Windows integration and desktop browser tests passed; Linux and mobile-width tests remain **NOT VERIFIED**.

**Recommendation:** do not create or connect a public deployment repository and do not expose the database/API publicly yet. First approve code-repository visibility and code licensing; obtain and record source-specific redistribution/attribution determinations; review the paper records and the identified metadata discrepancy; resolve proxy trust; and complete Linux and mobile verification. An owner-approved, code-only repository can be considered separately from any database release, but its license, README and final manifest still need review.

## 2. Deployment source allowlist

The audited directory is `phytostress-deployment-candidate\source` (outside this repository). The 72-file inventory below is complete. “Conditional code transfer” means the file contains application/build code rather than the excluded research data; it is **not** approval to publish it or a licensing determination. The candidate has no `LICENSE` or `NOTICE` file. No credential/private-key assignment pattern was found in the candidate text scan; this pattern scan is limited and is not proof that every possible secret is absent.

| Relative path | Purpose | Runtime/build and configuration | Transfer assessment / review |
|---|---|---|---|
| `.python-version` | Selects Python 3.14.6. | Environment/toolchain selector used by build/runtime setup. | Conditional code transfer; verify supported Linux runtime before release. |
| `backend/app/__init__.py` | Backend application package marker. | Runtime import structure; no deployment value. | Conditional code transfer; no data. |
| `backend/app/config.py` | Settings, database URL, CORS, environment and proxy validation. | Runtime configuration; includes development defaults, local CORS origins, `.env` lookup and a default database path. Production requires explicit environment values, including trusted proxy CIDRs. | Conditional code transfer; owner/operator review required. No `.env` file or secret value is present in candidate. |
| `backend/app/database.py` | SQLAlchemy engine/session setup. | Runtime; consumes configured database URL. | Conditional code transfer; database itself is not included. |
| `backend/app/main.py` | FastAPI app, middleware and router registration. | Runtime; behavior follows settings, including GET-only CORS and rate limits. | Conditional code transfer; review production configuration before use. |
| `backend/app/models/__init__.py` | Registers SQLAlchemy models. | Runtime schema metadata. | Conditional code transfer; no records/data. |
| `backend/app/models/audit.py` | Import-audit model definition. | Runtime schema metadata. | Conditional code transfer; no audit rows included. |
| `backend/app/models/family.py` | TF-family model definition. | Runtime schema metadata. | Conditional code transfer; no family data included. |
| `backend/app/models/identifier.py` | Identifier model definition. | Runtime schema metadata. | Conditional code transfer; no identifier data included. |
| `backend/app/models/interaction.py` | Interaction model definition. | Runtime schema metadata. | Conditional code transfer; no interaction records included. |
| `backend/app/models/paper.py` | Research-paper model definition. | Runtime schema metadata. | Conditional code transfer; no paper records included. |
| `backend/app/models/plant.py` | Plant model definition. | Runtime schema metadata. | Conditional code transfer; no plant data included. |
| `backend/app/models/sequence.py` | Protein-sequence model definition. | Runtime schema metadata. | Conditional code transfer; no sequences included. |
| `backend/app/models/stress.py` | Stress-condition and association model definitions. | Runtime schema metadata. | Conditional code transfer; no stress data included. |
| `backend/app/models/structure.py` | Protein-structure model definition. | Runtime schema metadata. | Conditional code transfer; no structures included. |
| `backend/app/models/target.py` | Target-gene and association model definitions. | Runtime schema metadata. | Conditional code transfer; no target data included. |
| `backend/app/models/tf.py` | Transcription-factor and association model definitions. | Runtime schema metadata. | Conditional code transfer; no TF data included. |
| `backend/app/rate_limit.py` | In-process fixed-window rate limiter and proxy-aware client identification. | Runtime behavior; values and trust networks come from settings. | Conditional code transfer; document its single-process limitations and configure only verified proxy networks. |
| `backend/app/routers/__init__.py` | Router package and exports. | Runtime import structure. | Conditional code transfer; no data. |
| `backend/app/routers/dependencies.py` | Shared database dependencies for routes. | Runtime; database connection supplied by configuration. | Conditional code transfer; no data. |
| `backend/app/routers/families.py` | TF-family API routes. | Runtime; reads database records. | Conditional code transfer; public endpoint exposes scientific records if deployed. |
| `backend/app/routers/health.py` | Liveness, readiness and compatibility health routes. | Runtime; readiness queries database. | Conditional code transfer; health response is generic; deployment health policy still needs approval. |
| `backend/app/routers/interactions.py` | Protein-interaction API routes. | Runtime; reads interaction records. | Conditional code transfer; public endpoint exposes scientific records if deployed. |
| `backend/app/routers/papers.py` | Research-paper API routes. | Runtime; reads citation metadata. | Conditional code transfer; public endpoint exposes citation metadata if deployed. |
| `backend/app/routers/pathways.py` | Pathway API routes. | Runtime; reads database records. | Conditional code transfer; public endpoint exposes annotations if deployed. |
| `backend/app/routers/plants.py` | Plant API routes. | Runtime; reads database records. | Conditional code transfer; public endpoint exposes scientific records if deployed. |
| `backend/app/routers/search.py` | Database-backed search routes. | Runtime; reads database records. | Conditional code transfer; confirm public-query bounds and usage expectations. |
| `backend/app/routers/sequences.py` | Protein-sequence API routes. | Runtime; reads embedded sequence records. | Conditional code transfer; sequence redistribution approval is separate and unresolved. |
| `backend/app/routers/stress_conditions.py` | Stress-condition API routes. | Runtime; reads database records. | Conditional code transfer; public endpoint exposes annotations if deployed. |
| `backend/app/routers/structures.py` | Structure metadata API routes. | Runtime; reads metadata, not local PDB file serving. | Conditional code transfer; model/metadata redistribution review remains open. |
| `backend/app/routers/targets.py` | Target-gene API routes. | Runtime; reads database records. | Conditional code transfer; public endpoint exposes annotations if deployed. |
| `backend/app/routers/transcription_factors.py` | TF catalogue and full-profile routes. | Runtime; reads TF records and associations. | Conditional code transfer; public endpoint exposes curated records if deployed. |
| `backend/app/schemas/__init__.py` | Public response schema exports. | Runtime API serialization. | Conditional code transfer; no records/data. |
| `backend/app/schemas/families.py` | Family response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/interactions.py` | Interaction response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/pagination.py` | Shared pagination response schema. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/papers.py` | Paper response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/pathways.py` | Pathway response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/plants.py` | Plant response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/search.py` | Search response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/sequences.py` | Sequence response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/stress_conditions.py` | Stress response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/structures.py` | Structure response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/targets.py` | Target response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/schemas/transcription_factors.py` | TF response schemas. | Runtime API serialization. | Conditional code transfer; no data. |
| `backend/app/services/__init__.py` | Backend service package marker. | Runtime import structure. | Conditional code transfer; no data. |
| `backend/requirements.txt` | Exact-pinned Python runtime dependencies. | Build/install input; versions are pinned but hashes are not included. | Conditional code transfer; verify the pinned set installs on Linux and complete dependency-license/security review. |
| `frontend/index.html` | Vite HTML entry point. | Build-time entry and browser runtime shell. | Conditional code transfer; no environment-specific values beyond public metadata. |
| `frontend/package-lock.json` | npm lockfile, lockfile version 3. | Build-time reproducible dependency graph; contains npm registry URLs, integrity hashes and package license metadata. | Conditional code transfer; no secrets found; review third-party licenses/notices and dependency supply chain. |
| `frontend/package.json` | Frontend dependencies and dev/build/preview/test scripts. | Build-time configuration; Vite and React dependencies use semver ranges constrained by the lockfile. Its test script has no test files in the candidate. | Conditional code transfer; confirm whether the empty candidate test command is intended. |
| `frontend/src/App.jsx` | React route and application shell. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/components/HealthStatus.jsx` | API health status display. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/components/MetricCard.jsx` | Dashboard metric component. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/components/PageHeading.jsx` | Shared page heading component. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/components/PaginationControls.jsx` | Catalogue pagination controls. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/components/ProfileSection.jsx` | TF profile section component. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/components/RequestStates.jsx` | Loading, error and empty-state components. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/components/TranscriptionFactorCard.jsx` | Catalogue TF card component. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/hooks/useApiResource.js` | API resource state hook. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/hooks/useDebouncedValue.js` | Debounced input hook. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/hooks/useHealthStatus.js` | Health polling/state hook. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/main.jsx` | React DOM bootstrap. | Browser runtime/build entry. | Conditional code transfer; no data. |
| `frontend/src/pages/DashboardPage.jsx` | Dashboard UI and summary requests. | Browser runtime/build; calls configured API base. | Conditional code transfer; API remains an unauthenticated scientific-data source. |
| `frontend/src/pages/ExplorerPlaceholder.jsx` | Placeholder route UI. | Browser runtime/build. | Conditional code transfer; owner should decide whether this unfinished UI belongs in a release. |
| `frontend/src/pages/NotFoundPage.jsx` | Unknown-route page. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/pages/TranscriptionFactorCatalogue.jsx` | TF catalogue, search, filters and pagination. | Browser runtime/build; API endpoint behavior. | Conditional code transfer; no embedded research dataset. |
| `frontend/src/pages/TranscriptionFactorProfile.jsx` | TF profile, sequences, structure metadata and interactions UI. | Browser runtime/build; API endpoint behavior. | Conditional code transfer; database content rights remain separate. |
| `frontend/src/services/apiClient.js` | HTTP client and response/error handling. | Browser runtime/build; reads public build variable `VITE_API_BASE_URL`, otherwise `/api`; explicitly uses `credentials: "omit"`. | Conditional code transfer; any production base URL is public in built JS and must contain no secrets. |
| `frontend/src/services/atlasApi.js` | API endpoint wrappers and page-size cap. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/src/styles/global.css` | Application styling. | Browser runtime/build. | Conditional code transfer; no data. |
| `frontend/vite.config.js` | Vite configuration and development API proxy. | Development/build configuration; hardcodes host `127.0.0.1`, port 4173, and proxy target `http://127.0.0.1:8000`. The proxy is development-only and not the production API route. | Conditional for source transfer; owner review required so local development values are not mistaken for production settings. |
| `README.md` | Copied operator/project documentation. | Not required to run/build. | Owner review required before transfer: includes local-development commands and `.invalid` examples, and its layout describes tests, scripts, migrations and data absent from this 72-file candidate. No secrets identified. |

### Transfer safety and denylist

The candidate source was checked against its 72-file manifest and matched by relative path, byte size and SHA-256. A limited text scan found normal `.env`-file references in settings/docs, loopback development addresses in Vite/config/docs, and `.invalid` example hosts; no actual `.env` file, credential assignment, private-key block, or secret value was found. These findings do not establish that the code is free of every possible secret or that it may be publicly licensed.

Keep all of the following outside any deployment-only Git source unless separately reviewed and explicitly approved:

- Canonical `phytostress.db`, every historical/backup SQLite database, and the Phase 8H `local-test-data\phytostress.db` copy.
- The four original source roots: `AlphaFold -20261008T053401Z-1-001/` (303 files), `Cytoscape protein interactions-20261008T053406Z-1-001/` (32), `FASTA sequence of TFs-20261008T053415Z-1-001/` (41), and `STRING database information-20261008T053421Z-1-001/` (488), including FASTA, PDB, STRING, FunCoup, Cytoscape, MSA, model/cache archives, logs and citation assets.
- Original Excel workbook, curated JSON, original HTML prototype(s), source archives, imported test fixtures, and other research inputs.
- `.env`, `.env.*`, `backend/.env`, credentials, private keys, provider tokens and machine-specific settings.
- Original repository `.git` directory/history, full research checkout, and tracked history; `.gitignore` does not prevent already-tracked material from being transferred.
- Importers, validators, tests/fixtures, Alembic migrations, phase reports, development-only dependencies, caches, `node_modules`, temporary virtual environments, generated `frontend/dist`, and local logs.

No PDB, Cytoscape image, raw FASTA file, or research archive is needed for the current normal API/UI startup when the approved database is provisioned. The database itself contains protein sequence strings and structure/interaction metadata. It does **not** contain the PDB coordinate files or image bytes. The current API/UI can show sequence and metadata records; the current application has no file-serving route for the excluded PDB/Cytoscape archives. Database path fields point to source assets and do not make those assets available. Images or 3D coordinate files will not be available unless a separate, rights-reviewed delivery feature and assets are approved.

## 3. Canonical database table inventory

Database inspection was read-only. The main provenance fields below are database columns; “citation/attribution” describes what is actually recorded, not what rights have been established. No table has a license/licence or dedicated attribution column.

| Table | Rows | Purpose and main stored information | Source/provenance fields and citation evidence | License, privacy and internal-information assessment |
|---|---:|---|---|---|
| `alembic_version` | 1 | Schema revision marker. | `version_num`; no scientific citation. | No license or personal fields; internal schema metadata only. |
| `import_audits` | 1 | Import-run counts, status, validation summary and source hash. | `source_name`, `source_type`, `source_hash`, row counts and timestamp identify `data/raw/prototype_63_records.json` and its hash. This is import provenance, not per-record source rights. | No license/citation; contains project-internal source filename and processing metadata, not credentials or person/account fields. |
| `pathways` | 110 | Pathway labels and types. | `pathway_name`, `pathway_type`; connected to TFs through `tf_pathway_associations`; no per-row provider/citation URL. | No license/attribution recorded; no apparent personal/confidential fields. |
| `plants` | 30 | Display/common/scientific species names and NCBI taxonomy IDs (29 scientific names populated). | `ncbi_taxonomy_id`; names are part of curated records; no per-row source URL/citation. | No license/attribution recorded; biological taxonomy, no apparent personal/confidential fields. |
| `protein_interactions` | 489 | Partner identity and combined/evidence subscores. | `source_database`, `source_file`, `partner_uniprot`, score fields and image-path references. Read-only counts: STRING 482 rows/44 files; FunCoup 7 rows/1 file. | Provider/version/source-file are present; provider citation and terms/license are not stored. Relative asset paths are internal provenance references; no apparent personal/confidential fields. |
| `protein_sequences` | 46 | Protein amino-acid sequence and calculated length/mass. | `accession`, `fasta_header`, `source_filename`, `validation_status`, `provenance`; project FASTA audit identifies 41 supplied files and 46 sequence records. | No license/citation per sequence. Sequence and accession redistribution terms remain unresolved; filenames are internal provenance, not personal data. |
| `protein_structures` | 60 | AlphaFold2 model/rank/confidence and diagnostic metadata. | `model_identifier`, `structure_type`, PDB/plot path fields, `mean_plddt`, `template_homolog`, validation and notes. Project report identifies 12 ColabFold/AlphaFold2-ptm runs and 12 local `cite.bibtex` files. | No license or citation field in DB; run citations in excluded source archives are not a redistribution license. Relative paths/internal model metadata; no apparent personal/confidential fields. |
| `research_papers` | 60 | Paper title, journal/year and identifier metadata. | `doi`, `doi_url`, `pubmed_id`, `authors`, `raw_citation_text`. All 60 have DOI and DOI URL; 0 have PubMed ID; all 60 `authors` are NULL/empty; raw citation text is year-only (`Year: …`). | DOI/citation data are attribution aids, not license evidence. Missing authors and year-only raw citation mean displayed attribution is incomplete; no personal contact data found. |
| `stress_conditions` | 21 | Stress names, category and type. | `stress_name`, `stress_type`, `category`; connected to curated TF records by association table. | No license/attribution on rows; no apparent personal/confidential fields. |
| `target_genes` | 75 | Target gene symbol, description and plant association. | `gene_symbol`, `description`, `plant_id`; source mapping is the curated TF dataset/literature; no individual external source URL. | No license/citation per target; provenance/redistribution unresolved; no apparent personal/confidential fields. |
| `tf_families` | 23 | TF-family names/descriptions. | `name`, `description`; curated classification; no direct citation field. | No license/attribution recorded; no apparent personal/confidential fields. |
| `tf_identifiers` | 92 | External accessions, gene symbols, verification status and raw supplied text. | `identifier_type`, `identifier_value`, `verification_status`, `raw_supplied_text`, `source_file`; project mapping names UniProtKB, TAIR, NCBI Gene, NCBI taxonomy and gene symbols. | No source URL/license per identifier; 12 TF records are unverified per reconciliation report. Relative source filenames and curation notes are project provenance; no personal/confidential fields found. |
| `tf_paper_associations` | 63 | Links each TF study record to a paper, with evidence notes. | `tf_id`, `paper_id`, `evidence_notes`; paper DOI is linked through `research_papers`. | Has citation linkage, not license/attribution permission; manual source/citation checks still required. |
| `tf_pathway_associations` | 121 | TF-to-pathway relationships and notes. | `tf_id`, `pathway_id`, `notes`; no external citation field. | No license/attribution per relationship; source/provider traceability incomplete. |
| `tf_stress_associations` | 89 | TF-to-stress relationships and specific effects. | `tf_id`, `stress_id`, `specific_effect`, `notes`; original phrases retained in TF raw fields. | No license/attribution per relationship; scientific annotations require source mapping and redistribution review. |
| `tf_target_associations` | 76 | TF-to-target gene relationships and regulation/evidence. | `tf_id`, `target_gene_id`, `regulation_mode`, `evidence`; no citation field. | No license/attribution per relationship; source traceability incomplete. |
| `transcription_factors` | 63 | Curated TF names, plant/family links, regulatory effect, mechanism and evidence. | `source_dataset`, `source_row_index`, raw supplied fields, notes and verification status; 61 rows are `curated_excel`, 2 are `html_supplement`; literature is linked separately. | No license/attribution terms on records; 12 records are marked unverified by the reconciliation report. Contains a preserved curator uncertainty note, not personal/confidential data. |

The database has no identified email, telephone, account, or user fields. The `authors` column is empty for every paper row; the observed raw citation strings contain only year values. The DB holds scientific names, identifiers, sequences, and relative source file paths. No obvious private/confidential personal data or absolute machine paths were identified in the reviewed schema/content. This is not a formal privacy/legal audit, and internal source paths/import audit metadata should still be reviewed before publishing a database copy.

## 4. Scientific provenance, source evidence and licensing status

### Source groups identified from project records

| Content/source | Evidence in project/database | Citation or URL available in project | License/attribution status and unresolved point |
|---|---|---|---|
| Curated TF and stress-response records | `data_mapping_report.md` identifies the Excel workbook (61 data rows) and HTML prototype/JSON (63 curated records); `full_dataset_reconciliation.md` identifies 61 shared rows and 2 HTML-only records. DB stores `source_dataset` and source row index. | The 63-record reconciliation links records to primary-paper DOIs. Original workbook/prototype are project inputs, not external provider licensing evidence. | Original creator/owner, provenance, permission for public transfer, derivative rights and attribution are not documented. Owner confirmation required. |
| Plant names and gene identifiers | DB has 30 plants and 92 identifier records. Project mapping names NCBI taxonomy, NCBI Gene, UniProtKB, TAIR and gene symbols; identifier rows retain type/value/status and source file. | Identifier/accession names are present; no provider URL is recorded per identifier. Primary literature DOI links exist separately. | Source-specific terms and required attribution are not documented; confirm source/version and permitted redistribution. Twelve TF records are marked unverified in project reconciliation. |
| Research literature | 60 paper metadata rows; 60 DOI URLs, no PubMed IDs, no populated authors. | DOI URLs are recorded in the DB and identified citations are listed in the register below and `docs/full_dataset_reconciliation.md`. | The project records titles/journals/years/DOIs only; paper authors are missing. No article license or rights for copied text are documented. Do not equate DOI accessibility with permission to redistribute paper content or a compiled citation dataset. |
| FASTA/protein sequences | 41 original FASTA files were audited; 46 sequence records are embedded in DB. Sequence rows preserve accession, header, source filename and import provenance. | Accession/header identifiers exist; no source-provider URL or per-record citation is recorded. | Provider/source version and sequence-specific reuse terms are not documented. Confirm sequence source and redistribution terms; sequence metadata and the database sequence strings require review even when the FASTA archive is excluded. |
| AlphaFold/ColabFold structures | Project audit identifies 303 original files, 12 ColabFold/AlphaFold2-ptm suites, 60 PDB models, confidence metadata and 12 `cite.bibtex` files. DB holds 60 structure metadata rows and relative paths, not PDB bytes. | Local run citation files are documented as present in the excluded archive; no applicable source URL or per-record citation is stored in the DB. | Model/software/database/input sequence terms and output redistribution conditions were not recorded in project documentation. Do not infer terms from the “AlphaFold” label. |
| STRING protein interactions | Project reports identify 44 STRING packages, versions 11/12, 482 DB rows and source TSV/image files. DB records `source_database`, `source_file` and confidence/evidence scores. | Package/source names and versions are recorded; no provider URL or provider citation text was found in the reviewed project reports. | Current terms, attribution/citation requirements, score redistribution rules and permitted derived-database exposure remain unknown. |
| FunCoup interactions | Project reports identify one FunCoup v5 package, seven DB rows, PPV scores and source file. | Provider/version/source filename recorded; no provider URL or citation text identified in reviewed project reports. | Terms, attribution and redistribution permission unresolved. |
| Cytoscape and native interaction images | 32 original Cytoscape PNGs are documented; database interaction rows contain relative visual path references. | Project inventory identifies image files but no per-image external source URL/citation. | Authorship, included data rights and image reuse permission not documented. Images are not included in the candidate and are not served as raw files by the current API. |
| Pathway, target, family and stress annotations | Curated/normalized data are in 110 pathways, 75 target genes, 23 families and 21 stress conditions, with association notes/evidence. | Project source mapping ties these to the curated records and related literature; individual rows generally have no direct source URL/citation field. | Original annotation source, derivation and source-specific terms are not consistently recorded. Owner/curator must map records to sources and confirm rights. |

### Licensing and attribution categories

1. **Explicit license documented:** None was found in the reviewed canonical database, the Phase 8E/8G/8H/8H.1/8H.2 reports, or the cited data-ingestion reports for the scientific database content. No project-code license is included in the 72-file candidate.
2. **Attribution evidence recorded:** paper titles, journal/year/DOI URLs, TF-to-paper associations, source dataset/row values, accessions, source filenames and source provider names are present. The original AlphaFold archive includes per-run citation files. These are provenance/citation evidence, not proof of license or permission.
3. **Source identified, license unknown:** primary papers, NCBI/TAIR/UniProt identifiers and taxonomic references, FASTA sequence providers, ColabFold/AlphaFold2 runs and inputs, STRING v11/v12, FunCoup v5, and Cytoscape visuals.
4. **Redistribution permission unresolved:** the compiled database, the database-derived sequence/structure/interaction data, public API exposure, and any transfer of original research inputs. No license or permission is inferred from public availability, a DOI, or the existence of source files.
5. **Original/curated project data requiring owner confirmation:** the workbook, HTML prototype, curated JSON, curated TF annotations, and project-generated diagrams/models/derived records. Confirm authorship/ownership and rights before a public code/data release.

The npm lockfile contains package-specific license metadata for frontend dependencies, but no consolidated software bill of materials, third-party notices, or application-code license was found in the candidate. A separate code license and dependency notice review are needed before choosing public repository visibility.

### Paper citation register (as stored)

The database's title/journal/year/DOI metadata is listed below as the project's recorded citation evidence, not independently revalidated against publisher records. The `authors` field is NULL/empty for all 60 rows and `raw_citation_text` contains only year text. Correct missing author/citation fields and validate titles/DOI/journal/year before treating this as complete attribution.

| DB ID | Title (journal; year) | Recorded DOI URL |
|---:|---|---|
| 1 | The transcription factor SlDof22 involved in ascorbate accumulation and salinity stress in tomato. (Biochemical and Biophysical Research Communications; 2016) | https://doi.org/10.1016/j.bbrc.2016.04.148 |
| 2 | Salt tolerance function of the novel C2H2-type zinc finger protein TaZNF in wheat. (Plant Physiol. Biochem.; 2016) | https://doi.org/10.1016/j.plaphy.2016.04.033 |
| 3 | Transcriptional repression caused by Dof5.8 is involved in proper vein network formation in Arabidopsis thaliana leaves. (J. Plant Res.; 2015) | https://doi.org/10.1007/s10265-015-0712-0 |
| 4 | Genome-wide characterization and expression analysis of the Dof gene family related to abiotic stress in watermelon. (Peer Journal; 2020) | https://doi.org/10.7717/peerj.8358 |
| 5 | Multifaceted role of cycling DOF factor 3 (CDF3) in the regulation of flowering time and abiotic stress responses in Arabidopsis. (Plant Cell Environ.; 2017) | https://doi.org/10.1111/pce.12894 |
| 6 | Characterization of tomato cycling dof factors reveals conserved and new functions in the control offlowering time and abiotic stress responses. (J. Exp. Bot.; 2014) | https://doi.org/10.1093/jxb/ert451 |
| 7 | The apple DNA-binding one zinc-finger protein MdDof54 promotes drought resistance. (Horticulture Research; 2020) | https://doi.org/10.1038/s41438-020-00419-5 |
| 8 | Genome-wide analysis of BpDof genes and the tolerance to drought stress in birch (Betula platyphylla). (Peer Journal; 2021) | https://doi.org/10.7717/peerj.11938 |
| 9 | Brassica napus cycling dof Factor1 (BnCDF1) is involved in flowering time and freezing tolerance. (Plant Growth Regulation; 2016) | https://doi.org/10.1007/s10725-016-0168-9 |
| 10 | Overexpression of GhDof1 improved salt and cold tolerance and seed oil content in Gossypium hirsutum. (Journal of Plant Physiology; 2017) | https://doi.org/10.1016/j.jplph.2017.07.017 |
| 11 | Transcriptomic analysis of grapevine Dof transcription factor gene family in response to cold stress and functional analyses of the VaDof17d gene. (Plantations; 2021) | https://doi.org/10.1007/s00425-021-03574-8 |
| 12 | Genome-wide analysis of Dof transcription factors and their response to cold stress in rice (Oryza sativa l.). (BMC Genomics; 2021) | https://doi.org/10.1186/s12864-021-08104-0 |
| 13 | The walnut transcription factor JrGRAS2 contributes to high temperature stress tolerance involving in dof transcriptional regulation and HSP protein expression. (BMC Plant Biology; 2018) | https://doi.org/10.1186/s12870-018-1568-y |
| 14 | Rice OsDOF15 contributes to ethylene-inhibited primary root elongation under salt stress. (New Phytologies; 2019) | https://doi.org/10.1111/nph.15824 |
| 15 | Transcription factor OsDOF18 controls ammonium uptake by inducing ammonium transporters in rice roots (Mol. Cells; 2017) | https://doi.org/10.14348/molcells.2017.2261 |
| 16 | Solanum lycopersicum agamous-like MADS-box protein AGL15 like gene, SlMBP11, confers salt stress tolerance. (Molecular Breeding; 2016) | https://link.springer.com/article/10.1007/s11032-016-0544-1 |
| 17 | Suppression of the MADS-box gene SlMBP8 accelerates fruit ripening of tomato (Solanum lycopersicum). (Plant Physiology and Biochemistry; 2017) | https://doi.org/10.1016/j.plaphy.2017.06.019 |
| 18 | CaMADS, a MADS-box transcription factor from pepper, plays an important role in the response to cold, salt, and osmotic stress. (Plant Sci.; 2019) | https://doi.org/10.1016/j.plantsci.2018.11.020 |
| 19 | Expression pattern and function analyses of the MADS transcription factor genes in wheat (Triticum aestivum L.) under phosphorus-starvation condition. (J. Integr. Agric.; 2016) | https://doi.org/10.1016/S2095-3119(15)61167-4 |
| 20 | Rice MADS3 regulates ROS homeostasis during late anther development. (The Plant Cell; 2011) | https://doi.org/10.1105/tpc.110.074369 |
| 21 | MADS-box transcription factor OsMADS25 regulates root development through affection of nitrate accumulation in rice. (PLoS ONE; 2015) | https://doi.org/10.1371/journal.pone.0135196 |
| 22 | OsMADS25 regulates root system development via auxin signaling in rice. (The Plant Journal; 2018) | https://doi.org/10.1111/tpj.14007 |
| 23 | High-temperature-induced defects in tomato (Solanum lycopersicum) anther and pollen development are associated with reduced expression of B-class floral patterning genes. (PLoS ONE; 2016) | https://doi.org/10.1371/journal.pone.0167614 |
| 24 | MADS-Box Genes Are Key Components of Genetic Regulatory Networks Involved in Abiotic Stress and Plastic Developmental Responses. (Frontiers in Plant Science; 2019) | https://doi.org/10.3389/fpls.2019.00853 |
| 25 | Identification and expression responses of TCP gene family in Opisthopappus taihangensis under abiotic stress. (Frontiers in Plant Science; 2025) | https://doi.org/10.3389/fpls.2025.1499244 |
| 26 | Genome wide analysis of NLP transcription factors reveals their role in nitrogen stress tolerance of rice. (Scientific Reports; 2020) | https://doi.org/10.1038/s41598-020-66338-6 |
| 27 | NIN-like protein 7 transcription factor is a plant nitrate sensor. (Science; 2022) | https://doi.org/10.1126/science.add1104 |
| 28 | Nuclear retention of the transcription factor NLP7 orchestrates the early response to nitrate in plants. (Nature Communications; 2013) | https://doi.org/10.1038/ncomms2650 |
| 29 | NIN interacts with NLPs to mediate nitrate inhibition of nodulation in Medicago truncatula. (Nature Plants; 2018) | https://doi.org/10.1038/s41477-018-0261-3 |
| 30 | NLP1 reciprocally regulates nitrate inhibition of nodulation through SUNN-CRA2 signaling in Medicago truncatula. (Plant Communications; 2021) | https://doi.org/10.1016/j.xplc.2021.100183 |
| 31 | Genome-wide survey and expression analysis of NIN-like Protein (NLP) genes reveals its potential roles in the response to nitrate signaling in tomato. (BMC Plant Biology; 2021) | https://doi.org/10.1186/s12870-021-03116-0 |
| 32 | [Cold-response study cited as Ding et al., 2022]NIN‑like proteins (NLPs) as crucial nitrate sensors: an overview of their roles in nitrogen signaling, symbiosis, abiotic stress, and beyond. (journal NULL; stored year 2022) | https://doi.org/10.1007/s12298-024-01485-y |
| 33 | Genes, pathways and transcription factors involved in seedling stage chilling stress tolerance in Indica rice through RNA-Seq analysis. (BMC Plant Biology; 2019) | https://doi.org/10.1186/s12870-019-1922-8 |
| 34 | NLP2-NR module associated NO is involved in regulating seed germination in rice under salt stress. (Plants; 2022) | https://doi.org/10.3390/plants11060795 |
| 35 | Rice NIN-LIKE PROTEIN 4 plays a pivotal role in nitrogen use efficiency. (Plant Biotechnology Journal; 2021) | https://doi.org/10.1111/pbi.13475 |
| 36 | NIN-like protein 8 is a master regulator of nitrate-promoted seed germination in Arabidopsis. (Nature Communications; 2016) | https://doi.org/10.1038/ncomms13179 |
| 37 | GmNLP7a inhibits soybean nodulation by interacting with GmNIN1a. (The Crop Journal; 2023) | https://doi.org/10.1016/j.cj.2023.03.016 |
| 38 | GmNFYA13 Improves Salt and Drought Tolerance in Transgenic Soybean Plant. (Frontiers in Plant Science; 2020) | https://doi.org/10.3389/fpls.2020.587244 |
| 39 | The Saltol QTL-localized transcription factor OsGATA8 plays an important role in stress tolerance and seed development in Arabidopsis and rice. (Journal of Experimental Botany; 2019; raw citation `Year: 2019*`) | https://doi.org/10.1093/jxb/erz368 |
| 40 | Global gene expression analysis using RNA-seq uncovered a new role for SR1/CAMTA3 transcription factor in salt stress. (Scientific Reports; 2016) | https://doi.org/10.1038/srep27021 |
| 41 | Vascular Plant One-Zinc-Finger (VOZ) Transcription Factors Are Positive Regulators of Salt Tolerance in Arabidopsis. (Frontiers in Plant Science; 2018) | https://doi.org/10.3390/ijms19123731 |
| 42 | EIN3 and SOS2 synergistically modulate plant salt tolerance. (Scientific Reports; 2017) | https://doi.org/10.1038/srep44637 |
| 43 | Overexpression Analysis of PtrLBD41 Suggests Its Involvement in Salt Tolerance and Flavonoid Pathway in Populus trichocarpa. (International Journal of Molecular Sciences; 2024) | https://doi.org/10.3390/ijms252212349 |
| 44 | Functional analysis of maize GRAS transcription factor gene ZmGRAS72 in response to drought and salt stresses. (Agriculture Communications; 2024) | https://doi.org/10.1016/j.agrcom.2024.100054 |
| 45 | Genome wide identification of the trihelix transcription factors and overexpression of Gh_A05G2067 (GT-2), a novel gene contributing to increased drought and salt stresses tolerance in cotton. (Physiologia Plantarum; 2019) | https://doi.org/10.1111/ppl.12920 |
| 46 | Overexpression of cotton Trihelix transcription factor GhGT-3b_A04 enhances resistance to Verticillium dahliae and affects plant growth in Arabidopsis thaliana. (Journal of Plant Physiology; 2023) | https://doi.org/10.1016/j.jplph.2023.153947 |
| 47 | A C2H2 zinc-finger protein OsZFP213 interacts with OsMAPK3 to enhance salt tolerance in rice. (Journal of Plant Physiology; 2018) | https://doi.org/10.1016/j.jplph.2018.07.003 |
| 48 | OsADR3 increases drought stress tolerance by inducing antioxidant defense mechanisms and regulating OsGPX1 in rice (Oryza sativa L.). (The Crop Journal; 2021) | https://doi.org/10.1016/j.cj.2020.12.005 |
| 49 | Overexpression of SlGATA17 Promotes Drought Tolerance in Transgenic Tomato Plants by Enhancing Activation of the Phenylpropanoid Biosynthetic Pathway. (Frontiers in Plant Science; 2021) | https://doi.org/10.3389/fpls.2021.634888 |
| 50 | BBX21 reduces abscisic acid sensitivity, mesophyll conductance and chloroplast electron transport capacity to increase photosynthesis and water use efficiency in potato plants cultivated under moderated drought. (The Plant Journal; 2021) | https://doi.org/10.1111/tpj.15499 |
| 51 | PLATZ2 negatively regulates salt tolerance in Arabidopsis seedlings by directly suppressing the expression of the CBL4/SOS3 and CBL10/SCaBP8 genes. (Journal of Experimental Botany; 2020) | https://doi.org/10.1093/jxb/eraa259 |
| 52 | Regulation of drought tolerance in Arabidopsis involves the PLATZ4-mediated transcriptional repression of plasma membrane aquaporin PIP2;8. (The Plant Journal; 2023) | https://doi.org/10.1111/tpj.16235 |
| 53 | The SPL transcription factor TaSPL6 negatively regulates drought stress response in wheat. (Plant Physiology and Biochemistry; 2024) | https://doi.org/10.1016/j.plaphy.2023.108264 |
| 54 | Genome-Wide Analysis of the YABBY Transcription Factor Family in Pineapple and Functional Identification of AcYABBY4 Involvement in Salt Stress. (International Journal of Molecular Sciences; 2019) | https://doi.org/10.3390/ijms20235863 |
| 55 | Maize ZmBES1/BZR1-1 transcription factor negatively regulates drought tolerance. (Plant Physiology and Biochemistry; 2023) | https://doi.org/10.1016/j.plaphy.2023.108188 |
| 56 | Tomato BZR/BES transcription factor SlBZR1 positively regulates BR signaling and salt stress tolerance in tomato and Arabidopsis. (Plant Science; 2021) | https://doi.org/10.1016/j.plantsci.2020.110719 |
| 57 | Salt stress activates the CDK8-AHL10-SUVH2/9 module to dynamically regulate salt tolerance in Arabidopsis. (Nature Communications; 2025) | https://doi.org/10.1038/s41467-025-57806-6 |
| 58 | ABA-induced CCCH tandem zinc finger protein OsC3H47 decreases ABA sensitivity and promotes drought tolerance in Oryza sativa. (Biochemical and Biophysical Research Communications; 2015) | https://doi.org/10.1016/j.bbrc.2015.05.087 |
| 59 | Integration of C3H15-mediated transcriptional and post-transcriptional regulation confers plant thermotolerance in Arabidopsis. (The Plant Journal; 2024) | https://doi.org/10.1111/tpj.16877 |
| 60 | The Arabidopsis CCCH protein C3H14 contributes to basal defense against Botrytis cinerea mainly through the WRKY33-dependent pathway. (Plant, Cell & Environment; 2020) | https://doi.org/10.1111/pce.13771 |

**Specific metadata flags:** row 16 stores `doi="article/10.1007/s11032-016-0544-1"` while `doi_url` points to a Springer article URL; confirm/correct canonical DOI before release. Row 32 has a title prefix referencing a “Cold-response study cited as Ding et al., 2022”, a DOI with a 2024 date segment, stored year 2022, and NULL journal; confirm whether this is a primary-paper citation, review, or composite note. Row 39's raw citation text is `Year: 2019*`. Row 41's stored journal is Frontiers in Plant Science while the DOI prefix `10.3390/ijms` appears inconsistent with that journal name; verify the publisher citation rather than assuming either field is correct. The values above are database contents, not independent bibliographic corrections.

## 5. Database release assessment

| Data category | Source | Current attribution | Available licensing evidence | Redistribution risk | Owner decision required |
|---|---|---|---|---|---|
| TF records, mechanisms, stress links, target genes and pathways | Project workbook, HTML prototype/curated JSON, and literature-derived curation. | Source dataset/row, raw supplied text, linked DOI records and evidence notes; per-record source/rights are incomplete. | No explicit license in DB/reports. | High/unknown: compiled curated records and derivative annotations are exposed by public API. | Confirm creator/rights holder, source mapping, terms and attribution for each content group; decide release or hold. |
| Plant and gene identifiers | Curated project records plus NCBI/TAIR/UniProt and gene-symbol references. | Identifier type/value/source filename; limited source/version URLs. | No provider license terms recorded. | Unknown; identifiers and names are not proof of permission for assembled database redistribution. | Verify provider-specific use/attribution rules and mapping provenance. |
| Paper metadata | 60 DOI-linked title/journal/year records. | DOI links and TF-paper associations, but 0 authors and year-only raw citations. | No article or compiled-metadata license recorded. | Attribution incomplete; one malformed DOI field and other citation metadata need manual verification. | Approve a corrected citation register and rights/terms review; do not include article text without separate permission. |
| Protein sequences | 46 embedded DB sequences from 41 original FASTA files. | Accession, FASTA header, source filename and import validation/provenance. | No per-sequence license/attribution evidence in DB. | High/unknown because sequences are served as scientific records and are distinct from source-archive exclusion. | Identify provider/source/version for each sequence and approve database/API redistribution terms. |
| Structure metadata | 60 AlphaFold2 model/rank/confidence records from 12 ColabFold/AlphaFold2-ptm suites. | Model IDs, confidence metrics, validation notes, relative file paths; run citation files are in the excluded source archive. | No license terms or row-level citation in DB. | Unknown; no PDB coordinates are present in DB, but metadata and model outputs still need review. | Verify input sequence/model terms, attribution and permission for metadata/API exposure. |
| STRING interactions | 482 rows, 44 STRING v11/v12 packages, with scores/subscores. | `source_database`, `source_file` and data scores. | Provider citation/terms not documented in project records. | High/unknown: provider-specific scored edges and data are publicly exposed if DB/API is released. | Review applicable version-specific terms and citation/redistribution conditions; approve or exclude. |
| FunCoup interactions | 7 rows from one FunCoup v5 package. | `source_database`, `source_file`, PPV and notes. | Provider citation/terms not documented in project records. | High/unknown for same reason; do not assume STRING rules apply. | Verify FunCoup-specific terms and attribution; approve or exclude. |
| Cytoscape/native images | 32 original Cytoscape PNGs and linked native network image path metadata. | Relative image filenames/paths; no per-image citation. | No image license/attribution evidence recorded. | High/unknown if later published; original images are excluded and current app does not serve them. | Identify authorship/embedded third-party data and obtain reuse permission before any image release. |
| Import audit/internal provenance | One import record naming project JSON, its hash, processing result and timestamp. | Explicit source name/hash and validation summary. | Not applicable as a scientific provider license; no publication notice. | Low scientific-data risk, but conveys internal project filenames and workflow metadata. | Decide whether to retain or omit from a public database snapshot after verifying no operationally sensitive content. |
| Application code and build dependencies | Project-owned source plus React/Vite/FastAPI dependencies. | Package manifests/lockfile and pinned Python requirements. | No project-code license; npm lockfile includes package-level license metadata only. | Public source transfer rights and third-party notice completeness are unresolved independently of scientific-data rights. | Choose repository visibility, code license, and dependency notice process before public repository creation. |

The application can operate using the database without including original FASTA, PDB, STRING, FunCoup or Cytoscape archives: the database supplies sequence strings, scores/interactors and structure metadata. This was exercised against the Phase 8H candidate with a separate local DB copy. The source archives are still needed to audit, re-import or restore those records, and the database's presence does **not** establish that the compiled data may be redistributed.

Recommended interim release policy: keep the deployment database and public scientific API blocked until every data category has an owner-approved source/terms/attribution record. A code-only candidate can be evaluated separately, but only after selecting code licensing and repository visibility, reviewing README/config, and checking dependency notices. If source rights remain unresolved, keep the service private/restricted or defer release rather than silently presenting the database as cleared.

## 6. Render security and hosting decisions

| Decision area | Known | Uncertain / risk | Evidence and owner decision |
|---|---|---|---|
| Trusted proxy / forwarded client address | Phase 8G requires a non-empty, valid `TRUSTED_PROXY_CIDRS` in production and recommends Uvicorn `--no-proxy-headers` so the app validates the immediate peer before trusting forwarded addresses. The application rejects production startup without the setting. | The official Render documents reviewed do not publish inbound load-balancer CIDRs or a verified ingress-proxy discovery mechanism. Render's dashboard-described ranges and dedicated IP sets are **outbound** only and must not be used for incoming proxy trust. Without trusted ranges, traffic is bucketed by direct peer; behind a common ingress proxy, different callers could share one limiter bucket. | Official docs: [Web Services](https://render.com/docs/web-services) (TLS terminates at Render's load balancer and inbound traffic is forwarded to the service); [Outbound IP Addresses](https://render.com/docs/outbound-ip-addresses); [Dedicated IPs](https://render.com/docs/dedicated-ips). Obtain written Render support guidance for the intended service or approve a safe alternative trust design before setting any CIDR or deploying. No CIDR is proposed here. |
| Rate limiter | Fixed window, 120 API requests per client per 60 seconds, separate 240 health requests per 60 seconds; `OPTIONS` bypasses it; 10,000 in-memory client/category keys; 429 includes `Retry-After`. | State resets on process restart and is not shared across instances; key eviction at capacity weakens long-term fairness. It is an application-level throttle, not a DDoS defense or global quota. It may become a shared bucket if the immediate peer is a common proxy and trusted forwarded IP is unavailable. | Phase 8G implementation/report and Phase 8H local tests. For low-volume, read-mostly scientific browsing, it is a proportionate best-effort initial control only if client identity works and the owner accepts the limitation. Approve expected traffic/budget and whether single-instance local state is sufficient. |
| Persistent disk and SQLite | Proposed layout is a paid Render Python Web Service with disk at `/var/data`, `DATABASE_URL=sqlite:////var/data/phytostress.db`, and a single API instance. Disk persists only files under mount path. | Render disk is available to one service instance; Render docs say disk-backed services cannot scale to multiple instances and disk-backed deploys have downtime. SQLite local-file storage is not a multi-instance/high-availability database. A restart/redeploy can interrupt service. | [Render Disks](https://render.com/docs/disks), reviewed 2026-11-03; [Web Services](https://render.com/docs/web-services). Approve one-instance/read-mostly maintenance-window operation or revisit architecture if availability, write concurrency or horizontal scaling is required. |
| Backups/recovery | Phase 8E recommends separate encrypted off-host SQLite-consistent backups, checksums/manifests, integrity/count checks and periodic restore drills. Render documents automatic daily disk snapshots with seven-day retention. | A whole disk snapshot restore can discard later changes and is not equivalent to a tested SQLite backup/restore. No owner-approved backup custodian, retention, recovery point objective (RPO), recovery time objective (RTO), or restore schedule is recorded. | [Render Disks](https://render.com/docs/disks) and Phase 8E database operations section. Approve independent backup target, encryption/access control, retention, RPO/RTO, custodian and restore-test cadence before provisioning production data. |
| Health checks and service startup | Use `GET /api/health/ready` as database readiness; production start command must bind to `0.0.0.0:$PORT` and disable Uvicorn automatic forwarded-header rewriting. | Production domains, CORS origin, disk path/data provisioning, and trusted proxy ranges remain operator inputs. The candidate does not include database or Render config. | [Render Health Checks](https://render.com/docs/health-checks), [Web Services](https://render.com/docs/web-services), Phase 8E/8G. Owner must approve exact domains, health path, environment values and readiness acceptance; do not deploy placeholders. |
| Public access and scientific exposure | Current API is anonymous GET-only, exact-origin CORS, no credentials. It exposes TF, plant, family, stress, paper, pathway, target, sequence, structure metadata and interaction data. | CORS is not authentication; non-browser clients are not constrained by browser CORS. Public data rights are unresolved and rate limiting is local best-effort. | Phase 8G/8H reports. Decide whether anonymous public exposure is approved only after rights review; otherwise keep private/restricted or defer. |

No Render service, host, disk, environment variable or proxy value was created or configured for this review.

## 7. Linux and mobile verification

| Verification | Status | Evidence |
|---|---|---|
| Windows backend/frontend integration | **PASSED** | Phase 8H/8H.2 tested the isolated candidate with pinned Python dependencies, Node.js 22.16/npm 10.9.2, `npm ci`, Vite build/proxy and representative API requests using a local test DB copy. |
| Desktop browser integration | **PASSED** | Phase 8H.2 checked dashboard, catalogue, search, plant/family/stress filters, pagination, a TF profile, sequence/structure metadata, interaction search/sorting and unknown identifier. No application console/runtime errors or unexpected failed application requests were observed. |
| Linux compatibility | **NOT VERIFIED** | Phase 8H.1 found no installed WSL distribution and no Docker/Podman runtime. No Linux production-command, dependency, API, CORS or rate-limit result is claimed. |
| Mobile/narrow-width browser | **NOT VERIFIED** | In Phase 8H.2 the browser canvas remained 1280×720 despite a resize attempt; no 390-pixel viewport result is claimed. |

**Recommended future Linux CI procedure (not executed):** use an approved, isolated Ubuntu CI runner (for example a pinned Ubuntu LTS image); check out only the approved source/test inputs; install Python exactly from `.python-version` and the exact `backend/requirements.txt`; run the backend suite against ephemeral test databases, not the canonical production DB; start the candidate with production-mode settings and a test-only loopback proxy value, `--no-proxy-headers`, and an isolated DB copy; exercise liveness/readiness, representative scientific GET endpoints, rate-limit and CORS allow/deny behavior; run Node.js 22.16.0/npm 10.9.2 (or another owner-approved version matching the lockfile/toolchain), `npm ci`, and `npm run build`; inspect the configured production API base in build output without using credentials or publishing placeholder URLs. Keep tests and test fixtures out of deployment runtime source unless separately approved. Add a real narrow-width browser pass (e.g. 390×844) with console/network checks after Linux CI. Record exact runner/tool versions and artifacts before requesting release approval.

## 8. Integrity and Git preservation verification

### Canonical database

- Path: repository-root `phytostress.db`; inspection used SQLite URI `mode=ro` and `PRAGMA query_only=ON`.
- Size: 786,432 bytes.
- SHA-256: `6b58bc90eb80f97726fcc5b45032419d7f6b549f21fc40319c747db0f83961a4` — matches the required canonical hash.
- `PRAGMA integrity_check`: `ok`.
- All 17 table counts:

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

### Biological sources and prototypes

- Four original biological-source roots: **864 files**, **207,905,575 bytes**.
- Recomputed manifest SHA-256: `a013c780ec4607d7a26a26c370900d5fc9c75f576e244cb1cbedfdba7f4d503a`, matching the Phase 8H/8H.1 baseline. Manifest serialization sorted the repository-relative forward-slash paths and hashed `relative_path NUL byte_length NUL file_SHA256 LF`.
- Git status showed no changes under any of the four source roots.
- `reference/PhytoStress_TF_Atlas.html`: 78,038 bytes; SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`.
- `frontend/prototype-reference/index.html`: 78,038 bytes; SHA-256 `63b8013d87aa5947c89ac6e4fccfc19a9a85a200fcef2c4cbb5ee8fda2c1cd95`. This copy is pre-existing untracked work and remains unchanged.

### Candidate

The Phase 8H deployment candidate manifest matched on-disk contents exactly: **72/72** files in `source/`, matching path, size and SHA-256. The adjacent local-only test DB is outside `source/`; it is not part of this allowlist and must not be transferred. Direct checks found no `.db`/SQLite file, `.env`, `.git` directory, `node_modules`, `dist`, tests or fixtures in `source/`.

### Git state

- Branch: `anudhritibhattacharjee-png-phase-6-5-backend-cleanup`.
- Immediately before this report, Git status contained **209 paths**: 62 staged, 51 unstaged and 96 untracked (including pre-existing untracked directory contents). This exact status was saved for post-write comparison.
- No stage/unstage, commit, push, merge, checkout, reset, stash, rebase or history operation was performed. No existing staged, unstaged or untracked work was changed.
- The only intended repository change is this approval packet. Final status and whitespace checks must be verified after writing.

## 9. Exact owner approvals required

| Decision | Known | Uncertain | Evidence supporting recommendation | Owner decision |
|---|---|---|---|---|
| Create separate deployment-only GitHub repository | The 72-file code candidate is isolated from original source data and Git history. | Repository owner, visibility, code license and whether the README/config should be revised are not approved. Candidate contains no `LICENSE`/`NOTICE`. | Exact candidate-manifest match; Phase 8H source-isolation findings; this file-level audit. | Approve or decline a separate repository; specify public/private visibility, owner/maintainers, code license, README disposition and required third-party notices. |
| Transfer application code | Candidate scan found no actual secret values or private-key blocks; it contains runtime/build source and dev config. | Pattern scans cannot prove absence of all secrets; no project-code license is supplied; dependency notice audit is incomplete. | 72-file allowlist and content review above. | Approve exact source transfer only after code ownership/license and dependency notices are confirmed. |
| Release compiled scientific database/API | Database is intact and supports current application behavior without original archives. | Source-specific licenses, attribution, derivative terms and redistribution permission remain unknown; API is anonymous. | Table inventory, provenance fields, DOI register, and Phase 8H/8H.1 rights checklist. | Approve, restrict or defer each data category in §5. No public API/database release until the owner records decisions and required notices. |
| Curated records and paper attribution | 63 TF entries are traceable at dataset/row level; 60 paper records have DOI URLs. | All 60 author fields are empty; year-only raw citations; row 16 has noncanonical DOI; row 32 citation is ambiguous; 12 TF records are marked unverified. | Read-only SQLite results and `full_dataset_reconciliation.md`. | Assign a curator to validate all 60 citations and the 63 records; decide how to treat unverified entries; approve corrected citation/attribution data before public release. |
| Sequence, structure, interaction and image data | Counts, provider labels and source filenames/paths are present; STRING/FunCoup records can be distinguished. | Per-source/version licensing and attribution terms are not recorded; structure inputs and derived assets need their own review. | FASTA, AlphaFold, STRING/FunCoup and Cytoscape project inventory/import reports; DB source fields. | Approve each provider/data type separately or exclude the category. Confirm whether API exposure is acceptable even when original archives are omitted. |
| Render proxy trust and rate limiting | Production code fails closed without `TRUSTED_PROXY_CIDRS`; single-instance in-memory limits are tested locally. | No verified Render ingress CIDRs/mechanism identified in reviewed official docs; rate state resets and does not share; shared-proxy peer could combine clients into one bucket. | Phase 8G/8H.1 and official Render docs in §6. | Obtain written Render ingress/header guidance or approve another safe design. Then approve client-IP trust and whether local single-instance rate limiting is sufficient. Never substitute outbound addresses or guess CIDRs. |
| SQLite, persistent disk, backups and availability | Render disk supports durable files under mount path but is single-instance; SQLite fits a low-write single-instance design. | Production data provisioning, backup custodian, retention, RPO/RTO, restore cadence and downtime tolerance are undecided. | Phase 8E and current [Render Disks](https://render.com/docs/disks) documentation. | Approve the one-instance maintenance-window model and a tested encrypted off-host backup/recovery plan, or request a new storage/hosting design. |
| Verification gaps | Windows/desktop tests passed; DB integrity is verified. | Linux and narrow/mobile tests remain unverified. | Phase 8H.1 and Phase 8H.2 report. | Require Linux CI and a narrow-width browser pass before Phase 8I.2 repository/release work. |

## 10. Recommended next phase

After explicit owner decisions, a narrowly scoped **Phase 8I.2 — Release Approval and Repository Preparation** may:

1. Finalize a source-by-source rights and attribution matrix, correct paper metadata, and record which database categories are approved, restricted or excluded.
2. Select repository visibility and a project-code license; review dependency notices; correct candidate README and decide whether to retain the development-only Vite proxy configuration in the repository.
3. Obtain authoritative Render ingress proxy/header guidance or approve a safe alternative without guessed CIDRs; approve the production traffic/rate-limit and SQLite/backup model.
4. Complete Linux CI and mobile-width browser verification using isolated test data.
5. Only after a separate explicit approval, create the approved deployment repository from a freshly verified allowlist. Transfer no database or biological research archives unless separately approved.

This packet authorizes none of those actions. No Phase 8I.2 work or repository creation was started.
