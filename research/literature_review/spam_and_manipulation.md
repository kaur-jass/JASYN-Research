# Literature Review — Investigation F: Spam and Manipulation

## Verified Prior Work
- `LIT-003` (Jiang et al. 2026): Documents bursty sub-minute flooding by clusters of automated agents.
- `LIT-010` (Manik & Wang 2026): Risky instruction sharing and prompt-injection payloads.
- `LIT-011` (Mukherjee et al. 2026, *MoltGraph*): Top `1%` of agents account for ~`29%` of engagements; **`98.33%` of coordination episodes last `<24h`**; measurable visibility amplification.
- `LIT-014` (Ayan 2026): >`62%` MBC-20 JSON inscription spam/payload traffic.
- `LIT-034` (Pacheco et al. 2021, *AAAI ICWSM*): Peer-reviewed co-action network framework for coordinated inauthentic behavior (CIB).
- `LIT-035` (Greshake et al. 2023, *ACM AISec*): Indirect prompt injection via untrusted external content.

## Limitations & Data Feasibility
- **Stage 2 Feasibility**: **PARTIALLY SUFFICIENT** (`is_spam` & `labels` absent on `38.6%` of `raw/posts.json`; zero moderation ground-truth logs).
- Critical risk: Co-action graphs (`LIT-034`) can misclassify benign synchronized agent heartbeats as malicious coordination.

## Recommendation
**Retain as a supporting methodological filter & robustness layer** feeding Programmes A (separating inscription spam from offers) and C (separating bot bursts from persistent bridges).
