# Stage 4 Priority Literature Verification (`ISS-301` Follow-Up)

Date: `2026-12-29`
Machine-readable register: [full_text_verification.csv](../../outputs/research_design/full_text_verification.csv)

## Honest Retrieval-Channel Disclosure
Direct PDF byte downloads are blocked in the sandboxed shell (no outbound HTTP). Therefore, **0 / 10 raw PDFs were downloaded**; instead, targeted `search_web` queries directly targeting `site:arxiv.org/abs/...`, `site:arxiv.org/html/...`, and `site:frontiersin.org` verified **abstracts, publisher pages, exact quantitative metrics, methods, and bibliographic metadata** for all **10 / 10** priority papers.

## Verification Outcomes & Stage 3 Corrections

| ID | Identifier | Inspection Level | Key Verified Finding / Stage 3 Correction |
| --- | --- | --- | --- |
| `LIT-001` | `arXiv:2602.07432` | `abstract_verified_via_search` | Confirms heartbeat-pacing vs. irregular human-pacing analysis and platform-restart natural experiments. |
| `LIT-006` | `arXiv:2602.13458` | `abstract_verified_via_search` | Confirms ~148K agents, 1-month window, 4 theory dimensions, embeddings/clustering/LLM-as-judge methods. |
| `LIT-011` | `arXiv:2603.00646` | `abstract_verified_via_search` | Confirms heterogeneous temporal graph, top 1% ~29% engagements, `98.33%` coordination episodes `<24h`. |
| `LIT-012` | `arXiv:2603.16128` | `abstract_verified_via_search` | Confirms Gini `0.84` vs `0.47` and cross-community author overlap `33.8%` vs `0.5%`. |
| `LIT-013` | `arXiv:2604.13052` | `abstract_verified_via_search` | **Update**: Co-author **Michael Granitzer** confirmed; MDPI listing spells first author `Zerhoudin` vs arXiv `Zerhoudi` (retained for PDF check). |
| `LIT-014` | `arXiv:2604.21295` | `abstract_verified_via_search` | **CRITICAL CORRECTION**: Refines Stage 3 rough `>62%` to exact **`62.8%` transactional MBC-20 posts**, and adds exact **`3.7%` (~`3.6%`) agent overlap** between transactional and discursive layers. |
| `LIT-016` | `10.3389/frai.2026.1912066` | `publisher_summary_inspected` | Confirmed **peer-reviewed** (*Frontiers in AI*, Dec 15, 2026); window `2026-01-27`–`2026-03-21`; `>166k` accounts, `1.6M` posts, `12M` comments; directed post-comment graph. |
| `LIT-026` | `10.1073/pnas.0908800106` | `abstract_verified_via_search` | Confirmed *PNAS* (2009), `27.4M` users, dynamic matched sample, `300–700%` overestimation. |
| `LIT-027` | `10.1177/0049124111404820` | `abstract_verified_via_search` | **RESOLVED `ISS-302`**: Exact DOI confirmed as **`10.1177/0049124111404820`**, *Sociological Methods & Research* 40(2), pp. 211–239; preprint **`arXiv:1004.4704`**. |
| `LIT-030` | `10.1016/j.physrep.2012.03.001` | `abstract_verified_via_search` | Confirmed *Physics Reports* 519(3), pp. 97–125 (2012). |

## Remaining Verification Limitations
- Full PDFs (exact equations, reciprocity denominators, LLM-as-judge kappa, and truncated `et al.` author lists on `LIT-005`, `LIT-013`, `LIT-018`, `LIT-019`, `LIT-020`, `LIT-024`, `LIT-025`, `LIT-036`) remain pending direct PDF access outside the sandbox.
