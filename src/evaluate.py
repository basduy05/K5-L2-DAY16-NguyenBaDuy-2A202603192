"""Independent evaluation, day16-codex-v1 submission generation, and visual figures."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import imagehash
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from src.config import (
    ABLATION_SELECTED_CSV_PATH,
    ABLATION_SUMMARY_JSON_PATH,
    ABLATION_TABLE_CSV_PATH,
    DEFAULT_CONFIG,
    EVIDENCE_DIR,
    FIGURES_DIR,
    HIDDEN_EVAL_GT_PATH,
    IMAGES_DIR,
    PER_IMAGE_EVAL_CSV_PATH,
    SELECTED_CSV_PATH,
    SHORTLISTS_PATH,
    SPLITS_PATH,
    SUBMISSION_JSON_PATH,
    TARGET_PREDS_POOL_PATH,
)
from src.geometry import find_missed_small_persons


def count_phash_clusters(sample_ids: list[str], meta: dict[str, Any], thresh: int) -> int:
    """Count distinct pHash scene clusters in a shortlist."""
    hashes = [imagehash.hex_to_hash(meta[sid]["phash"]) for sid in sample_ids]
    visited = [False] * len(hashes)
    clusters = 0
    for i in range(len(hashes)):
        if visited[i]:
            continue
        clusters += 1
        visited[i] = True
        for j in range(i + 1, len(hashes)):
            if not visited[j] and int(hashes[i] - hashes[j]) <= thresh:
                visited[j] = True
    return clusters


def evaluate_shortlist(
    items: list[dict[str, Any]],
    pool_eval: dict[str, dict[str, Any]],
    meta: dict[str, Any],
    phash_thresh: int,
) -> dict[str, Any]:
    """Compute metrics for a ranked shortlist."""
    sids = [it["sample_id"] for it in items]
    k = len(sids)
    hits = sum(1 for sid in sids if pool_eval[sid]["is_target_error"])
    missed_persons = sum(pool_eval[sid]["num_missed_small"] for sid in sids)
    clusters = count_phash_clusters(sids, meta, phash_thresh)
    return {
        "k": k,
        "hits": hits,
        "hit_rate": round(hits / k, 4) if k else 0.0,
        "hit_rate_pct": round(100.0 * hits / k, 2) if k else 0.0,
        "missed_small_persons_found": missed_persons,
        "unique_phash_clusters": clusters,
    }


def _draw_comparison_bar(summary: dict[str, Any], out_path: Path) -> None:
    methods = summary["method_metrics"]
    rand_multi = summary["random_multi_seed_summary"]
    budget = summary["budget_k"]

    labels = [
        "Baseline\nRandom (5-seed)",
        "CLIP\nMaxSim",
        "DINOv2\nMaxSim",
        "Hybrid Fusion\n+ pHash Dedup",
        "Proposed\nSmall-Box Disagr.",
    ]
    keys = [
        None,
        "embedding_maxsim_clip",
        "embedding_maxsim_dino",
        "hybrid_fusion_dedup",
        "proposed_small_box_disagreement",
    ]
    values = [rand_multi["mean_hit_rate_pct"]] + [methods[k]["hit_rate_pct"] for k in keys[1:]]
    errs = [rand_multi["std_hit_rate_pct"], 0.0, 0.0, 0.0, 0.0]
    counts_txt = [
        f"{rand_multi['mean_hits']:.1f}/{budget}\n({rand_multi['mean_hit_rate_pct']:.1f}%±{rand_multi['std_hit_rate_pct']:.1f}%)"
    ] + [f"{methods[k]['hits']}/{methods[k]['k']}\n({methods[k]['hit_rate_pct']:.1f}%)" for k in keys[1:]]

    colors = ["#94a3b8", "#3b82f6", "#0ea5e9", "#10b981", "#f59e0b"]
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
    bars = ax.bar(labels, values, yerr=errs, capsize=5, color=colors, edgecolor="#0f172a", linewidth=1.0)
    ax.set_ylabel(f"Target-Error Hit Rate @{budget} (%)")
    ax.set_title(f"Day 16 Track A: Small-Person Error Mining (COCO 2017 Val Pool, N={summary['pool_size']}, K={budget})")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    pool_base = summary["pool_base_rate_pct"]
    ax.axhline(pool_base, color="#ef4444", linestyle=":", linewidth=1.5, label=f"Pool Base Rate ({pool_base:.1f}%)")
    ax.legend(loc="upper left")

    for bar, err, txt in zip(bars, errs, counts_txt):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + err + 2.2,
            txt,
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def _draw_seed_and_recall_chart(summary: dict[str, Any], out_path: Path) -> None:
    rand_multi = summary["random_multi_seed_summary"]
    methods = summary["method_metrics"]
    budget = summary["budget_k"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=150)

    # Panel 1: Random 5-seed instability vs Proposed
    seeds = [f"Seed {s}" for s in rand_multi["seeds"]]
    rates = rand_multi["rates_pct_per_seed"]
    ax1.bar(seeds, rates, color="#94a3b8", edgecolor="#0f172a", label=f"Random@{budget} per seed")
    ax1.axhline(
        methods["proposed_small_box_disagreement"]["hit_rate_pct"],
        color="#d97706",
        linewidth=2.2,
        linestyle="--",
        label=f"Proposed Disagreement ({methods['proposed_small_box_disagreement']['hit_rate_pct']:.1f}%)",
    )
    ax1.axhline(
        rand_multi["mean_hit_rate_pct"],
        color="#475569",
        linewidth=1.5,
        linestyle=":",
        label=f"Random Mean ({rand_multi['mean_hit_rate_pct']:.1f}%)",
    )
    ax1.set_ylim(0, 100)
    ax1.set_ylabel(f"Hit Rate @{budget} (%)")
    ax1.set_title("Random Baseline Variance Across 5 Seeds")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.legend(loc="center right", fontsize=8.5)
    for i, r in enumerate(rates):
        ax1.text(i, r + 2.5, f"{r:.0f}%", ha="center", fontsize=8.5, fontweight="bold")

    # Panel 2: Total missed small-person instances recovered in top 20
    m_names = ["Random\n(s16)", "CLIP\nMaxSim", "DINOv2\nMaxSim", "Hybrid\nFusion", "Proposed\nDisagr."]
    m_keys = [
        "baseline_random_seed16",
        "embedding_maxsim_clip",
        "embedding_maxsim_dino",
        "hybrid_fusion_dedup",
        "proposed_small_box_disagreement",
    ]
    counts = [methods[k]["missed_small_persons_found"] for k in m_keys]
    cols = ["#94a3b8", "#3b82f6", "#0ea5e9", "#10b981", "#f59e0b"]
    bars2 = ax2.bar(m_names, counts, color=cols, edgecolor="#0f172a")
    ax2.set_ylim(0, max(counts) + 18)
    ax2.set_ylabel("Missed Small Persons Recovered (Instances)")
    ax2.set_title(f"Total Missed Small-Person Instances in K={budget} Images")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    for bar, c in zip(bars2, counts):
        ax2.text(bar.get_x() + bar.get_width() / 2.0, c + 2.0, str(c), ha="center", fontsize=9, fontweight="bold")

    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def _draw_error_examples(
    examples: list[tuple[str, str]],
    meta: dict[str, Any],
    pool_gt: dict[str, list[dict[str, Any]]],
    pool_preds: dict[str, list[dict[str, Any]]],
    pool_eval: dict[str, dict[str, Any]],
    out_path: Path,
) -> None:
    if not examples:
        return
    cols = 2
    rows = (len(examples) + 1) // 2
    fig, axes = plt.subplots(rows, cols, figsize=(12.5, 5.4 * rows), dpi=150)
    axes_flat = np.atleast_1d(axes).ravel()

    for ax, (tag, sid) in zip(axes_flat, examples):
        rec = meta[sid]
        with Image.open(IMAGES_DIR / rec["file_name"]) as im:
            ax.imshow(im.convert("RGB"))

        gt_boxes = pool_gt.get(sid, [])
        preds = [p for p in pool_preds.get(sid, []) if p["score"] >= DEFAULT_CONFIG.target_conf]
        missed = find_missed_small_persons(
            gt_boxes, preds, DEFAULT_CONFIG.target_conf, DEFAULT_CONFIG.iou_match
        )
        missed_coords = {tuple(m["bbox_xyxy"]) for m in missed}

        for g in gt_boxes:
            x1, y1, x2, y2 = g["bbox_xyxy"]
            is_ms = tuple(g["bbox_xyxy"]) in missed_coords
            ax.add_patch(
                patches.Rectangle(
                    (x1, y1),
                    x2 - x1,
                    y2 - y1,
                    fill=False,
                    edgecolor="#22c55e" if is_ms else "#eab308",
                    linestyle="-" if is_ms else "--",
                    linewidth=2.3 if is_ms else 1.1,
                )
            )
        for p in preds:
            x1, y1, x2, y2 = p["bbox_xyxy"]
            ax.add_patch(
                patches.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, edgecolor="#ef4444", linewidth=1.5)
            )

        info = pool_eval[sid]
        lic_short_map = {
            "Attribution License": "CC BY 2.0",
            "Attribution-ShareAlike License": "CC BY-SA 2.0",
            "Attribution-NonCommercial License": "CC BY-NC 2.0",
            "Attribution-NonCommercial-ShareAlike License": "CC BY-NC-SA 2.0",
        }
        short_lic = lic_short_map.get(rec["license_name"], rec["license_name"].replace(" License", ""))
        ax.set_title(
            f"{tag} | {sid}\nmissed_small={info['num_missed_small']}/{info['num_gt_person']} | {short_lic}",
            fontsize=9.5,
            fontweight="bold",
        )
        ax.axis("off")

    for ax in axes_flat[len(examples) :]:
        ax.axis("off")

    fig.suptitle(
        "Green solid: Missed small GT person (<32x32) | Yellow dashed: Other GT person | Red: SSDlite320 pred (>=0.30)",
        fontsize=10,
        y=0.985,
    )
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.96], h_pad=2.5)
    fig.savefig(out_path)
    plt.close(fig)

    # Also save individual high-res annotated case images for crisp slide inspection
    for idx_ex, (tag, sid) in enumerate(examples, start=1):
        rec = meta[sid]
        fig_s, ax_s = plt.subplots(figsize=(7.6, 5.2), dpi=150)
        with Image.open(IMAGES_DIR / rec["file_name"]) as im:
            ax_s.imshow(im.convert("RGB"))
        gt_boxes = pool_gt.get(sid, [])
        preds = [p for p in pool_preds.get(sid, []) if p["score"] >= DEFAULT_CONFIG.target_conf]
        missed = find_missed_small_persons(
            gt_boxes, preds, DEFAULT_CONFIG.target_conf, DEFAULT_CONFIG.iou_match
        )
        missed_coords = {tuple(m["bbox_xyxy"]) for m in missed}
        for g in gt_boxes:
            x1, y1, x2, y2 = g["bbox_xyxy"]
            is_ms = tuple(g["bbox_xyxy"]) in missed_coords
            ax_s.add_patch(
                patches.Rectangle(
                    (x1, y1),
                    x2 - x1,
                    y2 - y1,
                    fill=False,
                    edgecolor="#22c55e" if is_ms else "#eab308",
                    linestyle="-" if is_ms else "--",
                    linewidth=2.6 if is_ms else 1.3,
                )
            )
        for p in preds:
            x1, y1, x2, y2 = p["bbox_xyxy"]
            ax_s.add_patch(
                patches.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, edgecolor="#ef4444", linewidth=1.8)
            )
        info = pool_eval[sid]
        lic_short_map = {
            "Attribution License": "CC BY 2.0",
            "Attribution-ShareAlike License": "CC BY-SA 2.0",
            "Attribution-NonCommercial License": "CC BY-NC 2.0",
            "Attribution-NonCommercial-ShareAlike License": "CC BY-NC-SA 2.0",
        }
        short_lic = lic_short_map.get(rec["license_name"], rec["license_name"].replace(" License", ""))
        ax_s.set_title(
            f"{tag} | {sid} | missed_small={info['num_missed_small']}/{info['num_gt_person']} | {short_lic}",
            fontsize=10.5,
            fontweight="bold",
        )
        ax_s.axis("off")
        fig_s.tight_layout()
        fig_s.savefig(out_path.parent / f"case_{idx_ex}.png")
        plt.close(fig_s)


def write_submission_json(k: int) -> None:
    """Populate day16-codex-v1 submission.json."""
    payload = {
        "schema": "day16-codex-v1",
        "group_id": DEFAULT_CONFIG.group_id,
        "track": "A",
        "status": "completed",
        "protocol": {
            "pool": "coco-2017-val-seed16-n120",
            "evaluation_unit": "image",
            "baseline": {
                "name": "Chon ngau nhien (Random@20, seed=16; kiem chung on dinh 5 seeds 16..20)",
                "seed": DEFAULT_CONFIG.seed,
            },
            "proposed": {
                "name": "Small-Box Disagreement (SSDlite320 vs YOLO11m) + Ablation (CLIP, DINOv2 MaxSim, Hybrid Fusion)",
                "seed": None,
            },
            "split_rule": (
                "Lay mau ngau nhien co dinh seed=16 tu 5000 anh COCO 2017 validation hop le: "
                "tach 30 anh dev (4 anh loi mau) va 120 anh pool (0 cap trung pHash<=4 xuyen tap); "
                "tach nhan GT cua pool vao data/hidden_eval_gt.json theo quy trinh; "
                "kiem AST chi ra soat tham chieu truc tiep trong hai module, "
                "khong chung minh lich su truy cap hay khoa quyen he dieu hanh."
            ),
            "verification_rule": (
                "Chi mo data/hidden_eval_gt.json sau khi da chot danh sach K=20 anh; "
                "khop GT person nho (bbox_area < 1024 px2, iscrowd=0) voi du doan SSDlite320 "
                "tai nguong tin cay >= 0.30 va IoU >= 0.50."
            ),
            "k": k,
            "target_failure": (
                "Anh chua it nhat 1 doi tuong person kich thuoc nho (bbox_area < 32x32 = 1024 px2) "
                "ma Target Model torchvision SSDlite320 (conf >= 0.30, IoU >= 0.50) bo sot."
            ),
        },
    }
    SUBMISSION_JSON_PATH.write_bytes(json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Track A shortlists and generate submission evidence.")
    parser.add_argument("--k", type=int, default=DEFAULT_CONFIG.budget_k)
    parser.add_argument(
        "--metrics-only",
        action="store_true",
        help="Rebuild the submission and numeric evidence from saved inputs without redrawing figures.",
    )
    args = parser.parse_args()

    splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))
    meta = splits["images_meta"]
    pool_ids = set(splits["pool_sample_ids"])
    shortlists = json.loads(SHORTLISTS_PATH.read_text(encoding="utf-8"))
    if not 1 <= args.k <= len(pool_ids) or args.k != shortlists["budget_k"]:
        parser.error(f"--k must match the frozen shortlists' budget ({shortlists['budget_k']})")
    methods_dict = shortlists["methods"]
    shortlist_rows = {
        name: rows for name, rows in methods_dict.items() if name != "baseline_random_multi_seed"
    }
    shortlist_rows.update({
        f"random_seed_{seed}": rows for seed, rows in methods_dict["baseline_random_multi_seed"].items()
    })
    for name, rows in shortlist_rows.items():
        ids = {row["sample_id"] for row in rows}
        if len(rows) != args.k or len(ids) != args.k or not ids.issubset(pool_ids):
            parser.error(f"{name} must contain {args.k} distinct samples from the pool")

    pool_gt = json.loads(HIDDEN_EVAL_GT_PATH.read_text(encoding="utf-8"))
    pool_preds = json.loads(TARGET_PREDS_POOL_PATH.read_text(encoding="utf-8"))
    if set(pool_gt) != pool_ids or set(pool_preds) != pool_ids:
        parser.error("Evaluation labels and target predictions must cover the full frozen pool")

    pool_eval: dict[str, dict[str, Any]] = {}
    for sid, gt_boxes in pool_gt.items():
        preds = pool_preds.get(sid, [])
        missed = find_missed_small_persons(
            gt_boxes, preds, DEFAULT_CONFIG.target_conf, DEFAULT_CONFIG.iou_match
        )
        pool_eval[sid] = {
            "num_gt_person": len(gt_boxes),
            "num_small_gt": sum(1 for g in gt_boxes if g["is_small"]),
            "num_missed_small": len(missed),
            "is_target_error": len(missed) > 0,
        }

    total_pool = len(pool_eval)
    total_pool_errors = sum(1 for v in pool_eval.values() if v["is_target_error"])
    pool_base_rate_pct = round(100.0 * total_pool_errors / total_pool, 2)

    rand_multi_res = [
        evaluate_shortlist(items, pool_eval, meta, DEFAULT_CONFIG.phash_dedup_thresh)
        for items in methods_dict["baseline_random_multi_seed"].values()
    ]
    rand_hits = [r["hits"] for r in rand_multi_res]
    rand_rates = [r["hit_rate_pct"] for r in rand_multi_res]
    rand_multi_summary = {
        "seeds": list(methods_dict["baseline_random_multi_seed"].keys()),
        "hits_per_seed": rand_hits,
        "rates_pct_per_seed": rand_rates,
        "mean_hits": round(float(np.mean(rand_hits)), 2),
        "mean_hit_rate_pct": round(float(np.mean(rand_rates)), 2),
        "std_hit_rate_pct": round(float(np.std(rand_rates)), 2),
    }

    method_metrics: dict[str, Any] = {}
    for name, items in methods_dict.items():
        if name == "baseline_random_multi_seed":
            continue
        method_metrics[name] = evaluate_shortlist(items, pool_eval, meta, DEFAULT_CONFIG.phash_dedup_thresh)

    base16_pct = method_metrics["baseline_random_seed16"]["hit_rate_pct"]
    mean_base_pct = rand_multi_summary["mean_hit_rate_pct"]
    for res in method_metrics.values():
        res["diff_vs_random16_pp"] = round(res["hit_rate_pct"] - base16_pct, 2)
        res["diff_vs_random_mean_pp"] = round(res["hit_rate_pct"] - mean_base_pct, 2)
        res["ratio_vs_random16"] = round(res["hit_rate_pct"] / base16_pct, 2) if base16_pct > 0 else None
        res["ratio_vs_random_mean"] = round(res["hit_rate_pct"] / mean_base_pct, 2) if mean_base_pct > 0 else None

    # Select illustrative examples before writing any evidence so a missing
    # image in full mode does not leave a partially regenerated submission.
    prop_ids = [it["sample_id"] for it in methods_dict["proposed_small_box_disagreement"]]
    hyb_ids = [it["sample_id"] for it in methods_dict["hybrid_fusion_dedup"]]
    prop_set = set(prop_ids)
    deriv_ok = lambda sid: meta[sid]["license_id"] not in {3, 6}

    true_hits = [sid for sid in prop_ids if pool_eval[sid]["is_target_error"] and deriv_ok(sid)]
    prop_fa = [sid for sid in prop_ids if not pool_eval[sid]["is_target_error"] and deriv_ok(sid)]
    hyb_fa = [sid for sid in hyb_ids if not pool_eval[sid]["is_target_error"] and deriv_ok(sid)]
    missed_prop = [sid for sid, inf in pool_eval.items() if inf["is_target_error"] and sid not in prop_set and deriv_ok(sid)]

    examples: list[tuple[str, str]] = [("True Hit (Proposed)", sid) for sid in true_hits[:2]]
    if prop_fa:
        examples.append(("False Alarm (Proposed)", prop_fa[0]))
    elif hyb_fa:
        examples.append(("False Alarm (Hybrid)", hyb_fa[0]))
    if missed_prop:
        examples.append(("Missed by Proposed", missed_prop[0]))
    elif hyb_fa and prop_fa:
        examples.append(("False Alarm (Hybrid CLIP)", hyb_fa[0]))

    if not args.metrics_only:
        missing = [
            meta[sid]["file_name"] for _, sid in examples
            if not (IMAGES_DIR / meta[sid]["file_name"]).is_file()
        ]
        if missing:
            parser.error(
                f"Missing {len(missing)} example images in {IMAGES_DIR}. "
                "Use --metrics-only to replay evaluation from the saved inputs."
            )
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Write grader-compliant evidence/selected.csv (baseline + proposed)
    ref_str = "evidence/per_image_eval.csv;evidence/figures/error_analysis_examples.png"
    with SELECTED_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "rank", "sample_id", "verified", "reference"], lineterminator="\n")
        writer.writeheader()
        for label, key in [("baseline", "baseline_random_seed16"), ("proposed", "proposed_small_box_disagreement")]:
            for rank, item in enumerate(methods_dict[key], start=1):
                sid = item["sample_id"]
                writer.writerow(
                    {
                        "method": label,
                        "rank": rank,
                        "sample_id": sid,
                        "verified": "true" if pool_eval[sid]["is_target_error"] else "false",
                        "reference": ref_str,
                    }
                )

    # 2. Write evidence/ablation_selected.csv
    with ABLATION_SELECTED_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "rank", "sample_id", "score", "verified", "num_missed_small"], lineterminator="\n")
        writer.writeheader()
        for key, items in methods_dict.items():
            if key == "baseline_random_multi_seed":
                continue
            for rank, item in enumerate(items, start=1):
                sid = item["sample_id"]
                writer.writerow(
                    {
                        "method": key,
                        "rank": rank,
                        "sample_id": sid,
                        "score": "" if item["score"] is None else item["score"],
                        "verified": "true" if pool_eval[sid]["is_target_error"] else "false",
                        "num_missed_small": pool_eval[sid]["num_missed_small"],
                    }
                )

    # 3. Write evidence/ablation_table.csv
    with ABLATION_TABLE_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "method",
            "hits",
            "k",
            "hit_rate_pct",
            "missed_small_persons_found",
            "unique_phash_clusters",
            "diff_vs_random16_pp",
            "diff_vs_random_mean_pp",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for key, res in method_metrics.items():
            writer.writerow({"method": key, **{fn: res[fn] for fn in fieldnames if fn != "method"}})

    # 4. Write evidence/per_image_eval.csv
    method_sets = {k: {it["sample_id"] for it in v} for k, v in methods_dict.items() if k != "baseline_random_multi_seed"}
    with PER_IMAGE_EVAL_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "sample_id",
            "group_id",
            "share_allowed",
            "is_target_error",
            "num_gt_person",
            "num_small_gt",
            "num_missed_small",
        ] + [f"picked_{k}" for k in method_sets]
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for sid, info in pool_eval.items():
            row = {
                "sample_id": sid,
                "group_id": meta[sid]["group_id"],
                "share_allowed": meta[sid]["share_allowed"],
                "is_target_error": "true" if info["is_target_error"] else "false",
                "num_gt_person": info["num_gt_person"],
                "num_small_gt": info["num_small_gt"],
                "num_missed_small": info["num_missed_small"],
            }
            for k in method_sets:
                row[f"picked_{k}"] = "true" if sid in method_sets[k] else "false"
            writer.writerow(row)

    summary = {
        "group_id": DEFAULT_CONFIG.group_id,
        "pool_size": total_pool,
        "pool_target_error_images": total_pool_errors,
        "pool_base_rate_pct": pool_base_rate_pct,
        "budget_k": args.k,
        "seed_error_ids": shortlists["seed_error_ids"],
        "random_multi_seed_summary": rand_multi_summary,
        "method_metrics": method_metrics,
        "illustrative_examples": [
            {
                "label": lbl,
                "sample_id": sid,
                "license_name": meta[sid]["license_name"],
                "license_url": meta[sid]["license_url"],
                "num_missed_small": pool_eval[sid]["num_missed_small"],
                "num_gt_person": pool_eval[sid]["num_gt_person"],
            }
            for lbl, sid in examples
        ],
    }
    ABLATION_SUMMARY_JSON_PATH.write_bytes(json.dumps(summary, indent=2).encode("utf-8"))
    write_submission_json(args.k)

    if not args.metrics_only:
        _draw_comparison_bar(summary, FIGURES_DIR / "comparison_bar.png")
        _draw_seed_and_recall_chart(summary, FIGURES_DIR / "ablation_seed_stability.png")
        _draw_error_examples(examples, meta, pool_gt, pool_preds, pool_eval, FIGURES_DIR / "error_analysis_examples.png")

    print(f"[evaluate] Pool base rate: {total_pool_errors}/{total_pool} ({pool_base_rate_pct:.2f}%)")
    print(f"[evaluate] Baseline Random@{args.k} (seed=16): {method_metrics['baseline_random_seed16']['hits']}/{args.k} ({base16_pct:.2f}%)")
    print(f"[evaluate] Baseline Random@{args.k} (5-seed mean): {rand_multi_summary['mean_hits']}/{args.k} ({mean_base_pct:.2f}% ± {rand_multi_summary['std_hit_rate_pct']:.2f}%)")
    proposed = method_metrics["proposed_small_box_disagreement"]
    print(f"[evaluate] Proposed Small-Box Disagreement: {proposed['hits']}/{args.k} ({proposed['hit_rate_pct']:.2f}%)")


if __name__ == "__main__":
    main()
