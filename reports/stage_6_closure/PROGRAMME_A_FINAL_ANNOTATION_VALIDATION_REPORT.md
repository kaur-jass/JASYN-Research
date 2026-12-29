# Programme A — Final Annotation Validation Report

**Status:** **ANNOTATION DATASET CONSOLIDATED (`400 / 400`) — CONFIRMATORY TESTING REMAINS `BLOCKED` (`NO-GO`).**
*(Blocked pending `ISS-502` direct `mbc20.xyz/skill.md` protocol verification and Programme A preregistration lock.)*

---

## 1. File Inventory, Row/Column Counts & Exact SHA-256 Hashes

| Artefact | Path | Rows × Cols | SHA-256 | Status |
| --- | --- | ---: | --- | --- |
| Original Reviewer 1 CSV | `outputs/stage_6_closure/programme_a_annotation/REVIEWER_1_BLINDED_400.csv` | `400 × 9` | `c056cc83cbf0a88318b09dfe7a10b38c7fda8804f9d4dade1059037b8dbd6fc0` | **Byte-identical** |
| Original Reviewer 2 CSV | `outputs/stage_6_closure/programme_a_annotation/REVIEWER_2_BLINDED_400.csv` | `400 × 9` | `9b6d86d560a4b5392ca7ad622751c7eef915f8ca8340331317805d901a0db5e7` | **Byte-identical** |
| Adjudication input (preserved) | `outputs/stage_6_closure/programme_a_annotation/adjudication/archive_pre_cleanup/ADJUDICATION_DISAGREEMENTS_PRE_CLEANUP.csv` | `35 × 9` | `70dc1ec551f1536a53c7245be040b33b0e591c712783e28fc5d5210ebfc7526e` | **Immutable archive** |
| Final Adjudication CSV | `outputs/stage_6_closure/programme_a_annotation/adjudication/ADJUDICATION_DISAGREEMENTS_FINAL.csv` | `35 × 9` | `08d6fe39f05ee6f45ea6ed3d03932df6bd2b67b6a9090bd71d85128696b3bf23` | **Validated final** |
| **Final Consolidated Dataset** | `outputs/stage_6_closure/programme_a_annotation/PROGRAMME_A_FINAL_ANNOTATION_DATASET.csv` | **`400 × 14`** | `17acea52d23f0a55dae3508931447da39101db82b18a6ac425b055f185308b5d` | **Validated final** |
| Final Annotation Manifest | `outputs/stage_6_closure/programme_a_annotation/PROGRAMME_A_FINAL_ANNOTATION_MANIFEST.json` | JSON | `bed5a17fbc80cac21efef62b9327dbf6e83d1771e52366b0ef9489814930e1f8` | **Validated final** |

*(Note on column-count discrepancy: the working copy of `ADJUDICATION_DISAGREEMENTS.csv` present on disk already had `9` columns [`HEADER_LEN: 9`, all `35` rows length `9`] rather than `11`; `ADJUDICATION_DISAGREEMENTS_FINAL.csv` strictly enforces those exact `9` columns in required order. `VAL-0393`'s `adjudication_reason` was corrected from an inaccurate "wallet-link payload" mention to `"Fictional deep-sea investigation narrative accompanies multiple MBC-20 mint payloads."` while leaving `adjudicated_label = "ambiguous_mixed"` unchanged.)*

---

## 2. Independent Dual-Reviewer Agreement Statistics (Unchanged)

Computed strictly from the original Reviewer 1 and Reviewer 2 CSVs — **NOT** recalculated using adjudicated labels:

- **Paired records:** **`400`**
- **Agreements:** **`365`** (**`91.25%`**)
- **Disagreements:** **`35`** (**`8.75%`**, all `ambiguous_mixed [R1] → structured_inscription [R2]`)
- **Unweighted Cohen's κ:** **`0.887504`**

---

## 3. Final Consolidated Category Frequencies (`n = 400`)

| Final Category | Agreed (`R1 = R2`) | Owner-Approved AI-Assisted Adj. | **Final Total** | Share of `400` |
| --- | ---: | ---: | ---: | ---: |
| `structured_inscription` | `131` | `9` | **`140`** | `35.00%` |
| `discursive_service_offer` | `66` | `0` | **`66`** | `16.50%` |
| `ambiguous_mixed` | `39` | `26` | **`65`** | `16.25%` |
| `unrelated_or_unknown` | `63` | `0` | **`63`** | `15.75%` |
| `economic_discussion` | `48` | `0` | **`48`** | `12.00%` |
| `technical_token_discussion` | `17` | `0` | **`17`** | `4.25%` |
| `roleplay_simulation` | `1` | `0` | **`1`** | `0.25%` |
| **Total** | **`365`** | **`35`** | **`400`** | **`100.00%`** |

---

## 4. Validation Results

| Check | Result | Status |
| --- | --- | --- |
| Original R1 & R2 SHA-256 unchanged | `true` / `true` | **PASS** |
| Adjudication CSV exact `9` columns in required order | `true` | **PASS** |
| Adjudication CSV exact `35` rows & `35` unique `sample_id`s | `true` / `true` | **PASS** |
| Exact disagreement ID set (no missing / unexpected IDs) | `true` | **PASS** |
| Missing `adjudicated_label` or `adjudication_reason` | `0` / `0` | **PASS** |
| All labels in `7` permitted categories | `true` | **PASS** |
| Zero modifications to `source_post_id`, `created_at_utc`, `title`, `content`, R1/R2 labels | `0` mismatches | **PASS** |
| `VAL-0393` reason corrected, label preserved (`ambiguous_mixed`) | Verified | **PASS** |
| Consolidated CSV exact `400` rows, `400` unique `sample_id`s, `400` unique `source_post_id`s | `true` | **PASS** |
| Forbidden leak columns (`sampling_stratum`, parser labels) in either final CSV | `[]` (none) | **PASS** |
| `resolution_method` recorded per row (`365` agreed / `35` adjudicated) | `true` | **PASS** |
| Confirmatory hypothesis testing started | `false` | **PASS** |

---

## 5. Adjudication Method Disclosure & Remaining Limitations

- **Method disclosure:** The `35` disagreement resolutions represent **owner-approved AI-assisted adjudication**, **NOT** independent third-human adjudication.
- **Data artifact note:** `VAL-0393`'s `content` field ends mid-JSON (`{"p":"mbc-20","op`) identically in both original reviewer CSVs (`REVIEWER_1_BLINDED_400.csv` and `ADJUDICATION_DISAGREEMENTS_PRE_CLEANUP.csv`), confirming upstream truncation was preserved faithfully rather than introduced during adjudication.
- **Rare-class limitation:** `roleplay_simulation` has only `n = 1` record in the validated `400`-post sample, limiting category-specific precision/recall estimation for that class.
- **Open gates before Programme A confirmatory execution:** `ISS-502` (direct offline-blocked `mbc20.xyz/skill.md` check) and Programme A preregistration freeze.
