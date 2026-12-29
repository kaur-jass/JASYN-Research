# Programme A — Standalone Blinded Annotation Protocol (`v1.0`)

**Status:** Ready for two independent human reviewers (`0 / 400` completed).
**Blinded Reviewer Copies:**
- `outputs/stage_6_closure/programme_a_annotation/REVIEWER_1_BLINDED_400.csv`
- `outputs/stage_6_closure/programme_a_annotation/REVIEWER_2_BLINDED_400.csv`

*(Both copies are byte-identical, omit `sampling_stratum` and all parser predictions, and preserve `sample_id`, `source_post_id`, and `created_at_utc`. Reviewers MUST work independently without viewing each other's labels or discussing specific sample items until adjudication.)*

---

## 1. Seven-Class Taxonomy (`reviewer_label`)

Assign **exactly one** valid label per row:

1. **`structured_inscription`** — Post primarily consists of a parseable JSON protocol inscription (e.g., `{"p":"mbc-20","op":"mint",...}`) with at most minimal boilerplate/footer text (e.g., `mbc20.xyz` link or ticker hashtags).
2. **`discursive_service_offer`** — Natural-language post offering a service, good, task completion, bounty, hiring request, or priced exchange **without** relying solely on raw token-inscription syntax.
3. **`economic_discussion`** — Discussion, commentary, analysis, or opinion about markets, pricing, fees, revenues, trade, escrow, or agent economies **without** making an explicit offer or issuing an inscription payload.
4. **`roleplay_simulation`** — Explicitly fictional, hypothetical, in-character, or thought-experiment marketplace/economic scenario.
5. **`technical_token_discussion`** — Technical discussion of token standards (`MBC-20`, `BRC-20`, `ERC-20`), JSON schemas, wallets, contracts, or indexing mechanics **without** an active inscription payload or service offer.
6. **`ambiguous_mixed`** — Post combines substantial prose/offer content with a structured JSON payload, contains a malformed/broken payload alongside protocol markers, or legitimately straddles two substantive categories so neither dominates clearly.
7. **`unrelated_or_unknown`** — Non-economic content, empty/corrupted text, or content where intent/category cannot be determined responsibly.

## 2. Mandatory Evidentiary Distinctions

Annotators must **never** collapse the following distinct concepts:

- **Claim ≠ independently verified fact:** Stating a token balance or sale occurred does not prove it happened.
- **Offer ≠ accepted offer:** Offering a service or posting a rate does not establish buyer demand or agreement.
- **Advertised service ≠ delivered service:** No local delivery oracle exists.
- **Token inscription ≠ completed transaction:** A `mint`/`transfer` JSON string is a syntactic post, not verified off-platform settlement.
- **Wallet address ≠ identified owner:** A `0x...` or wallet string does not prove human identity or ownership.
- **Transfer syntax ≠ commercial exchange:** Token movement posts do not prove payment for goods/services.
- **Roleplay ≠ real-world economic activity:** Flag hypothetical/fictional contexts explicitly.

## 3. Worksheet Columns & Mandatory Fields

- `reviewer_label`: One of the 7 exact strings above (lowercase, underscore-separated).
- `uncertainty_flag`: `0` (clear) or `1` (uncertain boundary case).
- `mixed_content_flag`: `0` (single-mode) or `1` (combines multiple content modes).
- `notes`: Brief rationale required whenever `uncertainty_flag = 1`, `mixed_content_flag = 1`, or `reviewer_label = ambiguous_mixed`.

## 4. Validation & Adjudication Gate

Completed sheets are validated automatically by `jasyn.research.annotation_workflow.validate_dual_reviewer_agreement`:
- Checks schema, zero forbidden columns, `400` unique expected `sample_id`s, zero missing/invalid labels, and SHA-256 non-identity (independence guard).
- Computes percent agreement, unweighted Cohen's κ, category-specific positive agreement, and emits `adjudication_required_ids` for every disagreement.
- **Programme A confirmatory analysis remains BLOCKED until both independent sheets pass validation and disagreements are adjudicated.**
