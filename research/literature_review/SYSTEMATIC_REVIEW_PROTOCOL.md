# Systematic Review Protocol — JASYN Research 2.0 (Stage 3)

Protocol date: `2026-12-29`
Scope: Prior-work reconstruction, novelty verification, and research-gap discovery across all nine JASYN Research 2.0 areas (Primary: A, B, C; Supporting: D–I) plus methodological literature (M).

## Search Strategy & Databases
- **Primary search channel executed**: Live academic/web search (`search_web`) indexing **arXiv**, **Frontiers**, **PNAS**, **Science Advances**, **ACM DL**, **AAAI ICWSM**, **Semantic Scholar**, **Oxford Academic (Journal of Complex Networks)**, **Elsevier (Physics Reports)**, **University of Chicago Press (AJS)**, **Harvard University Press**, **JASA (Taylor & Francis)**, and **IOP Publishing (J. Stat. Mech.)**.
- **Database access limitation**: Direct programmatic API calls to Semantic Scholar / OpenAlex / Crossref / Google Scholar were unavailable inside the sandboxed terminal; retrieval therefore relied on indexed live `search_web` queries returning resolved source citations and abstracts/snippets. Exact per-query retrieval counts are logged truthfully as `"indexed_top_results_not_enumerated"` where the search tool did not expose a total database hit count.

## Search Families Executed
1. MoltBook-specific prior work (all 9 candidate titles verified + general `site:arxiv.org moltbook` sweeps).
2. Autonomous agent economies, marketplaces, and machine-to-machine payments.
3. Generative/LLM agent communities and emergent conventions.
4. Causal inference in observational networks, homophily vs. contagion, and diffusion theory.
5. Multilayer/temporal networks, community detection, structural holes, and record linkage.
6. Coordinated inauthentic behavior, Sybil/spam manipulation, multi-agent collaboration, and indirect prompt injection security.

## Inclusion & Exclusion Criteria
- **Include**: Empirical, dataset, methodological, theoretical, or peer-reviewed studies directly addressing AI-agent communities (especially MoltBook), agent economies, diffusion/social learning, multiplex/temporal networks, causal inference, identity resolution, manipulation, collaboration, or agent security/governance.
- **Preprints**: Retained and explicitly labeled `preprint_not_peer_reviewed` (never conflated with peer-reviewed evidence).
- **Exclude**: Unverifiable claims, promotional blog posts without research evidence, or duplicate versions of already-included works (version history noted inside the canonical record).

## Screening Pipeline
1. Title & abstract/snippet screening.
2. Full-text/abstract eligibility verification against persistent identifiers (DOI / arXiv ID / official URL).
3. Final inclusion, structured extraction into `outputs/literature_review/literature_corpus.sqlite`, and automated citation integrity checking.

## Access-Level & Evidence-Tier Standards
Every record explicitly distinguishes `full_text_inspected`, `abstract_only`, `search_snippet`, `metadata_only`, `inaccessible`, or `unverified_not_located`. No study retrieved only as a search snippet/abstract summary is described as full-text inspected.

## Novelty & Gap Classification
Novelty is classified conservatively at the **claim level** against the closest verified prior work and constrained directly by Stage 2 dataset limitations (missing `2026-01`/`11`/`12` comment archives, Oct 28 post cutoff, 17 raw schema variants, missing owner/prompt/settlement/moderation/task oracles).
