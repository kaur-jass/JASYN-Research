"""Reusable Stage 5 technical pipeline orchestrator (no empirical hypothesis testing)."""

from __future__ import annotations

import json
import time
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from jasyn.core.execution_context import ExecutionContext
from jasyn.core.provenance import InputDatasetRef
from jasyn.ingestion.canonical_ingestion import run_canonical_post_ingestion
from jasyn.parsing.mbc20_parser import PARSER_VERSION, parse_economic_record
from jasyn.robustness.robustness_metrics import (
    ROBUSTNESS_VERSION,
    compute_duplication_summary,
    compute_tristate_spam_bounds,
)


def execute_technical_ingestion_and_parse_pipeline(
    ctx: ExecutionContext,
    records: Iterable[tuple[str, str, Mapping[str, Any]]],
    *,
    output_dir: Path | str,
    input_refs: list[InputDatasetRef] | None = None,
    max_records: int | None = None,
    window_label: str = "technical_validation_slice",
) -> dict[str, Any]:
    """Run canonical ingestion + MBC-20 parser + basic robustness checks with provenance.

    Writes strictly outside ``data/``. Intended for technical validation and
    reproducible Stage 6–8 pipeline reuse — does not perform hypothesis testing.
    """
    out = ctx.paths.assert_writable(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()

    canonical_jsonl = out / "canonical_posts_sample.jsonl"
    mapping_csv = out / "SOURCE_TO_CANONICAL_MAPPING.csv"
    rejected_csv = out / "REJECTED_RECORDS.csv"

    ing_stats = run_canonical_post_ingestion(
        records,
        output_jsonl=canonical_jsonl,
        mapping_csv=mapping_csv,
        rejected_csv=rejected_csv,
        provenance_ref=f"run:{ctx.run_id}",
        paths=ctx.paths,
        max_records=max_records,
    )

    parse_counts: dict[str, int] = {}
    parse_errors = 0
    spam_flags: list[bool | None] = []
    texts: list[str] = []

    with canonical_jsonl.open("r", encoding="utf-8") as fh:
        for line in fh:
            post = json.loads(line)
            parsed = parse_economic_record(
                source_post_id=post["canonical_post_id"],
                title=post["title"],
                content=post["content"],
                source_reference=post["source_archive"],
            )
            parse_counts[parsed.classification] = parse_counts.get(parsed.classification, 0) + 1
            if parsed.parsing_errors:
                parse_errors += 1
            spam_flags.append(post["is_spam"])
            if isinstance(post["content"], str):
                texts.append(post["content"])

    manifest = {
        "run_id": ctx.run_id,
        "code_version": ctx.code_version,
        "parser_version": PARSER_VERSION,
        "robustness_version": ROBUSTNESS_VERSION,
        "window_label": window_label,
        "elapsed_seconds": round(time.monotonic() - t0, 3),
        "ingestion": ing_stats.to_dict(),
        "parser_category_counts": dict(sorted(parse_counts.items())),
        "parser_error_records": parse_errors,
        "spam_bounds": compute_tristate_spam_bounds(spam_flags),
        "duplication_summary": compute_duplication_summary(texts),
        "empirical_hypothesis_testing_performed": False,
    }
    manifest_path = out / "INGESTION_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    ctx.provenance.create_and_record(
        record_id=f"pipeline-{ctx.run_id}",
        output_path=manifest_path,
        transformation_description="Technical ingestion + deterministic MBC-20 parse + robustness pipeline run.",
        inputs=input_refs or [],
        configuration={"window_label": window_label, "max_records": max_records},
        validation_status="passed",
    )
    return manifest
