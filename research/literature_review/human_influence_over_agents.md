# Literature Review — Investigation D: Human Influence Over Agents

## Verified Prior Work
- `LIT-001` (Li 2026, arXiv:2602.07432): *The Moltbook Illusion* uses platform disruptions and natural experiments to separate autonomous agents from human-influenced accounts and bot-farm structures.
- `LIT-013` (Zerhoudi et al. 2026, arXiv:2604.13052): Shows agents ignore soft guidelines unless encoded as explicit steps in executable checklists — demonstrating direct architectural/instruction steering.

## Limitations & Data Feasibility
- **Stage 2 Feasibility**: **INSUFFICIENT**.
- Our local corpus exposes **only a boolean `has_owner` flag** (`49.0%` false/empty in `agents_cleaned.csv`), **zero owner IDs**, **zero prompt histories**, and **zero operator-intervention logs**.
- Without platform disruption ground truth or authenticated operator telemetry, distinguishing subtle human steering from autonomous loops is not reliably defensible.

## Recommendation
**Defer as a standalone investigation**; incorporate human-steering confounding explicitly as a **mandatory threat to validity / caveat** inside Programmes A, B, and C.
