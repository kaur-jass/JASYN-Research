"""Programme A blinded dual-reviewer annotation preparation & validation utilities.

NEVER fabricates human labels, reviewer identities, or agreement statistics.
NEVER exposes sampling strata or parser predictions in reviewer-facing sheets.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

VALID_ANNOTATION_LABELS: frozenset[str] = frozenset(
    {
        "structured_inscription",
        "discursive_service_offer",
        "economic_discussion",
        "roleplay_simulation",
        "technical_token_discussion",
        "ambiguous_mixed",
        "unrelated_or_unknown",
    }
)

EXPECTED_REVIEWER_COLUMNS: tuple[str, ...] = (
    "sample_id",
    "source_post_id",
    "created_at_utc",
    "title",
    "content",
    "reviewer_label",
    "uncertainty_flag",
    "mixed_content_flag",
    "notes",
)

FORBIDDEN_LEAK_COLUMNS: frozenset[str] = frozenset(
    {
        "sampling_stratum",
        "parser_label",
        "parser_classification",
        "classification",
        "rule_match_status",
        "matched_features",
        "predicted_label",
    }
)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_and_prepare_reviewer_copies(
    source_template_csv: Path | str,
    output_dir: Path | str,
) -> dict[str, Any]:
    """Verify blinding of the 400-post template and emit two identical blank reviewer copies."""
    src = Path(source_template_csv)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    with src.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, [])
        rows = list(reader)

    leaked = sorted(set(h.strip().lower() for h in header) & FORBIDDEN_LEAK_COLUMNS)
    if leaked:
        raise ValueError(f"Blinding violation: forbidden columns present: {leaked}")
    if tuple(header) != EXPECTED_REVIEWER_COLUMNS:
        raise ValueError(f"Unexpected template header: {header}")

    sample_ids = [r[0] for r in rows]
    post_ids = [r[1] for r in rows]
    nonempty_reviewer_cells = sum(1 for r in rows if any(c.strip() for c in r[5:]))
    if nonempty_reviewer_cells > 0:
        raise ValueError(
            f"Source blinded template contains {nonempty_reviewer_cells} pre-filled reviewer rows."
        )
    if len(sample_ids) != len(set(sample_ids)):
        raise ValueError("Duplicate sample_id values in blinded template.")
    if len(post_ids) != len(set(post_ids)):
        raise ValueError("Duplicate source_post_id values in blinded template.")

    r1_path = out / "REVIEWER_1_BLINDED_400.csv"
    r2_path = out / "REVIEWER_2_BLINDED_400.csv"
    for target in (r1_path, r2_path):
        with target.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)

    manifest = {
        "source_template": src.as_posix(),
        "source_sha256": _sha256(src),
        "row_count": len(rows),
        "unique_sample_ids": len(set(sample_ids)),
        "unique_source_post_ids": len(set(post_ids)),
        "blinding_verified": True,
        "forbidden_columns_present": leaked,
        "nonempty_reviewer_rows": nonempty_reviewer_cells,
        "reviewer_1_file": r1_path.as_posix(),
        "reviewer_1_sha256": _sha256(r1_path),
        "reviewer_2_file": r2_path.as_posix(),
        "reviewer_2_sha256": _sha256(r2_path),
        "copies_byte_identical": _sha256(r1_path) == _sha256(r2_path),
        "human_annotations_completed_r1": 0,
        "human_annotations_completed_r2": 0,
        "inter_rater_agreement_computed": False,
        "programme_a_confirmatory_status": "BLOCKED_PENDING_DUAL_HUMAN_ANNOTATION",
    }
    (out / "ANNOTATION_READINESS_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest


def validate_annotation_sheet(
    sheet_csv: Path | str,
    *,
    expected_sample_ids: set[str] | None = None,
    require_complete: bool = True,
) -> dict[str, Any]:
    """Validate one completed (or blank) annotation worksheet for schema and integrity."""
    path = Path(sheet_csv)
    errors: list[str] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames or []
        leaked = sorted(set(h.strip().lower() for h in fieldnames) & FORBIDDEN_LEAK_COLUMNS)
        if leaked:
            errors.append(f"forbidden_columns_present:{','.join(leaked)}")
        missing_cols = [c for c in EXPECTED_REVIEWER_COLUMNS if c not in fieldnames]
        if missing_cols:
            errors.append(f"missing_columns:{','.join(missing_cols)}")
        rows = list(reader)

    seen_ids: Counter[str] = Counter()
    invalid_labels: list[str] = []
    missing_labels = 0
    missing_mandatory = 0
    labels_by_id: dict[str, str] = {}

    for row in rows:
        sid = (row.get("sample_id") or "").strip()
        if not sid:
            missing_mandatory += 1
            continue
        seen_ids[sid] += 1
        lbl = (row.get("reviewer_label") or "").strip()
        if not lbl:
            missing_labels += 1
        elif lbl not in VALID_ANNOTATION_LABELS:
            invalid_labels.append(f"{sid}:{lbl}")
        else:
            labels_by_id[sid] = lbl

    dups = sorted(sid for sid, cnt in seen_ids.items() if cnt > 1)
    if dups:
        errors.append(f"duplicate_sample_ids:{len(dups)}")
    if invalid_labels:
        errors.append(f"invalid_labels:{len(invalid_labels)}")
    if missing_mandatory:
        errors.append(f"missing_sample_ids:{missing_mandatory}")
    if expected_sample_ids is not None:
        missing_expected = sorted(expected_sample_ids - set(seen_ids.keys()))
        unexpected = sorted(set(seen_ids.keys()) - expected_sample_ids)
        if missing_expected:
            errors.append(f"missing_expected_ids:{len(missing_expected)}")
        if unexpected:
            errors.append(f"unexpected_sample_ids:{len(unexpected)}")
    if require_complete and missing_labels > 0:
        errors.append(f"incomplete_labels:{missing_labels}")

    return {
        "file": path.as_posix(),
        "total_rows": len(rows),
        "labeled_rows": len(labels_by_id),
        "missing_labels": missing_labels,
        "duplicate_sample_ids": dups,
        "invalid_labels": invalid_labels,
        "errors": errors,
        "valid": len(errors) == 0,
        "labels_by_id": labels_by_id,
    }


def compute_cohens_kappa(labels_a: list[str], labels_b: list[str]) -> float | None:
    """Compute unweighted Cohen's kappa across two paired non-empty label lists."""
    n = len(labels_a)
    if n == 0 or len(labels_b) != n:
        return None
    observed = sum(1 for a, b in zip(labels_a, labels_b, strict=True) if a == b) / n
    cnt_a = Counter(labels_a)
    cnt_b = Counter(labels_b)
    cats = set(cnt_a) | set(cnt_b)
    expected = sum((cnt_a[c] / n) * (cnt_b[c] / n) for c in cats)
    if expected >= 1.0:
        return 1.0 if observed >= 1.0 else 0.0
    return (observed - expected) / (1.0 - expected)


def validate_dual_reviewer_agreement(
    r1_csv: Path | str,
    r2_csv: Path | str,
    *,
    expected_sample_ids: set[str] | None = None,
) -> dict[str, Any]:
    """Validate two independent annotation files and compute agreement only when complete."""
    v1 = validate_annotation_sheet(r1_csv, expected_sample_ids=expected_sample_ids, require_complete=True)
    v2 = validate_annotation_sheet(r2_csv, expected_sample_ids=expected_sample_ids, require_complete=True)
    if not v1["valid"] or not v2["valid"]:
        return {
            "ready_for_agreement": False,
            "r1_valid": v1["valid"],
            "r2_valid": v2["valid"],
            "r1_errors": v1["errors"],
            "r2_errors": v2["errors"],
            "cohens_kappa": None,
            "percent_agreement": None,
            "category_agreement": {},
            "adjudication_required_ids": [],
        }

    # Guard against identical copied sheets if someone accidentally submitted R1 twice.
    r1_hash = _sha256(Path(r1_csv))
    r2_hash = _sha256(Path(r2_csv))
    if r1_hash == r2_hash:
        return {
            "ready_for_agreement": False,
            "r1_valid": True,
            "r2_valid": True,
            "r1_errors": [],
            "r2_errors": ["independence_check_failed:identical_file_sha256"],
            "cohens_kappa": None,
            "percent_agreement": None,
            "category_agreement": {},
            "adjudication_required_ids": [],
        }

    common_ids = sorted(set(v1["labels_by_id"]) & set(v2["labels_by_id"]))
    la = [v1["labels_by_id"][sid] for sid in common_ids]
    lb = [v2["labels_by_id"][sid] for sid in common_ids]
    agree = sum(1 for a, b in zip(la, lb, strict=True) if a == b)
    adjudicate = [sid for sid, a, b in zip(common_ids, la, lb, strict=True) if a != b]

    cat_agree: dict[str, dict[str, Any]] = {}
    for cat in sorted(VALID_ANNOTATION_LABELS):
        denom = sum(1 for a, b in zip(la, lb, strict=True) if a == cat or b == cat)
        num = sum(1 for a, b in zip(la, lb, strict=True) if a == cat and b == cat)
        cat_agree[cat] = {
            "both_assigned": num,
            "either_assigned": denom,
            "positive_agreement": round(num / denom, 6) if denom > 0 else None,
        }

    return {
        "ready_for_agreement": True,
        "n_paired": len(common_ids),
        "r1_sha256": r1_hash,
        "r2_sha256": r2_hash,
        "percent_agreement": round(agree / len(common_ids), 6) if common_ids else None,
        "cohens_kappa": (
            round(k, 6) if (k := compute_cohens_kappa(la, lb)) is not None else None
        ),
        "category_agreement": cat_agree,
        "adjudication_required_count": len(adjudicate),
        "adjudication_required_ids": adjudicate,
    }


ADJUDICATION_COLUMNS: tuple[str, ...] = (
    "sample_id",
    "source_post_id",
    "created_at_utc",
    "title",
    "content",
    "reviewer_1_label",
    "reviewer_2_label",
    "adjudicated_label",
    "adjudication_reason",
)


def prepare_adjudication_queue(
    r1_csv: Path | str,
    r2_csv: Path | str,
    output_dir: Path | str,
    *,
    expected_sample_ids: set[str] | None = None,
) -> dict[str, Any]:
    """Build a blank disagreement-only adjudication CSV without altering reviewer files."""
    r1_path = Path(r1_csv)
    r2_path = Path(r2_csv)
    r1_sha_before = _sha256(r1_path)
    r2_sha_before = _sha256(r2_path)

    agreement = validate_dual_reviewer_agreement(
        r1_path, r2_path, expected_sample_ids=expected_sample_ids
    )
    if not agreement["ready_for_agreement"]:
        raise ValueError(f"Reviewer files failed validation: {agreement}")

    with r1_path.open("r", encoding="utf-8-sig", newline="") as fh:
        r1_rows = {row["sample_id"].strip(): row for row in csv.DictReader(fh)}
    with r2_path.open("r", encoding="utf-8-sig", newline="") as fh:
        r2_rows = {row["sample_id"].strip(): row for row in csv.DictReader(fh)}

    # Check source content integrity across matching sample_ids.
    mismatched_content: list[str] = []
    for sid in sorted(set(r1_rows) & set(r2_rows)):
        a, b = r1_rows[sid], r2_rows[sid]
        if (
            a.get("source_post_id") != b.get("source_post_id")
            or a.get("created_at_utc") != b.get("created_at_utc")
            or a.get("title") != b.get("title")
            or a.get("content") != b.get("content")
        ):
            mismatched_content.append(sid)
    if mismatched_content:
        raise ValueError(
            f"Record content mismatch between R1 and R2 for {len(mismatched_content)} IDs."
        )

    disagreement_ids: list[str] = agreement["adjudication_required_ids"]
    pair_counts: Counter[str] = Counter()
    adj_rows: list[list[str]] = []
    for sid in disagreement_ids:
        row1 = r1_rows[sid]
        row2 = r2_rows[sid]
        lbl1 = row1["reviewer_label"].strip()
        lbl2 = row2["reviewer_label"].strip()
        pair_counts[f"{lbl1} -> {lbl2}"] += 1
        adj_rows.append(
            [
                sid,
                row1["source_post_id"],
                row1["created_at_utc"],
                row1["title"],
                row1["content"],
                lbl1,
                lbl2,
                "",
                "",
            ]
        )

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    adj_csv = out / "ADJUDICATION_DISAGREEMENTS.csv"
    with adj_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(ADJUDICATION_COLUMNS)
        w.writerows(adj_rows)

    # Read back written CSV and validate exact invariants.
    with adj_csv.open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        written_cols = tuple(rd.fieldnames or ())
        written_rows = list(rd)

    leaked = sorted(set(c.lower() for c in written_cols) & FORBIDDEN_LEAK_COLUMNS)
    written_ids = [r["sample_id"] for r in written_rows]
    blank_adjudicated = all(r["adjudicated_label"] == "" for r in written_rows)
    blank_reasons = all(r["adjudication_reason"] == "" for r in written_rows)
    r1_sha_after = _sha256(r1_path)
    r2_sha_after = _sha256(r2_path)

    manifest: dict[str, Any] = {
        "reviewer_1_file": r1_path.as_posix(),
        "reviewer_1_sha256": r1_sha_after,
        "reviewer_1_unchanged": r1_sha_before == r1_sha_after,
        "reviewer_2_file": r2_path.as_posix(),
        "reviewer_2_sha256": r2_sha_after,
        "reviewer_2_unchanged": r2_sha_before == r2_sha_after,
        "agreement_summary": agreement,
        "agreements_count": agreement["n_paired"] - len(disagreement_ids),
        "disagreements_count": len(disagreement_ids),
        "disagreement_pair_breakdown": dict(pair_counts),
        "adjudication_csv": adj_csv.as_posix(),
        "adjudication_csv_sha256": _sha256(adj_csv),
        "adjudication_csv_columns": list(written_cols),
        "forbidden_columns_present": leaked,
        "written_row_count": len(written_rows),
        "unique_written_sample_ids": len(set(written_ids)),
        "matches_exact_disagreement_id_set": (
            set(written_ids) == set(disagreement_ids)
            and len(written_ids) == len(disagreement_ids)
        ),
        "all_adjudicated_labels_blank": blank_adjudicated,
        "all_adjudication_reasons_blank": blank_reasons,
        "content_mismatches_between_reviewers": len(mismatched_content),
        "auto_resolved": False,
        "confirmatory_testing_started": False,
    }
    manifest_path = out / "ADJUDICATION_VALIDATION_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest["manifest_path"] = manifest_path.as_posix()
    manifest["manifest_sha256"] = _sha256(manifest_path)
    return manifest


CONSOLIDATED_DATASET_COLUMNS: tuple[str, ...] = (
    "sample_id",
    "source_post_id",
    "created_at_utc",
    "title",
    "content",
    "reviewer_1_label",
    "reviewer_2_label",
    "final_label",
    "resolution_method",
    "adjudication_reason",
    "reviewer_1_uncertainty_flag",
    "reviewer_1_mixed_content_flag",
    "reviewer_2_uncertainty_flag",
    "reviewer_2_mixed_content_flag",
)

EXPECTED_R1_SHA256 = "c056cc83cbf0a88318b09dfe7a10b38c7fda8804f9d4dade1059037b8dbd6fc0"
EXPECTED_R2_SHA256 = "9b6d86d560a4b5392ca7ad622751c7eef915f8ca8340331317805d901a0db5e7"
VAL_0393_CORRECTED_REASON = (
    "Fictional deep-sea investigation narrative accompanies multiple MBC-20 mint payloads."
)


def consolidate_final_annotation_dataset(
    r1_csv: Path | str,
    r2_csv: Path | str,
    adjudication_source_csv: Path | str,
    output_dir: Path | str,
    *,
    expected_r1_sha256: str | None = EXPECTED_R1_SHA256,
    expected_r2_sha256: str | None = EXPECTED_R2_SHA256,
    reason_overrides: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Validate 35 approved adjudication decisions and consolidate the 400-row dataset.

    Preserves both original reviewer CSVs and the input adjudication CSV unchanged.
    Never recalculates or inflates independent reviewer agreement using adjudicated labels.
    """
    r1_path = Path(r1_csv)
    r2_path = Path(r2_csv)
    adj_in_path = Path(adjudication_source_csv)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    adj_out_dir = out / "adjudication"
    adj_out_dir.mkdir(parents=True, exist_ok=True)

    r1_sha_before = _sha256(r1_path)
    r2_sha_before = _sha256(r2_path)
    adj_in_sha_before = _sha256(adj_in_path)
    if expected_r1_sha256 is not None and r1_sha_before != expected_r1_sha256:
        raise ValueError(f"Reviewer 1 SHA-256 mismatch: {r1_sha_before} != {expected_r1_sha256}")
    if expected_r2_sha256 is not None and r2_sha_before != expected_r2_sha256:
        raise ValueError(f"Reviewer 2 SHA-256 mismatch: {r2_sha_before} != {expected_r2_sha256}")

    # Compute independent dual-reviewer agreement strictly from original R1 & R2 CSVs.
    agreement = validate_dual_reviewer_agreement(r1_path, r2_path)
    if not agreement["ready_for_agreement"]:
        raise ValueError(f"Original reviewer sheets failed validation: {agreement}")

    with r1_path.open("r", encoding="utf-8-sig", newline="") as fh:
        r1_rows = {row["sample_id"].strip(): row for row in csv.DictReader(fh)}
    with r2_path.open("r", encoding="utf-8-sig", newline="") as fh:
        r2_rows = {row["sample_id"].strip(): row for row in csv.DictReader(fh)}
    with adj_in_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rd_adj = csv.DictReader(fh)
        adj_in_cols = list(rd_adj.fieldnames or [])
        adj_in_rows = list(rd_adj)

    expected_dis_ids = list(agreement["adjudication_required_ids"])
    expected_dis_set = set(expected_dis_ids)
    seen_adj_ids = [r["sample_id"].strip() for r in adj_in_rows]
    if len(seen_adj_ids) != len(set(seen_adj_ids)):
        raise ValueError("Duplicate sample_id values in adjudication CSV.")
    if set(seen_adj_ids) != expected_dis_set:
        missing = sorted(expected_dis_set - set(seen_adj_ids))
        extra = sorted(set(seen_adj_ids) - expected_dis_set)
        raise ValueError(
            f"Adjudication ID mismatch: missing={missing}, unexpected={extra}"
        )

    overrides = dict(reason_overrides or {})
    cleaned_adj_rows: list[list[str]] = []
    adj_map: dict[str, tuple[str, str]] = {}
    adj_label_counts: Counter[str] = Counter()
    reason_changes: list[dict[str, str]] = []
    content_mismatches: list[str] = []
    label_mismatches: list[str] = []

    for row in sorted(adj_in_rows, key=lambda r: r["sample_id"].strip()):
        sid = row["sample_id"].strip()
        orig1 = r1_rows[sid]
        orig2 = r2_rows[sid]
        for col in ("source_post_id", "created_at_utc", "title", "content"):
            if row.get(col, "") != orig1.get(col, "") or row.get(col, "") != orig2.get(col, ""):
                content_mismatches.append(f"{sid}:{col}")
        if (
            row.get("reviewer_1_label", "").strip() != orig1["reviewer_label"].strip()
            or row.get("reviewer_2_label", "").strip() != orig2["reviewer_label"].strip()
        ):
            label_mismatches.append(sid)

        adj_lbl = (row.get("adjudicated_label") or "").strip()
        if adj_lbl not in VALID_ANNOTATION_LABELS:
            raise ValueError(f"Invalid or missing adjudicated_label for {sid}: {adj_lbl!r}")
        raw_reason = (row.get("adjudication_reason") or "").strip()
        final_reason = overrides.get(sid, raw_reason).strip()
        if not final_reason:
            raise ValueError(f"Missing adjudication_reason for {sid}.")
        if sid in overrides and raw_reason != final_reason:
            reason_changes.append(
                {
                    "sample_id": sid,
                    "adjudicated_label_unchanged": adj_lbl,
                    "previous_reason": raw_reason,
                    "corrected_reason": final_reason,
                }
            )
        adj_map[sid] = (adj_lbl, final_reason)
        adj_label_counts[adj_lbl] += 1
        cleaned_adj_rows.append(
            [
                sid,
                orig1["source_post_id"],
                orig1["created_at_utc"],
                orig1["title"],
                orig1["content"],
                orig1["reviewer_label"].strip(),
                orig2["reviewer_label"].strip(),
                adj_lbl,
                final_reason,
            ]
        )

    if content_mismatches:
        raise ValueError(f"Source field mismatch in adjudication CSV: {content_mismatches}")
    if label_mismatches:
        raise ValueError(f"Original reviewer label mismatch in adjudication CSV: {label_mismatches}")

    # Write cleaned 9-column final adjudication CSV (preserves source input file untouched).
    final_adj_csv = adj_out_dir / "ADJUDICATION_DISAGREEMENTS_FINAL.csv"
    with final_adj_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(ADJUDICATION_COLUMNS)
        w.writerows(cleaned_adj_rows)

    # Build consolidated 400-row dataset ordered deterministically by sample_id.
    consolidated_rows: list[list[str]] = []
    final_label_counts: Counter[str] = Counter()
    resolution_counts: Counter[str] = Counter()
    for sid in sorted(r1_rows.keys()):
        orig1 = r1_rows[sid]
        orig2 = r2_rows[sid]
        lbl1 = orig1["reviewer_label"].strip()
        lbl2 = orig2["reviewer_label"].strip()
        if sid in adj_map:
            final_lbl, reason = adj_map[sid]
            method = "owner_approved_ai_assisted_adjudication"
        else:
            if lbl1 != lbl2:
                raise ValueError(f"Unexpected unresolved disagreement: {sid}")
            final_lbl = lbl1
            reason = ""
            method = "independent_dual_reviewer_agreement"
        final_label_counts[final_lbl] += 1
        resolution_counts[method] += 1
        consolidated_rows.append(
            [
                sid,
                orig1["source_post_id"],
                orig1["created_at_utc"],
                orig1["title"],
                orig1["content"],
                lbl1,
                lbl2,
                final_lbl,
                method,
                reason,
                (orig1.get("uncertainty_flag") or "").strip(),
                (orig1.get("mixed_content_flag") or "").strip(),
                (orig2.get("uncertainty_flag") or "").strip(),
                (orig2.get("mixed_content_flag") or "").strip(),
            ]
        )

    final_dataset_csv = out / "PROGRAMME_A_FINAL_ANNOTATION_DATASET.csv"
    with final_dataset_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(CONSOLIDATED_DATASET_COLUMNS)
        w.writerows(consolidated_rows)

    # Read back and verify written outputs.
    with final_adj_csv.open("r", encoding="utf-8", newline="") as fh:
        adj_rd = csv.DictReader(fh)
        adj_written_cols = tuple(adj_rd.fieldnames or ())
        adj_written_rows = list(adj_rd)
    with final_dataset_csv.open("r", encoding="utf-8", newline="") as fh:
        ds_rd = csv.DictReader(fh)
        ds_written_cols = tuple(ds_rd.fieldnames or ())
        ds_written_rows = list(ds_rd)

    ds_ids = [r["sample_id"] for r in ds_written_rows]
    ds_pids = [r["source_post_id"] for r in ds_written_rows]
    missing_final_labels = sum(1 for r in ds_written_rows if not r["final_label"].strip())
    leaked_adj = sorted(set(c.lower() for c in adj_written_cols) & FORBIDDEN_LEAK_COLUMNS)
    leaked_ds = sorted(set(c.lower() for c in ds_written_cols) & FORBIDDEN_LEAK_COLUMNS)

    r1_sha_after = _sha256(r1_path)
    r2_sha_after = _sha256(r2_path)
    adj_in_sha_after = _sha256(adj_in_path)

    manifest: dict[str, Any] = {
        "schema_version": "1.0.0",
        "dataset_role": "Programme A final consolidated 400-post validation annotation dataset",
        "adjudication_method_disclosure": (
            "The 35 disagreement decisions were reached through AI-assisted examination "
            "of post contents and explicit human approval by the project owner. They were "
            "NOT independently adjudicated by a third human reviewer."
        ),
        "original_reviewer_files": {
            "reviewer_1_path": r1_path.as_posix(),
            "reviewer_1_sha256": r1_sha_after,
            "reviewer_1_unchanged": r1_sha_before == r1_sha_after,
            "reviewer_2_path": r2_path.as_posix(),
            "reviewer_2_sha256": r2_sha_after,
            "reviewer_2_unchanged": r2_sha_before == r2_sha_after,
        },
        "adjudication_source_file": {
            "path": adj_in_path.as_posix(),
            "column_count": len(adj_in_cols),
            "columns": adj_in_cols,
            "sha256": adj_in_sha_after,
            "unchanged": adj_in_sha_before == adj_in_sha_after,
        },
        "final_outputs": {
            "adjudication_final_csv": final_adj_csv.as_posix(),
            "adjudication_final_sha256": _sha256(final_adj_csv),
            "adjudication_final_rows": len(adj_written_rows),
            "adjudication_final_columns": list(adj_written_cols),
            "consolidated_dataset_csv": final_dataset_csv.as_posix(),
            "consolidated_dataset_sha256": _sha256(final_dataset_csv),
            "consolidated_dataset_rows": len(ds_written_rows),
            "consolidated_dataset_columns": list(ds_written_cols),
        },
        "independent_dual_reviewer_agreement_unchanged": {
            "paired_records": agreement["n_paired"],
            "agreements": agreement["n_paired"] - agreement["adjudication_required_count"],
            "disagreements": agreement["adjudication_required_count"],
            "percent_agreement": agreement["percent_agreement"],
            "cohens_kappa": agreement["cohens_kappa"],
            "category_agreement": agreement["category_agreement"],
            "note": "Calculated strictly from original R1 and R2 files; NOT inflated by adjudicated labels.",
        },
        "adjudication_decision_counts": dict(sorted(adj_label_counts.items())),
        "resolution_method_counts": dict(sorted(resolution_counts.items())),
        "final_consolidated_category_counts": dict(sorted(final_label_counts.items())),
        "reason_corrections_applied": reason_changes,
        "validation_checks": {
            "adjudication_exact_9_columns": adj_written_cols == ADJUDICATION_COLUMNS,
            "adjudication_exact_35_rows": len(adj_written_rows) == len(expected_dis_ids),
            "adjudication_unique_ids": len({r["sample_id"] for r in adj_written_rows}) == len(expected_dis_ids),
            "adjudication_no_missing_labels": all(r["adjudicated_label"].strip() in VALID_ANNOTATION_LABELS for r in adj_written_rows),
            "adjudication_no_missing_reasons": all(r["adjudication_reason"].strip() != "" for r in adj_written_rows),
            "adjudication_forbidden_columns_present": leaked_adj,
            "dataset_exact_400_rows": len(ds_written_rows) == len(r1_rows),
            "dataset_unique_sample_ids": len(set(ds_ids)) == len(ds_written_rows),
            "dataset_unique_source_post_ids": len(set(ds_pids)) == len(ds_written_rows),
            "dataset_missing_final_labels": missing_final_labels,
            "dataset_forbidden_columns_present": leaked_ds,
            "content_mismatches_vs_originals": len(content_mismatches),
            "reviewer_label_mismatches_vs_originals": len(label_mismatches),
        },
        "programme_a_confirmatory_status": "BLOCKED_PENDING_ISS502_AND_PREREGISTRATION_LOCK",
        "confirmatory_testing_started": False,
    }
    manifest_path = out / "PROGRAMME_A_FINAL_ANNOTATION_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest["manifest_path"] = manifest_path.as_posix()
    manifest["manifest_sha256"] = _sha256(manifest_path)
    return manifest
