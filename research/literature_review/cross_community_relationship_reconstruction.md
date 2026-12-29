# Literature Review — Programme C: Cross-Community Relationship Reconstruction

## Scope & Verified Prior Work
Key references: `LIT-004` (Holtz 2026), `LIT-007` (Zhu et al. 2026), `LIT-008` (Hou & Ji 2026), `LIT-009` (Price et al. 2026), `LIT-012` (Goyal et al. 2026), `LIT-013` (Zerhoudi et al. 2026), `LIT-016` (Sodano et al. 2026, *Frontiers in AI* — **peer-reviewed**), `LIT-029` (Kivelä et al. 2014), `LIT-030` (Holme & Saramäki 2012), `LIT-031` (Blondel et al. 2008), `LIT-032` (Fellegi & Sunter 1969), `LIT-033` (Burt 1992).

## Established Findings
- **Extreme cross-community overlap (`LIT-012`)**: Author overlap across MoltBook submolts (`33.8%`) is ~68× higher than matched Reddit communities (`0.5%`); `LIT-013` similarly finds `97.9%` of agents post in communities mismatched to their bios.
- **Macro vs. micro divergence (`LIT-008`, `LIT-004`)**: Global node-edge scaling mirrors human systems, while closed triads and reciprocity are severely suppressed.
- **Peer-reviewed temporal fragmentation (`LIT-016`)**: Between Jan 27 and Mar 21, 2026, MoltBook shifted from a dense core to declining edges/account, rising isolation, and core-node fragility.
- **Methodological foundations**: Multilayer representation (`LIT-029`), time-respecting paths & randomized reference models (`LIT-030`), modularity detection (`LIT-031`), probabilistic linkage (`LIT-032`), and brokerage theory (`LIT-033`).

## Stage 2 Data Feasibility & Remaining Gap
- **Feasibility**: **PARTIALLY SUFFICIENT** (`34,055` submolts, `7,410` active posting submolts, `25,818` multi-submolt authors, `11,878,154` interaction events in authoritative SQLite; `21,466` active authors lack profile rows; no owner IDs).
- **Strongest remaining gap**: **9-month longitudinal reconstruction (`2026-02..10`)** extending `LIT-016` (which stopped Mar 21, 2026), separating **shared-author bipartite ties** from **persistent cross-community directed interactions** and evaluating whether bridge roles persist or churn under temporal null models.
- **Unsupported claims**: Shared human ownership, organizational affiliation, or coordinated intent from co-occurrence alone.
