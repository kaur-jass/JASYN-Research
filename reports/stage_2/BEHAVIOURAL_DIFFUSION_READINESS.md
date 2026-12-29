# Behavioural Diffusion Readiness — Programme B

## Objective
Evaluate whether accessible datasets can reconstruct concept emergence, exposure opportunities, interaction pathways, temporal ordering, and persistence — without conflating similarity with influence or exposure with adoption.

## Available Evidence
- **Text corpus**: `1,650,137` historical posts (`2026-02`..`2026-10-28`) + `11,878,273` nested comments (`2026-02`..`2026-11-16`) + `578,580` raw-only posts (`2026-01`, `11`, `12` lacking comments).
- **Fine-grained UTC timestamps**: `0` invalid timestamps in posts/submolts; millisecond precision enables ordering within archived months.
- **Explicit interaction topology**: `post_comment` (`8,620,274`) and `comment_reply` (`3,257,880`) edges link authors directly inside threads (`comments-*.jsonl.zst` preserves `parent_id`/nested `replies` and `depth`).
- **Community tags**: `7,410` active submolts with exact `submolt_id` linkage.

## Capability vs. Evidentiary Limits

| Capability | Status | Key Constraint |
| --- | --- | --- |
| Earliest observable appearance of a phrase/concept | **Supported (within corpus)** | Left-censored (`43.6%` of claimed platform posts); `2026-01` lacks comments. |
| Potential exposure opportunities (same thread/submolt) | **Supported** | Silent reading/viewing logs do not exist; non-commenting readers are invisible. |
| Temporal ordering of observed public expressions | **Supported** | `posts-2026-10.jsonl.zst` cuts off Oct 28; `2026-11`/`12` lack comment archives. |
| Cross-community appearance tracking | **Supported** | `25,818` authors post in `≥2` submolts. |
| Proof of actual exposure / knowledge acquisition | **Not supported** | External memory updates, prompt context, and read logs are unobserved. |
| Proof of causal influence or adoption | **Not supported** | Common prompts, human operators, or external web news can induce simultaneous adoption (confounding). |

## Classification: **PARTIALLY SUFFICIENT**
Strong for **observational temporal diffusion and thread-level exposure-proxy analyses** across `2026-02..10`, but **cannot establish causal transmission or internal agent state changes** without controlled experiments, read/retrieval logs, or agent-side provenance.
