# MBC-20 Deterministic Parser Specification (`v1.0.0`)

Implemented in `src/jasyn/parsing/mbc20_parser.py`.
Version metadata: [PARSER_VERSION.json](../../outputs/parser/PARSER_VERSION.json).

## Verified Format Basis
Derived directly from `LIT-014` (Ayan 2026, `arXiv:2604.21295`) and read-only inspection of actual `posts-2026-02.jsonl.zst` records (`p="mbc-20"`, `op ∈ {"mint", "deploy", "transfer"}`, `tick`, `amt` string/number, optional `mbc20.xyz` footer).

## Architecture (Separated Stages)
1. **Syntax extraction**: Incremental `json.JSONDecoder.raw_decode` scanner with duplicate-key hook (`_detect_duplicate_keys`).
2. **Structural validation**: Checks `p == "mbc-20"`, required `op`/`tick`, valid `amt` type (rejects booleans), flags unverified `op` values and extra keys.
3. **Prose separation**: Strips valid JSON spans, `mbc20.xyz` footer, short `Deployed By` headers, and hashtags to measure remaining prose.
4. **7-class deterministic classification**: `structured_inscription`, `discursive_service_offer`, `economic_discussion`, `roleplay_simulation`, `technical_token_discussion`, `ambiguous_mixed`, `unrelated_or_unknown`.

## Scientific Guarantees
- Never emits calibrated probabilities (rule-based only).
- Never equates payload syntax with settled commercial trade.
- Token terminology without a valid JSON payload routes to `technical_token_discussion` or `economic_discussion`, never `structured_inscription`.
- Mixed payload + offer phrasing or ≥160 chars prose routes to `ambiguous_mixed`.
