# Project Structure

```text
C:\Desktop\Jasyn2\
├── data/                                   # EXISTING historical corpus (179 files, read-only)
│   ├── history/
│   │   ├── comments/                       # 9 monthly .jsonl.zst archives (2026-02..2026-10)
│   │   ├── manifest/                       # 9 monthly JSON manifests
│   │   └── posts/                          # 9 monthly .jsonl.zst archives (2026-02..2026-10)
│   ├── processed/                          # 16 subdirectories of historical derived outputs
│   └── raw/                                # 7 raw crawl/snapshot source files
├── src/
│   └── jasyn/
│       ├── __init__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── data_protection.py
│       │   ├── exceptions.py
│       │   ├── execution_context.py
│       │   ├── logging.py
│       │   ├── paths.py
│       │   └── provenance.py
│       ├── configuration/
│       │   ├── __init__.py
│       │   ├── settings.py
│       │   └── validation.py
│       └── storage/
│           ├── __init__.py
│           ├── dataset_registry.py
│           ├── file_readers.py
│           └── sqlite.py
│       └── data_quality/                   # Stage 2 reusable audit package
│           ├── __init__.py
│           ├── archive_inventory.py
│           ├── audit_metrics.py
│           ├── dataset_completeness.py
│           ├── duplicate_detection.py
│           ├── entity_linkage_readiness.py
│           ├── interaction_coverage.py
│           ├── referential_integrity.py
│           ├── research_sufficiency.py
│           ├── schema_drift.py
│           └── temporal_coverage.py
│       └── literature_review/              # Stage 3 reusable review & integrity package
│           ├── __init__.py
│           ├── database.py
│           ├── deduplication.py
│           ├── identifiers.py
│           ├── integrity.py
│           └── records.py
│       └── research_design/                # Stage 4 design, hypothesis & invariant package
│           ├── __init__.py
│           ├── hypotheses.py
│           ├── invariants.py
│           ├── plans.py
│           └── variables.py
│       ├── ingestion/                      # Stage 5 canonical posts & SQLite interaction loaders
│       ├── parsing/                        # Stage 5 deterministic MBC-20 parser (7 classes)
│       ├── null_models/                    # Stage 5 NM-01..NM-07 implementations
│       ├── robustness/                     # Stage 5 shared F burst/dup/spam/concentration
│       ├── validation/                     # Stage 5 fresh blinded 400-post sampler
│       └── pipeline.py                     # Stage 5 reusable pipeline orchestrator
├── .venv/                                  # Dedicated Stage 2 venv (ignored via .gitignore)
├── research/                               # Study protocols, hypotheses & findings
│   ├── README.md
│   ├── data_audit/README.md
│   ├── literature_review/                  # Stage 3 protocol, 9 reviews, synthesis & prioritisation
│   ├── research_design/                    # Stage 4–5 operational defs, SAPs, specs & validation
│   ├── preregistration/                    # 3 DRAFT preregistrations (NOT YET LOCKED, SHA-verified)
│   ├── agent_economies/README.md
│   ├── behavioural_diffusion/README.md
│   ├── cross_community_relationships/README.md
│   └── supporting_investigations/README.md
├── outputs/                                # Writable derived outputs root (separate from data/)
│   ├── README.md
│   ├── data_audit/                         # Stage 2 machine-readable audit JSONs & checkpoints
│   ├── literature_review/                  # SQLite corpus, CSV/JSON exports, search/screening logs
│   ├── research_design/                    # Variable dict, hypothesis register, sampling/null JSONs
│   ├── canonical_data/                     # Stage 5 canonical schema, slice, mapping & reconcile
│   ├── parser/                             # Stage 5 parser version, validation & format variants
│   ├── null_models/                        # Stage 5 null-model manifest & synthetic checks
│   ├── robustness/                         # Stage 5 robustness validation report
│   ├── validation/                         # Stage 5 fresh blinded sample & blank template
│   ├── logs/                               # Structured execution JSONL logs
│   └── provenance/                         # Append-only Stage 2–5 provenance registries
├── tests/                                  # Safe synthetic unit tests (83 tests)
│   ├── __init__.py
│   ├── test_configuration.py
│   ├── test_data_protection.py
│   ├── test_dataset_registry.py
│   ├── test_execution_context.py
│   ├── test_file_readers.py
│   ├── test_logging.py
│   ├── test_package_imports.py
│   ├── test_paths.py
│   ├── test_provenance.py
│   └── test_sqlite_readonly.py
├── docs/                                   # Engineering, governance & roadmap docs
├── reports/
│   ├── project_discovery/
│   │   ├── PROJECT_INVENTORY.md
│   │   └── PROJECT_FILE_INVENTORY.csv
│   ├── architecture/
│   │   ├── ARCHITECTURE_DESIGN.md
│   │   ├── MODULE_RESPONSIBILITY_MATRIX.md
│   │   └── ENGINEERING_DECISIONS.md
│   └── stage_1/
│       ├── STAGE_1_COMPLETION_REPORT.md
│       ├── IMPLEMENTATION_SUMMARY.md
│       ├── TEST_RESULTS.md
│       ├── DATA_PROTECTION_VERIFICATION.md
│       ├── DEPENDENCY_AUDIT.md
│       └── UNRESOLVED_ISSUES.md
├── pyproject.toml
├── README.md
└── tree.txt                                # EXISTING initial directory snapshot
```

Historical source files under `data/` and `tree.txt` were not renamed, moved, or
modified during Stage 1.
