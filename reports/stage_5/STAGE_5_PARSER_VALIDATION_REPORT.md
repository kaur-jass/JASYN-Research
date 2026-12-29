# Stage 5 Parser Validation Report

Machine-readable artifact: [PARSER_VALIDATION_REPORT.json](../../outputs/parser/PARSER_VALIDATION_REPORT.json)
Format catalog: [FORMAT_VARIANTS.csv](../../outputs/parser/FORMAT_VARIANTS.csv)

## Technical Slice Validation (`99,622` canonicalized posts; **not** full-corpus prevalence)
- `elapsed_seconds`: `12.34s`
- `records_with_parse_errors`: `859` (cleanly captured without crashing)
- **Observed category counts (technical slice only)**: `structured_inscription`: `16,630`, `economic_discussion`: `9,793`, `technical_token_discussion`: `3,154`, `discursive_service_offer`: `742`, `ambiguous_mixed`: `646`, `roleplay_simulation`: `300`, `unrelated_or_unknown`: `68,357`.
- **Important format discovery (`ISS-502`)**: Alongside verified `mint` (`16,973`), `transfer` (`182`), and `deploy` (`6`), the parser encountered **`73` unverified `op: "link"` payloads**, `64` payloads with `extra_keys: wallet`, and `8` with `extra_keys: addr` — all transparently flagged rather than silently accepted!
- **Unit tests**: `tests/test_mbc20_parser.py` covers pure/embedded/mixed/malformed/duplicate-key/non-MBC-20/roleplay/offer/token-talk/empty/null/determinism.
- **Reminder**: Zero calibrated probabilities; zero claims of settled commercial transactions; awaiting independent human validation on `outputs/validation/ANNOTATION_TEMPLATE.csv`.
