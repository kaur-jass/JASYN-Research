# Known Limitations

1. **Zstandard (`.jsonl.zst`) in global Python vs. `.venv`**:
   Global Python (`C:\Program Files\Python310\python.exe`) still lacks `zstandard`,
   but Stage 2 resolved this inside the dedicated `.venv/` (`zstandard 0.25.0`),
   enabling full streaming of all 18 `.jsonl.zst` archives.
2. **External QA tools**:
   `.venv/` includes `mypy 2.5.0` (`0` errors), `coverage 7.16.2` (`86%`), and
   `ruff 0.17.8` (`44` style-only items). `pytest 9.2.0` hits an upstream
   session-start crash (`AttributeError: 'NodeId' object has no attribute '_str_cache'`);
   use `coverage run -m unittest discover` until patched/pinned.
3. **Older global `setuptools` (`57.4.0`)**:
   Resolved inside `.venv/` (`setuptools 84.2.1`); global Python remains untouched.
4. **No Git repository initialized yet**:
   `.gitignore` was added in Stage 2, but `.git` is not yet initialized. Provenance
   currently records `jasyn.__version__` (`0.1.0`).
5. **Protected checkpoint SQLite database not schema-inspected**:
   `data/processed/phase9_prohibited_marketplace/checkpoints/phase9_candidates.sqlite`
   resides in a protected `checkpoints/` directory alongside `-shm` and `-wal`
   sidecars. Only filesystem metadata was recorded.
6. **Verified corpus & temporal gaps (Stage 2 confirmed)**:
   - `jasyn_catalog.sqlite` covers `2,228,717` unique posts (~`43.6%` of `5,108,744` claimed in `platform_stats.json`).
   - `2026-01`, `2026-11`, and `2026-12` have raw-only posts (`416,315`) and **zero** comment archives; `2026-11` interaction edges derive from `2026-11`-dated comments on late-October posts inside `comments-2026-10.jsonl.zst` (ending `2026-11-16T03:28:56Z`).
   - `posts-2026-10.jsonl.zst` ends `2026-10-28T11:59:59Z` (~3.5 days early).
   - `raw/posts.json` has `17` schema variants (`360,163` missing top-level `author_id`) and `1,487` fewer rows than `raw/metadata.json`.
   - `21,466` active authors (`23.1%`) are missing from `agents_cleaned.csv`; upstream `derived/agents.json` is absent.
   - `repeated_directed_edges_ge2.csv` is capped at `200,000` rows vs. `579,245` repeated non-self edges in SQLite.
   - `evidence_table.csv` (`722` rows) is post-only (`comment_id`/`parent_id` null).
   - Zero independent off-platform settlement, human-prompt, moderation-audit, or task-oracle datasets exist.
