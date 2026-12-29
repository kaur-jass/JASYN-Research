# Stage 3 Unresolved Issues

| ID | Severity | Description | Impact | Recommended Action |
| --- | --- | --- | --- | --- |
| ISS-301 | Medium | All `36` corpus entries were verified via `search_web` snippets/abstracts rather than full-text PDF inspection (outbound HTTP blocked in sandbox). | Detailed effect sizes, equations, and full co-author lists (`et al.`) remain to be checked on primary PDFs. | Download/inspect PDFs for the core ~10 papers (`LIT-001`, `LIT-006`, `LIT-011`, `LIT-012`, `LIT-013`, `LIT-014`, `LIT-016`, `LIT-026`, `LIT-027`, `LIT-030`) during Stage 4 design. |
| ISS-302 | Low | `LIT-027` (Shalizi & Thomas 2011) exact SAGE DOI was not echoed in `search_web`; stored as `NULL` (`verified_partial`). | Conservative metadata omission (zero fabrication). | Confirm exact Crossref DOI when full-text access is available. |
| ISS-303 | Low | `search_web` does not expose total database hit counts or programmatic OpenAlex/Crossref API responses. | Search log records returned screened entries rather than raw total database hits. | Optionally supplement with OpenAlex/Crossref API export when network is available. |
| ISS-304 | Low | `ruff check` reports `11` style-only items (E501 line length) in `src/jasyn/literature_review` + `tests/test_literature_review.py` (plus Stage 1/2 items). | Zero correctness impact; `mypy --strict` passes with `0` errors. | Format cleanly in Stage 5 code cleanup. |
| ISS-305 | Info (Preprint dominance) | `15 / 16` verified MoltBook papers are 2026 preprints not yet peer-reviewed; only `LIT-016` (*Frontiers in AI*, Dec 2026) is peer-reviewed. | Findings cited from preprints must retain provisional evidence status. | Track peer-review status updates during Stage 4–11. |
| ISS-306 | Info (Resolved `ISS-202`) | Pinned `pytest` in `.venv` from `9.2.0` to `8.4.2`; `pytest --cov=jasyn` now runs cleanly (`58 passed in 2.48s`, `87%` coverage). | Resolved. | Keep `pytest>=8.3,<9` in `.venv`. |
