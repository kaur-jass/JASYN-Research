"""Stage 6 Programme A parallel preparation ONLY (NO empirical hypothesis testing).

1. ISS-501: Expand the blinded validation sampling frame across all 9 archived
   ``posts-2026-02..10.jsonl.zst`` files (read-only), preserving all 361 Stage 5
   selected records verbatim and filling up to 39 missing ``ambiguous_mixed``
   records deterministically from the true eligible frame.
2. ISS-502: Audit exact ``op: "link"`` payloads (``addr`` vs ``wallet`` vs other
   extra keys) across the full archived post corpus without modifying parser v1.0.0.
"""

from __future__ import annotations

import csv
import json
import random
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jasyn.core.paths import ProjectPaths
from jasyn.parsing.mbc20_parser import (
    PARSER_VERSION,
    extract_json_objects,
    parse_economic_record,
)
from jasyn.storage.file_readers import stream_compressed_jsonl
from jasyn.validation.validation_sampler import (
    DEFAULT_STRATUM_TARGETS,
    SAMPLER_VERSION,
    map_category_to_stratum,
)


def run_programme_a_prep(
    project_root: Path | str,
    *,
    seed: int = 202606,
    log_fn: Any = print,
) -> dict[str, Any]:
    """Stream all 9 monthly post archives read-only for ISS-501 & ISS-502 prep."""
    t0 = time.perf_counter()
    paths = ProjectPaths.from_root(project_root)
    out_dir = paths.outputs_dir / "stage_6" / "programme_a_preparation"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths.assert_writable(out_dir)

    # Load preserved Stage 5 361 selected records verbatim (do NOT overwrite Stage 5!).
    s5_manifest_path = paths.outputs_dir / "validation" / "VALIDATION_SAMPLE_MANIFEST.json"
    s5_template_path = paths.outputs_dir / "validation" / "ANNOTATION_TEMPLATE.csv"
    s5_manifest = json.loads(s5_manifest_path.read_text(encoding="utf-8"))
    existing_ids: set[str] = set()
    existing_template_rows: list[list[str]] = []
    with s5_template_path.open("r", encoding="utf-8") as fh:
        rd = csv.reader(fh)
        header = next(rd)
        for row in rd:
            existing_ids.add(row[1])  # source_post_id
            existing_template_rows.append(row)

    target_amb = DEFAULT_STRATUM_TARGETS["ambiguous_mixed"]
    existing_amb_cnt = int(s5_manifest["selected_counts"].get("ambiguous_mixed", 0))
    needed_amb = max(0, target_amb - existing_amb_cnt)

    # Stream all 9 archived post files (read-only).
    posts_dir = paths.data_dir / "history" / "posts"
    archives = sorted(posts_dir.glob("posts-2026-*.jsonl.zst"))
    stratum_counts: Counter[str] = Counter()
    link_op_total = 0
    link_key_patterns: Counter[str] = Counter()
    link_has_addr = 0
    link_has_wallet = 0
    link_sample_examples: list[dict[str, Any]] = []
    posts_scanned = 0
    posts_parse_errors = 0

    # Reservoir / deterministic candidate list ONLY for new ambiguous_mixed posts.
    new_amb_candidates: list[dict[str, str]] = []
    seen_post_ids: set[str] = set()

    for arch in archives:
        res_t0 = time.perf_counter()
        arch_count = 0
        for obj in stream_compressed_jsonl(arch, project_root=paths.root, skip_malformed=True):
            pid = str(obj.get("id") or obj.get("post_id") or "")
            if not pid or pid in seen_post_ids:
                continue
            seen_post_ids.add(pid)
            posts_scanned += 1
            arch_count += 1
            title = str(obj.get("title") or "")
            content = str(obj.get("content") or "")
            created_at = str(obj.get("created_at") or obj.get("createdAt") or "")

            parsed = parse_economic_record(
                source_post_id=pid,
                title=title,
                content=content,
                source_reference=f"data/history/posts/{arch.name}",
            )
            stratum = map_category_to_stratum(parsed.classification)
            stratum_counts[stratum] += 1

            if parsed.parsing_errors:
                posts_parse_errors += 1

            # Audit ISS-502 op="link" variants across full corpus (read-only observation).
            if "mbc-20" in content.lower():
                json_objs, _ = extract_json_objects(content)
                for pl in json_objs:
                    if (
                        str(pl.get("p", "")).strip().lower() == "mbc-20"
                        and str(pl.get("op", "")).strip().lower() == "link"
                    ):
                        link_op_total += 1
                        keys_sig = ",".join(sorted(str(k) for k in pl.keys()))
                        link_key_patterns[keys_sig] += 1
                        if "addr" in pl:
                            link_has_addr += 1
                        if "wallet" in pl:
                            link_has_wallet += 1
                        if len(link_sample_examples) < 10:
                            link_sample_examples.append(
                                {
                                    "archive": arch.name,
                                    "post_id": pid,
                                    "keys": keys_sig,
                                    "raw_has_addr": "addr" in pl,
                                    "raw_has_wallet": "wallet" in pl,
                                }
                            )

            if stratum == "ambiguous_mixed" and pid not in existing_ids:
                new_amb_candidates.append(
                    {
                        "source_post_id": pid,
                        "source_dataset": f"data/history/posts/{arch.name}",
                        "created_at_utc": created_at,
                        "title": title,
                        "content": content,
                    }
                )
        log_fn(
            f"[ProgA Prep] Scanned {arch.name}: {arch_count:,} posts "
            f"(new amb pool={len(new_amb_candidates):,}, link_ops={link_op_total:,}, "
            f"{time.perf_counter() - res_t0:.1f}s)"
        )

    # Deterministically select up to needed_amb from new eligible ambiguous_mixed candidates.
    new_amb_candidates.sort(key=lambda r: r["source_post_id"])
    rng = random.Random(seed)
    take_n = min(needed_amb, len(new_amb_candidates))
    chosen_new = rng.sample(new_amb_candidates, take_n) if take_n > 0 else []
    chosen_new.sort(key=lambda r: r["source_post_id"])

    # Combine preserved 361 blinded rows + newly selected blinded rows (NO stratum/prediction leaks!).
    next_idx = len(existing_template_rows) + 1
    combined_rows = list(existing_template_rows)
    new_meta: list[dict[str, Any]] = []
    date_str = datetime.now(timezone.utc).isoformat()
    sel_prob = round(take_n / len(new_amb_candidates), 8) if new_amb_candidates else 0.0
    for item in chosen_new:
        sid = f"VAL-{next_idx:04d}"
        next_idx += 1
        combined_rows.append(
            [
                sid,
                item["source_post_id"],
                item["created_at_utc"],
                item["title"],
                item["content"],
                "",
                "",
                "",
                "",
            ]
        )
        new_meta.append(
            {
                "sample_id": sid,
                "source_post_id": item["source_post_id"],
                "source_dataset": item["source_dataset"],
                "sampling_stratum": "ambiguous_mixed",
                "selection_probability": sel_prob,
                "source_stage": "stage_6_expansion",
                "annotation_status": "pending_human_annotation",
            }
        )

    # Write expanded blinded worksheet & manifest (Stage 5 files stay untouched!).
    expanded_csv = out_dir / "ANNOTATION_TEMPLATE_EXPANDED_400.csv"
    with expanded_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(combined_rows)

    final_selected_counts = dict(s5_manifest["selected_counts"])
    final_selected_counts["ambiguous_mixed"] = existing_amb_cnt + take_n
    remaining_shortfall = max(0, needed_amb - take_n)

    expansion_manifest = {
        "sampler_version": SAMPLER_VERSION,
        "parser_version_used": PARSER_VERSION,
        "expansion_seed": seed,
        "expansion_date_utc": date_str,
        "archives_scanned": [a.name for a in archives],
        "total_unique_posts_scanned": posts_scanned,
        "posts_with_parse_errors": posts_parse_errors,
        "full_archive_eligible_frame_counts": dict(stratum_counts),
        "preserved_stage5_records": len(existing_template_rows),
        "needed_ambiguous_mixed": needed_amb,
        "new_ambiguous_mixed_candidates_available": len(new_amb_candidates),
        "new_ambiguous_mixed_selected": take_n,
        "final_selected_counts": final_selected_counts,
        "final_total_selected": len(combined_rows),
        "final_total_target": sum(DEFAULT_STRATUM_TARGETS.values()),
        "remaining_shortfall_ambiguous_mixed": remaining_shortfall,
        "blinded_to_parser_predictions": True,
        "independent_of_restricted_historical_keys": True,
        "human_annotations_completed": 0,
        "newly_selected_metadata": new_meta,
    }
    (out_dir / "VALIDATION_SAMPLE_EXPANDED_MANIFEST.json").write_text(
        json.dumps(expansion_manifest, indent=2), encoding="utf-8"
    )

    link_audit = {
        "parser_version_unchanged": PARSER_VERSION,
        "total_unique_posts_scanned": posts_scanned,
        "total_link_op_payloads_observed": link_op_total,
        "link_payloads_with_addr_key": link_has_addr,
        "link_payloads_with_wallet_key": link_has_wallet,
        "key_signature_counts": dict(link_key_patterns.most_common()),
        "sample_metadata_only": link_sample_examples,
        "verification_source_level": (
            "Secondary search summaries of arXiv (incl. 2604.21295) and public Moltbook posts; "
            "direct mbc20.xyz/skill.md retrieval unavailable inside offline sandbox."
        ),
        "note": (
            "Parser v1.0.0 was NOT silently modified; link payloads remain conservatively flagged "
            "pending a separately versioned v1.1.0 amendment before Programme A execution."
        ),
    }
    (out_dir / "MBC20_LINK_OPERATION_AUDIT.json").write_text(
        json.dumps(link_audit, indent=2), encoding="utf-8"
    )

    summary = {
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
        "total_posts_scanned": posts_scanned,
        "final_total_selected": len(combined_rows),
        "remaining_shortfall": remaining_shortfall,
        "link_op_payloads": link_op_total,
        "human_annotations_completed": 0,
    }
    log_fn(
        f"[ProgA Prep] COMPLETE in {summary['elapsed_seconds']}s: "
        f"selected={summary['final_total_selected']}/400, "
        f"link_ops={link_op_total:,}"
    )
    return summary
