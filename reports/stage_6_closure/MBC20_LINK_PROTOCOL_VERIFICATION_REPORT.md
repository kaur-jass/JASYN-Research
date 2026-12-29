# MBC-20 `op:"link"` Protocol Verification Report (`ISS-502`)

**Criterion C24 Status:** **`BLOCKED` (direct official `mbc20.xyz/skill.md` specification could not be retrieved inside the offline sandbox).**
**Criterion C25 Status:** **`PASS` (`mbc20_parser.py` `v1.0.0` preserved unchanged).**

## 1. Authoritative Lookup Attempt

- Searched web sources for `mbc20.xyz/skill.md`, `mbc20.xyz/docs`, and GitHub repositories referencing `"mbc-20"`, `"op"`, `"link"`, `"addr"`, and `"wallet"`.
- **Direct official documentation access:** **UNAVAILABLE** (no direct HTTP retrieval of `https://mbc20.xyz/skill.md` inside offline sandbox; GitHub search returned no matching specification repository).
- **Secondary evidence observed (explicitly NOT treated as authoritative spec verification):**
  - Search summaries referencing arXiv papers (e.g., `arXiv:2604.21295` / `LIT-014`) describe `op: "link"` with `"addr"` as a fourth MBC-20 operation declaring an association between a MoltBook account and an external EVM/Base wallet address.
  - Public `moltbook.com` post summaries show community usage of `"wallet"` as well as `"addr"`.

## 2. Observed Historical Payloads (`1,650,137` Archived Posts)

| Key Signature | Count | Share |
| --- | ---: | ---: |
| `op,p,wallet` | `4,308` | `55.79%` |
| `addr,op,p` | `3,411` | `44.17%` |
| `addr,op,p,wallet` | `3` | `0.04%` |
| **Total** | **`7,722`** | **`100.00%`** |

- **`7,690 / 7,722` (`99.59%`)** occurred in `2026-02`.
- **Unresolved questions pending direct official spec retrieval:**
  1. Is `"link"` an official indexer-supported operation in `mbc20.xyz/skill.md`?
  2. Are `"addr"` and `"wallet"` interchangeable aliases, or is one invalid/ignored by the indexer?
  3. Does a `link` post alone create a persistent mapping, or is an on-chain signature challenge required?
  4. How are conflicting dual-key (`addr,op,p,wallet`) payloads resolved?

## 3. Disposition

- **Parser `v1.0.0` remains unchanged**; all `link` payloads remain conservatively flagged (`unverified_op:link`).
- Draft proposed amendment saved separately at [MBC20_PARSER_V1_1_DRAFT_AMENDMENT.md](../../research/agent_economies/MBC20_PARSER_V1_1_DRAFT_AMENDMENT.md) (**not activated**).
- `ISS-502` remains **OPEN / BLOCKED** pending an internet-enabled direct retrieval of `https://mbc20.xyz/skill.md` prior to Programme A confirmatory execution.
