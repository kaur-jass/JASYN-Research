# Stage 5 Unresolved Issues

| ID | Severity | Description | Impact | Recommended Action |
| --- | --- | --- | --- | --- |
| ISS-501 | Medium | Fresh blinded validation sample yielded **`361 / 400`** (`ambiguous_mixed` = `61 / 100`, shortfall of **`39`** within the `135,000`-post scan cap). | Slightly under-powered `ambiguous_mixed` stratum if left unexpanded. | Expand frame scan across full `1.65M` archived posts (`~3–4 min`) prior to launching human annotation for Programme A. |
| ISS-502 | Medium | Real source scan discovered **`73` unverified `op: "link"` MBC-20 payloads** and `extra_keys` (`wallet`: `64`, `addr`: `8`, `agent,hash,timestamp`: `5`). | Flagged conservatively as `ambiguous_mixed` / `unverified_op:link` rather than silently misclassified. | Verify `link` protocol spec in Stage 6 amendment before locking parser `v1.1.0`. |
| ISS-503 | Low | `ruff check` reports `25` style-only items across new Stage 5 modules (`E501` line length); `mypy --strict` passes with **`0` errors across all `50` files**. | Zero correctness impact. | Run `ruff format` / wrap long lines in maintenance pass. |
| ISS-504 | Info | Human annotations on `ANNOTATION_TEMPLATE.csv` are **`0 / 361`** completed (correctly awaiting independent human reviewers). | Programme A classifier precision/recall remains unvalidated until annotated. | Conduct blinded 2-reviewer annotation prior to confirmatory Programme A execution. |
| ISS-505 | Info | All Stage 4 preregistrations remain `DRAFT PREREGISTRATION — NOT YET LOCKED` (verified byte-identical). | Must be formally frozen/hashed before empirical Stages 6–8. | Lock and record SHA-256 hashes at Stage 6 start. |
| ISS-506 | Info (Carry-forward) | `ISS-401` (raw PDF downloads for 10 priority papers pending internet access outside sandbox) and `ISS-404` (`Zerhoudi`/`Zerhoudin` spelling) remain open. | Pending final paper drafting. | Resolve in an internet-enabled session. |
