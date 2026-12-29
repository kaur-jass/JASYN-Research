# Stage 4 Unresolved Issues

| ID | Severity | Description | Impact | Recommended Action |
| --- | --- | --- | --- | --- |
| ISS-401 | Medium | Raw PDF downloads for the `10` priority papers (`ISS-301`) were blocked by sandbox network isolation (`0/10` raw PDFs inspected; `10/10` verified at abstract/publisher-summary level). | Exact equations, reciprocity formulas, and truncated `et al.` co-author lists still need final PDF inspection before journal submission. | Retrieve PDFs in an internet-enabled session prior to final paper drafting. |
| ISS-402 | Info | Two core theoretical hypotheses (`H-A-04`: off-platform settlement rate; `H-BE-03`: causal internal adoption from silent reading) are explicitly **untestable** with local data. | Prevents overclaiming; narrows empirical execution to defensible observables. | Retain as documented boundaries unless external ledger/read-log datasets are acquired. |
| ISS-403 | Low | Preregistration drafts carry `DRAFT PREREGISTRATION — NOT YET LOCKED` and are not externally registered/time-stamped. | Must be frozen/hashed (or registered externally) before Stage 6–8 empirical outcome runs. | Lock and SHA-256 hash drafts prior to executing Stage 6. |
| ISS-404 | Low | `LIT-013` author-name spelling differs between arXiv (`Zerhoudi`) and MDPI (`Zerhoudin`). | Minor bibliographic precision item. | Resolve from primary PDF header when downloaded. |
| ISS-405 | Low | `ruff check` reports `2` minor style items in `src/jasyn/research_design` / `tests/test_research_design.py` (plus legacy Stage 1–3 style items). | Zero correctness impact; `mypy --strict` passes (`0` errors in `37` files). | Run `ruff format` / wrap long lines in Stage 5 cleanup. |
| ISS-406 | Info (Resolved `ISS-302`) | `LIT-027` exact DOI confirmed as `10.1177/0049124111404820` (`arXiv:1004.4704`). | Closed in Stage 4 verification register. | Sync into Stage 3 corpus snapshot only if explicitly desired (kept immutable per policy). |
