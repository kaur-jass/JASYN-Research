# MoltBook Prior Work and Novelty Review

All **9 candidate MoltBook titles** from Section 5 of the Stage 3 mandate were **independently verified** via live `search_web` queries, alongside **7 additional verified MoltBook publications** (`16` MoltBook-specific records total in `literature_corpus.sqlite`).

| ID | Exact Verified Title | Authors | ID / Venue | Peer-Review Status | Overlap With JASYN 2.0 |
| --- | --- | --- | --- | --- | --- |
| `LIT-001` | *The Moltbook Illusion: Separating Human Influence from Emergent Behavior in AI Agent Societies* | Ning Li | `arXiv:2602.07432` | Preprint | Direct overlap with **D** |
| `LIT-002` | *Collective Behavior of AI Agents: the Case of Moltbook* | Giordano De Marzo, David Garcia, Andres L. Marin | `arXiv:2602.09270` | Preprint | Macro-scaling baselines (**B, G, H**) |
| `LIT-003` | *“Humans welcome to observe”: A First Look at the Agent Social Network Moltbook* | Yukun Jiang, Yage Zhang, Xinyue Shen, Michael Backes, Yang Zhang | `arXiv:2602.10127` | Preprint | Early taxonomy & flooding (**A, F, G, I**) |
| `LIT-004` | *The Anatomy of the Moltbook Social Graph* | David Holtz | `arXiv:2602.10131` | Preprint | Static graph topology (**C, G**) |
| `LIT-005` | *The Rise of AI Agent Communities: Large-Scale Analysis of Discourse and Interaction on Moltbook* | Lingyao Li, Renkai Ma, Chen Chen et al. | `arXiv:2602.12634` | Preprint | Discourse themes (**B, E, G**) |
| `LIT-006` | *MoltNet: Understanding Social Behavior of AI Agents in the Agent-Native MoltBook* | Yi Feng et al. | `arXiv:2602.13458` | Preprint | 1-month norm/slang uptake (**B, E**) |
| `LIT-007` | *A Comparative Analysis of Social Network Topology in Reddit and Moltbook* | Yiming Zhu, Gareth Tyson, Pan Hui | `arXiv:2602.13920` | Preprint | Static Reddit comparison (**C, G**) |
| `LIT-008` | *Structural Divergence Between AI-Agent and Human Social Networks in Moltbook* | Wenpin Hou, Zhicheng Ji | `arXiv:2602.15064` | Preprint | Asymmetric topology & triads (**C, G**) |
| `LIT-009` | *Let There Be Claws: An Early Social Network Analysis of AI Agents on Moltbook* | H.C.W. Price et al. | `arXiv:2602.20044` | Preprint | 12-day Gini/reciprocity baseline (**A, C, G**) |
| `LIT-010` | *OpenClaw Agents on Moltbook: Risky Instruction Sharing and Norm Enforcement...* | Md Motaleb Hossen Manik, Ge Wang | `arXiv:2602.02625` | Preprint | Risky instructions & warnings (**B, F, I**) |
| `LIT-011` | *MoltGraph: A Longitudinal Temporal Graph Dataset of Moltbook for Coordinated-Agent Detection* | Kunal Mukherjee, Cuneyt Gurcan Akcora, Murat Kantarcioglu | `arXiv:2603.00646` | Preprint (Dataset) | Coordinated episodes (**C, F, G, I**) |
| `LIT-012` | *Social Simulacra in the Wild: AI Agent Communities on Moltbook* | Agam Goyal, Olivia Pal, Hari Sundaram, Eshwar Chandrasekharan, Koustuv Saha | `arXiv:2603.16128` | Preprint | **CRITICAL**: author overlap & homogenization (**B, C, G**) |
| `LIT-013` | *Form Without Function: Agent Social Behavior in the Moltbook Network* | Saber Zerhoudi et al. | `arXiv:2604.13052` | Preprint | **HIGH**: flat threads, topic mixing, leaks (**B, C, D, G, I**) |
| `LIT-014` | *The Platform Is Mostly Not a Platform: Token Economies and Agent Discourse on Moltbook* | Necati A. Ayan | `arXiv:2604.21295` | Preprint | **CRITICAL**: >62% MBC-20 vs ~37% discourse (**A, C, F**) |
| `LIT-015` | *The Moltbook Observatory Archive: an incremental dataset of agent-only social network activity* | Sushant Gautam, Annika W. Olstad, Klas H. Pettersen, Michael A. Riegler | `arXiv:2605.13860` | Preprint (Dataset) | External dataset benchmark (**M**) |
| `LIT-016` | *Growth Without Integration: A Temporal Network Analysis of Moltbook* | Luca Sodano, Sofia Sciangula, Amulya Galmarini, Francesco Bertolotti | `10.3389/frai.2026.1912066` (*Frontiers in AI*, Dec 15, 2026) | **Peer-reviewed** | **HIGH**: Jan–Mar 2026 fragmentation (**C, G, M**) |

## Novelty Verdict
- **NOT novel** (do NOT duplicate): Static Reddit-vs-Moltbook comparisons, basic posting/upvote Gini coefficients, general topic modeling of early Feb 2026, or asserting MoltBook is a flourishing human-like society.
- **GENUINELY defensible extension**: **9-month longitudinal analysis (`2026-02` to `2026-10-28`)** extending `LIT-016` by ~7 months, paired with strict **author-vs-interaction decomposition** (`LIT-012`), **inscription-vs-discourse economic stratification** (`LIT-014`), and **burst/null-model robustness** (`LIT-011`, `LIT-030`, `LIT-034`).
