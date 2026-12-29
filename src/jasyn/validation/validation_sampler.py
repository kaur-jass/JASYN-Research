"""Independent, reproducible, blinded stratified validation sampler for Investigation A.

Never accesses restricted historical reviewer sheets or unblinding keys.
Strictly separates the blinded annotation worksheet (zero parser labels!)
from sampling metadata/manifests.
"""

from __future__ import annotations

import csv
import json
import random
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jasyn.core.paths import ProjectPaths
from jasyn.parsing.mbc20_parser import EconomicCategory

SAMPLER_VERSION = "1.0.0"

DEFAULT_STRATUM_TARGETS: dict[str, int] = {
    "structured_inscription": 100,
    "candidate_service_offer": 100,
    "ambiguous_mixed": 100,
    "random_background": 100,
}


@dataclass(frozen=True)
class SamplingCandidate:
    """Minimal frame metadata needed for stratified selection (no personal data)."""

    source_post_id: str
    source_dataset: str
    sampling_stratum: str
    title: str
    content: str
    created_at_utc: str
    eligible: bool = True
    exclusion_reason: str = ""


@dataclass(frozen=True)
class SelectedSampleRecord:
    """Selected sample record with selection probability and blinding metadata."""

    sample_id: str
    source_post_id: str
    source_dataset: str
    sampling_stratum: str
    selection_probability: float
    sampling_seed: int
    sampler_version: str
    sampling_date_utc: str
    eligibility_decision: str
    exclusion_reason: str
    annotation_status: str
    title: str
    content: str
    created_at_utc: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def map_category_to_stratum(category: EconomicCategory) -> str:
    """Map 7-class parser output strictly into Stage 4 sampling strata."""
    if category == "structured_inscription":
        return "structured_inscription"
    if category == "discursive_service_offer":
        return "candidate_service_offer"
    if category == "ambiguous_mixed":
        return "ambiguous_mixed"
    return "random_background"


def draw_stratified_validation_sample(
    candidates: Sequence[SamplingCandidate],
    *,
    stratum_targets: dict[str, int] | None = None,
    seed: int = 202605,
    sampling_date_utc: str | None = None,
) -> tuple[list[SelectedSampleRecord], dict[str, Any]]:
    """Draw a deterministic stratified sample and report any frame shortfalls honestly."""
    targets = dict(stratum_targets or DEFAULT_STRATUM_TARGETS)
    date_str = sampling_date_utc or datetime.now(timezone.utc).isoformat()
    rng = random.Random(seed)

    # Deduplicate by source_post_id deterministically before selection.
    seen_ids: set[str] = set()
    by_stratum: dict[str, list[SamplingCandidate]] = defaultdict(list)
    ineligible_count = 0
    duplicate_skipped = 0

    for cand in sorted(candidates, key=lambda c: c.source_post_id):
        if cand.source_post_id in seen_ids:
            duplicate_skipped += 1
            continue
        seen_ids.add(cand.source_post_id)
        if not cand.eligible:
            ineligible_count += 1
            continue
        if cand.sampling_stratum in targets:
            by_stratum[cand.sampling_stratum].append(cand)

    selected: list[SelectedSampleRecord] = []
    shortfalls: dict[str, int] = {}
    frame_sizes: dict[str, int] = {}
    selected_counts: dict[str, int] = {}
    sample_counter = 1

    for stratum in sorted(targets.keys()):
        target_n = targets[stratum]
        pool = by_stratum.get(stratum, [])
        frame_sizes[stratum] = len(pool)
        take_n = min(target_n, len(pool))
        if take_n < target_n:
            shortfalls[stratum] = target_n - take_n
        chosen = rng.sample(pool, take_n) if take_n > 0 else []
        prob = round(take_n / len(pool), 8) if pool else 0.0
        selected_counts[stratum] = len(chosen)

        for item in sorted(chosen, key=lambda c: c.source_post_id):
            selected.append(
                SelectedSampleRecord(
                    sample_id=f"VAL-{sample_counter:04d}",
                    source_post_id=item.source_post_id,
                    source_dataset=item.source_dataset,
                    sampling_stratum=stratum,
                    selection_probability=prob,
                    sampling_seed=seed,
                    sampler_version=SAMPLER_VERSION,
                    sampling_date_utc=date_str,
                    eligibility_decision="eligible_selected",
                    exclusion_reason="",
                    annotation_status="pending_human_annotation",
                    title=item.title,
                    content=item.content,
                    created_at_utc=item.created_at_utc,
                )
            )
            sample_counter += 1

    manifest = {
        "sampler_version": SAMPLER_VERSION,
        "sampling_seed": seed,
        "sampling_date_utc": date_str,
        "targets": targets,
        "frame_sizes": frame_sizes,
        "selected_counts": selected_counts,
        "total_selected": len(selected),
        "total_target": sum(targets.values()),
        "shortfalls": shortfalls,
        "duplicate_frame_ids_skipped": duplicate_skipped,
        "ineligible_skipped": ineligible_count,
        "blinded_to_parser_predictions": True,
        "independent_of_restricted_historical_keys": True,
        "human_annotations_completed": 0,
    }
    return selected, manifest


def write_validation_sample_bundle(
    selected: Sequence[SelectedSampleRecord],
    manifest: dict[str, Any],
    *,
    output_dir: Path | str,
    paths: ProjectPaths | None = None,
) -> dict[str, str]:
    """Write blinded annotation CSV (no stratum/prediction leaks!) and manifests."""
    out = Path(output_dir).expanduser().resolve()
    if paths is not None:
        paths.assert_writable(out)
    out.mkdir(parents=True, exist_ok=True)

    # BLINDED template: intentionally omits sampling_stratum and any parser prediction!
    template_path = out / "ANNOTATION_TEMPLATE.csv"
    with template_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(
            [
                "sample_id",
                "source_post_id",
                "created_at_utc",
                "title",
                "content",
                "reviewer_label",
                "uncertainty_flag",
                "mixed_content_flag",
                "notes",
            ]
        )
        for rec in selected:
            w.writerow(
                [
                    rec.sample_id,
                    rec.source_post_id,
                    rec.created_at_utc,
                    rec.title,
                    rec.content,
                    "",
                    "",
                    "",
                    "",
                ]
            )

    manifest_path = out / "VALIDATION_SAMPLE_MANIFEST.json"
    manifest_full = {
        **manifest,
        "sample_metadata": [
            {
                "sample_id": r.sample_id,
                "source_post_id": r.source_post_id,
                "source_dataset": r.source_dataset,
                "sampling_stratum": r.sampling_stratum,
                "selection_probability": r.selection_probability,
                "eligibility_decision": r.eligibility_decision,
                "exclusion_reason": r.exclusion_reason,
                "annotation_status": r.annotation_status,
            }
            for r in selected
        ],
    }
    manifest_path.write_text(json.dumps(manifest_full, indent=2), encoding="utf-8")

    status_path = out / "VALIDATION_SAMPLE_STATUS.json"
    status_path.write_text(
        json.dumps(
            {
                "status": "prepared_pending_independent_human_annotation",
                "total_selected": manifest["total_selected"],
                "total_target": manifest["total_target"],
                "shortfalls": manifest["shortfalls"],
                "human_annotations_completed": 0,
                "inter_rater_agreement_available": False,
                "note": "No human labels have been fabricated; independent review required.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return {
        "template_csv": template_path.as_posix(),
        "manifest_json": manifest_path.as_posix(),
        "status_json": status_path.as_posix(),
    }
