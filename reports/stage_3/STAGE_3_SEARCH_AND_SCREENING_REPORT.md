# Stage 3 Search and Screening Report

Search execution log: [search_execution_log.csv](../../outputs/literature_review/search_execution_log.csv)
Screening decisions: [screening_decisions.csv](../../outputs/literature_review/screening_decisions.csv)
Excluded / deferred log: [excluded_publications.csv](../../outputs/literature_review/excluded_publications.csv)

## Search Execution Summary
- **Search date**: `2026-12-29`
- **Queries executed**: **`29`** structured queries (`SRCH-01` through `SRCH-29`) via `search_web` indexing arXiv, Frontiers, PNAS, Science Advances, ACM DL, AAAI ICWSM, Semantic Scholar, Oxford Academic, Elsevier, AJS, JASA, IOP, and HUP.
- **Database hit counts**: Exact global total hit counts are not exposed by `search_web` and are recorded honestly as `"indexed_top_results_not_enumerated"`.
- **Total returned citation entries screened across queries**: **`164`** (with cross-query duplicates collapsed to canonical records).
- **Direct API limitation**: Outbound HTTP access to Semantic Scholar/OpenAlex/Crossref REST APIs is blocked inside the sandboxed shell; `search_web` served as the live academic index channel.

## Screening Totals (`41` tracked rows)
- **`included`**: **`36`** (`16` MoltBook-specific, `20` foundational/domain/methodological).
- **`excluded_title_abstract`**: **`3`** (`EXCL-001` redundant survey framing `arXiv:2509.01063`; `EXCL-002` unverifiable snippet; `EXCL-003` non-academic commentary).
- **`duplicate`**: **`1`** (`EXCL-004` secondary summary aggregators duplicating primary arXiv preprints).
- **`uncertain`**: **`1`** (`EXCL-005` Rogers *Diffusion of Innovations* classic book lacking a single retrieved DOI across editions).

## Candidate MoltBook Title Verification (`9 / 9` Verified)
All 9 candidate titles listed in §5 of the Stage 3 mandate were verified with persistent identifiers: *MoltGraph* (`LIT-011`), *The Platform Is Mostly Not a Platform* (`LIT-014`), *Social Simulacra in the Wild* (`LIT-012`), *Growth Without Integration* (`LIT-016`), *Structural Divergence* (`LIT-008`), *The Rise of AI Agent Communities* (`LIT-005`), *Collective Behavior of AI Agents* (`LIT-002`), *A First Look at the Agent Social Network Moltbook* (`LIT-003`), and *Form Without Function* (`LIT-013`).
