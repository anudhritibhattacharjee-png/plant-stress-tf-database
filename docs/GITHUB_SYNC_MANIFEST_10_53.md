# GitHub Synchronization Manifest — Phase 10.53

Review-only manifest for local-only files. No staging, commit, push, deployment, or infrastructure action was performed.

## Summary

- Local-only individual paths: 234
- Workspace state before this report: 0 staged entries; 204 status entries (119 tracked paths including 34 deletions; 115 untracked files). This report adds one untracked report file and is excluded from its own 234 rows.
- Categories: A app source/tooling; B automated tests; C documentation/reports; D scientific data/datasets; E local DBs/backups; F secrets/environment files; G Python caches/generated artifacts; H IDE/temporary/prototype files; I protected/approval-required files; U unclassified.
- Actions: INCLUDE, EXCLUDE, or OWNER APPROVAL REQUIRED.

## Intent-to-add / empty-index-blob note

`.gitignore`, `README.md`, `docs/phase6_5_backend_cleanup_plan.md`, and `docs/phase6_5_cleanup_completion_report.md` were previously intent-to-add with empty index blobs. Verify their index entries with `git ls-files -s` before normal staging/commit; do not treat an empty index blob as content.

## Manifest

| # | Path | Status | Category | Purpose | Action | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `.gitignore` | ?? | A | Project tooling/configuration. | INCLUDE | Project tooling/configuration; include. |
| 2 | `.kilo/kilo.jsonc` | ?? | F | Local agent/IDE configuration; may contain credentials and is not project source. | EXCLUDE | Local configuration/credential risk; not project source. |
| 3 | `.python-version` | ?? | A | Project tooling/configuration. | INCLUDE | Project tooling/configuration; include. |
| 4 | `FASTA sequence of TFs-20261008T053415Z-1-001/FASTA sequence of TFs/CDF3.txt` | M | D | Authoritative Q8LFV3/448 FASTA reference input. | INCLUDE | Authoritative scientific reference input. |
| 5 | `PhytoStress_TF_Atlas.html` | D | H | Standalone prototype/temporary/IDE file; not project source. | EXCLUDE | Prototype/temporary artifact; exclude. |
| 6 | `README.md` | ?? | C | Project README/documentation. | INCLUDE | Project documentation; include. |
| 7 | `Transcription factors regulating plant stress (1).xlsm` | M | D | Source scientific dataset/workbook. | INCLUDE | Source scientific dataset/workbook. |
| 8 | `backend/.env` | D | F | Real environment file containing secrets/credentials; deleted from worktree. | EXCLUDE | Secret/credential material; deleted; never stage or restore. |
| 9 | `backend/.env.example` | M | F | Environment template; keys require owner review before inclusion. | OWNER APPROVAL REQUIRED | Template may expose configuration/secret patterns; owner review required. |
| 10 | `backend/api/__init__.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 11 | `backend/api/__pycache__/__init__.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 12 | `backend/api/__pycache__/dependencies.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 13 | `backend/api/__pycache__/main.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 14 | `backend/api/dependencies.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 15 | `backend/api/main.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 16 | `backend/api/routes/__init__.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 17 | `backend/api/routes/__pycache__/__init__.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 18 | `backend/api/routes/__pycache__/families.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 19 | `backend/api/routes/__pycache__/health.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 20 | `backend/api/routes/__pycache__/interactions.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 21 | `backend/api/routes/__pycache__/papers.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 22 | `backend/api/routes/__pycache__/pathways.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 23 | `backend/api/routes/__pycache__/plants.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 24 | `backend/api/routes/__pycache__/search.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 25 | `backend/api/routes/__pycache__/sequences.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 26 | `backend/api/routes/__pycache__/stress_conditions.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 27 | `backend/api/routes/__pycache__/structures.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 28 | `backend/api/routes/__pycache__/targets.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 29 | `backend/api/routes/__pycache__/transcription_factors.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 30 | `backend/api/routes/families.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 31 | `backend/api/routes/health.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 32 | `backend/api/routes/interactions.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 33 | `backend/api/routes/papers.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 34 | `backend/api/routes/pathways.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 35 | `backend/api/routes/plants.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 36 | `backend/api/routes/search.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 37 | `backend/api/routes/sequences.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 38 | `backend/api/routes/stress_conditions.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 39 | `backend/api/routes/structures.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 40 | `backend/api/routes/targets.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 41 | `backend/api/routes/transcription_factors.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 42 | `backend/app/__pycache__/__init__.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 43 | `backend/app/__pycache__/config.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 44 | `backend/app/__pycache__/database.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 45 | `backend/app/auth.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 46 | `backend/app/config.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 47 | `backend/app/main.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 48 | `backend/app/models/__pycache__/__init__.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 49 | `backend/app/models/__pycache__/audit.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 50 | `backend/app/models/__pycache__/family.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 51 | `backend/app/models/__pycache__/identifier.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 52 | `backend/app/models/__pycache__/interaction.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 53 | `backend/app/models/__pycache__/paper.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 54 | `backend/app/models/__pycache__/plant.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 55 | `backend/app/models/__pycache__/sequence.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 56 | `backend/app/models/__pycache__/stress.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 57 | `backend/app/models/__pycache__/structure.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 58 | `backend/app/models/__pycache__/target.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 59 | `backend/app/models/__pycache__/tf.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 60 | `backend/app/nonce_store.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 61 | `backend/app/rate_limit.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 62 | `backend/app/routers/__init__.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 63 | `backend/app/routers/dependencies.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 64 | `backend/app/routers/families.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 65 | `backend/app/routers/health.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 66 | `backend/app/routers/interactions.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 67 | `backend/app/routers/papers.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 68 | `backend/app/routers/pathways.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 69 | `backend/app/routers/plants.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 70 | `backend/app/routers/search.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 71 | `backend/app/routers/sequences.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 72 | `backend/app/routers/stress_conditions.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 73 | `backend/app/routers/structures.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 74 | `backend/app/routers/targets.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 75 | `backend/app/routers/transcription_factors.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 76 | `backend/app/schemas/__init__.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 77 | `backend/app/schemas/families.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 78 | `backend/app/schemas/interactions.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 79 | `backend/app/schemas/pagination.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 80 | `backend/app/schemas/papers.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 81 | `backend/app/schemas/pathways.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 82 | `backend/app/schemas/plants.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 83 | `backend/app/schemas/search.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 84 | `backend/app/schemas/sequences.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 85 | `backend/app/schemas/stress_conditions.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 86 | `backend/app/schemas/structures.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 87 | `backend/app/schemas/targets.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 88 | `backend/app/schemas/transcription_factors.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 89 | `backend/app/services/__init__.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 90 | `backend/requirements-dev.txt` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 91 | `backend/requirements.txt` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 92 | `backend/schemas/__init__.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 93 | `backend/schemas/__pycache__/__init__.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 94 | `backend/schemas/__pycache__/families.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 95 | `backend/schemas/__pycache__/interactions.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 96 | `backend/schemas/__pycache__/pagination.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 97 | `backend/schemas/__pycache__/papers.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 98 | `backend/schemas/__pycache__/pathways.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 99 | `backend/schemas/__pycache__/plants.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 100 | `backend/schemas/__pycache__/search.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 101 | `backend/schemas/__pycache__/sequences.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 102 | `backend/schemas/__pycache__/stress_conditions.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 103 | `backend/schemas/__pycache__/structures.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 104 | `backend/schemas/__pycache__/targets.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 105 | `backend/schemas/__pycache__/transcription_factors.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 106 | `backend/schemas/families.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 107 | `backend/schemas/interactions.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 108 | `backend/schemas/pagination.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 109 | `backend/schemas/papers.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 110 | `backend/schemas/pathways.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 111 | `backend/schemas/plants.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 112 | `backend/schemas/search.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 113 | `backend/schemas/sequences.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 114 | `backend/schemas/stress_conditions.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 115 | `backend/schemas/structures.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 116 | `backend/schemas/targets.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 117 | `backend/schemas/transcription_factors.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 118 | `backend/tests/__pycache__/__init__.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 119 | `backend/tests/__pycache__/conftest.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 120 | `backend/tests/__pycache__/test_alphafold_import.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 121 | `backend/tests/__pycache__/test_api.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 122 | `backend/tests/__pycache__/test_database_schema.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 123 | `backend/tests/__pycache__/test_fasta_import.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 124 | `backend/tests/__pycache__/test_full_dataset_import.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 125 | `backend/tests/__pycache__/test_string_import.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 126 | `backend/tests/__pycache__/test_test_import.cpython-314-pytest-9.1.1.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 127 | `backend/tests/conftest.py` | M | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 128 | `backend/tests/test_alphafold_import.py` | M | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 129 | `backend/tests/test_api.py` | M | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 130 | `backend/tests/test_auth.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 131 | `backend/tests/test_cors_config.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 132 | `backend/tests/test_fasta_import.py` | M | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 133 | `backend/tests/test_health_and_rate_limit.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 134 | `backend/tests/test_redis_nonce_store.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 135 | `backend/tests/test_structure_assets.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 136 | `backend/tests/test_validators.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 137 | `backend/tests/test_worker_contract.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 138 | `data/raw/Transcription factors regulating plant stress (1).xlsm` | M | D | Source scientific dataset/workbook. | INCLUDE | Source scientific dataset/workbook. |
| 139 | `data/raw/prototype_63_records.json` | M | D | Data fixture for prototype 63 records. | INCLUDE | Scientific/data fixture. |
| 140 | `data/remediation/CDF3_Q8LFV3_colabfold_input.fasta` | ?? | D | Proposed/derived CDF3 remediation FASTA; not authoritative. | EXCLUDE | Proposed/derived asset; not authoritative; exclude. |
| 141 | `data/remediation/CDF3_Q8LFV3_proposed.fasta` | ?? | D | Proposed/derived CDF3 remediation FASTA; not authoritative. | EXCLUDE | Proposed/derived asset; not authoritative; exclude. |
| 142 | `docs/PHASE_10_48_FINAL_PROJECT_HANDOVER.md` | ?? | C | Current phase report/release record. | INCLUDE | Current phase report; required audit/release record. |
| 143 | `docs/PHASE_10_49_RELEASE_BLOCKER_RESOLUTION.md` | ?? | C | Current phase report/release record. | INCLUDE | Current phase report; required audit/release record. |
| 144 | `docs/PHASE_10_50_STAGING_READINESS_REPORT.md` | ?? | C | Current phase report/release record. | INCLUDE | Current phase report; required audit/release record. |
| 145 | `docs/PHASE_10_51_EXTERNAL_INFRASTRUCTURE_ONBOARDING.md` | ?? | C | Current phase report/release record. | INCLUDE | Current phase report; required audit/release record. |
| 146 | `docs/PHASE_10_52_FINAL_DEADLINE_RECOVERY_REPORT.md` | ?? | C | Current phase report/release record. | INCLUDE | Current phase report; required audit/release record. |
| 147 | `docs/PHASE_10_53_FINAL_RELEASE_OR_PROJECT_CLOSURE.md` | ?? | C | Current phase report/release record. | INCLUDE | Current phase report; required audit/release record. |
| 148 | `docs/phase6_5_backend_cleanup_plan.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 149 | `docs/phase6_5_cleanup_completion_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 150 | `docs/phase6_5_hierarchy_migration_plan.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 151 | `docs/phase6_5_hierarchy_migration_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 152 | `docs/phase6_5_validator_reconciliation_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 153 | `docs/phase7B_frontend_foundation_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 154 | `docs/phase7C_dashboard_tf_catalogue_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 155 | `docs/phase7D_tf_profile_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 156 | `docs/phase7E_sequence_structure_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 157 | `docs/phase7F_interaction_cytoscape_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 158 | `docs/phase7G_deployment_readiness_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 159 | `docs/phase7_frontend_integration_plan.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 160 | `docs/phase8A_deployment_blocker_remediation_plan.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 161 | `docs/phase8B_git_cleanup_proposal.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 162 | `docs/phase8C_git_cleanup_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 163 | `docs/phase8D1_frontend_verification_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 164 | `docs/phase8D_cors_environment_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 165 | `docs/phase8E_deployment_plan.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 166 | `docs/phase8F_predeployment_security_source_audit.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 167 | `docs/phase8G_security_remediation_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 168 | `docs/phase8H1_deployment_readiness_gap_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 169 | `docs/phase8H2_browser_integration_retest_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 170 | `docs/phase8H_deployment_source_isolation_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 171 | `docs/phase8I1_owner_approval_packet.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 172 | `docs/phase8I2_deployment_approval_blocker_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 173 | `docs/phase8J1_deployment_repository_package_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 174 | `docs/phase8J2_final_deployment_package_owner_review.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 175 | `docs/phase8J3_deployment_readiness_gap_resolution_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 176 | `docs/phase8J4_owner_decision_and_verification_setup_plan.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 177 | `docs/phase8J5_frontend_linux_mobile_verification_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 178 | `docs/phase8J6_render_trusted_proxy_security_review.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 179 | `docs/phase9A1_composite_api_runtime_verification.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 180 | `docs/phase9A2_cdf3_biological_identity_audit.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 181 | `docs/phase9A3_cdf3_corrective_action_plan.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 182 | `docs/phase9A_frontend_api_integration_audit.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 183 | `docs/phase9B1_cdf3_remediation_preparation.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 184 | `docs/phase9B2_cdf3_database_remediation_report.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 185 | `docs/phase9C1_1_repository_database_reconciliation.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 186 | `docs/phase9C1_2_controlled_recovery_manifest.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 187 | `docs/phase9C1_cdf3_structure_regeneration_preparation.md` | ?? | C | Historical phase or audit documentation. | OWNER APPROVAL REQUIRED | Historical documentation; inclusion is a repository policy decision. |
| 188 | `frontend/.env.example` | ?? | F | Environment template; keys require owner review before inclusion. | OWNER APPROVAL REQUIRED | Template may expose configuration/secret patterns; owner review required. |
| 189 | `frontend/prototype-reference/index.html` | ?? | H | Standalone prototype/temporary/IDE file; not project source. | EXCLUDE | Prototype/temporary artifact; exclude. |
| 190 | `frontend/src/components/StringNetworkSection.jsx` | ?? | I | Protected frontend source file; explicit owner approval required before any modification or staging. | OWNER APPROVAL REQUIRED | Protected file; do not modify without owner authorization. |
| 191 | `frontend/src/data/stringNetwork.js` | ?? | I | Protected frontend source file; explicit owner approval required before any modification or staging. | OWNER APPROVAL REQUIRED | Protected file; do not modify without owner authorization. |
| 192 | `frontend/src/pages/TranscriptionFactorProfile.jsx` | M | I | Protected frontend source file; explicit owner approval required before any modification or staging. | OWNER APPROVAL REQUIRED | Protected file; do not modify without owner authorization. |
| 193 | `frontend/src/styles/global.css` | M | I | Protected frontend source file; explicit owner approval required before any modification or staging. | OWNER APPROVAL REQUIRED | Protected file; do not modify without owner authorization. |
| 194 | `frontend/tests/string-network-fixtures.js` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 195 | `frontend/tests/string-network-render.test.js` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 196 | `frontend/tests/string-network.test.js` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 197 | `frontend/tests/structure-assets-ui.test.js` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 198 | `frontend/tests/vite-config.test.js` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 199 | `migrations/__pycache__/env.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 200 | `migrations/env.py` | M | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 201 | `migrations/versions/__pycache__/666cbd6082b0_initial_schema.cpython-314.pyc` | D | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 202 | `phytostress.db` | M | E | Local SQLite database or backup; binary data/credentials, regenerable/importable. | EXCLUDE | Local database/backup; not source-controlled; avoid committing. |
| 203 | `phytostress_backup_pre_fasta_import.db` | D | E | Local SQLite database or backup; binary data/credentials, regenerable/importable. | EXCLUDE | Local database/backup; not source-controlled; avoid committing. |
| 204 | `phytostress_backup_pre_test_import.db` | D | E | Local SQLite database or backup; binary data/credentials, regenerable/importable. | EXCLUDE | Local database/backup; not source-controlled; avoid committing. |
| 205 | `reference/PhytoStress_TF_Atlas.html` | M | H | Standalone prototype/temporary/IDE file; not project source. | EXCLUDE | Prototype/temporary artifact; exclude. |
| 206 | `scripts/__init__.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 207 | `scripts/__pycache__/import_data.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 208 | `scripts/__pycache__/import_string.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 209 | `scripts/__pycache__/import_test_data.cpython-314.pyc` | M | G | Python bytecode cache/generated artifact. | EXCLUDE | Generated cache; regenerable; not source. |
| 210 | `scripts/import_alphafold.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 211 | `scripts/import_data.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 212 | `scripts/import_fasta.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 213 | `scripts/import_string.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 214 | `scripts/import_test_data.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 215 | `scripts/importers/__init__.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 216 | `scripts/importers/import_alphafold.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 217 | `scripts/importers/import_data.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 218 | `scripts/importers/import_fasta.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 219 | `scripts/importers/import_string.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 220 | `scripts/importers/import_test_data.py` | ?? | A | Application/tooling source. | INCLUDE | Application/tooling source; no secrets detected. |
| 221 | `scripts/phytostress.db` | D | E | Local SQLite database or backup; binary data/credentials, regenerable/importable. | EXCLUDE | Local database/backup; not source-controlled; avoid committing. |
| 222 | `scripts/validate_alphafold.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 223 | `scripts/validate_data.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 224 | `scripts/validate_fasta.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 225 | `scripts/validate_string.py` | M | A | Import/tooling script. | INCLUDE | Import/tooling script; no secrets detected. |
| 226 | `scripts/validators/__init__.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 227 | `scripts/validators/validate_alphafold.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 228 | `scripts/validators/validate_data.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 229 | `scripts/validators/validate_fasta.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 230 | `scripts/validators/validate_string.py` | ?? | B | Automated test/validation coverage. | INCLUDE | Automated test/validation coverage; supports regression evidence. |
| 231 | `worker/package.json` | ?? | A | Worker/gateway application source. | INCLUDE | Worker/gateway application source; no secrets detected. |
| 232 | `worker/src/canonical.js` | ?? | A | Worker/gateway application source. | INCLUDE | Worker/gateway application source; no secrets detected. |
| 233 | `worker/src/index.js` | ?? | A | Worker/gateway application source. | INCLUDE | Worker/gateway application source; no secrets detected. |
| 234 | `worker/test/worker.test.js` | ?? | A | Worker/gateway application source. | INCLUDE | Worker/gateway application source; no secrets detected. |

## Category counts

- A: 87
- B: 21
- C: 47
- D: 6
- E: 4
- F: 4
- G: 58
- H: 3
- I: 4

## Decisions and exclusions

- The six current phase reports (10.48–10.53) are recommended for inclusion as the audit/release record.
- Historical phase/audit documents require owner approval before inclusion.
- Proposed CDF3 FASTA files are excluded as non-authoritative/derived; the authoritative CDF3 FASTA is included.
- Local SQLite databases/backups, environment/secret material, Python bytecode caches, and prototypes are excluded.
- Protected frontend files require explicit owner approval before staging/modification.
- Environment templates require owner review before inclusion.

## Safe selective staging/commit sequence (not executed)

1. Stage backend application/security implementation only (backend/app new routers/schemas/services, backend/api legacy integration, requirements, migrations/env.py).
2. Inspect `git diff --cached --check` and staged path list; commit backend implementation with a descriptive message.
3. Stage backend tests, frontend tests, worker source/tests, and scripts/importers; inspect; commit tooling/tests.
4. Stage the six current phase reports and README/.gitignore/.python-version; inspect; commit documentation/tooling.
5. Leave scientific data, local databases/backups, environment/secret files, caches, prototypes, protected files, and historical docs uncommitted unless owner approval is given.
6. Run focused validation before any push; do not push without explicit owner approval.

