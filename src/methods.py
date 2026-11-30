"""Blind candidate_pool selection methods (zero access to hidden pool GT)."""

from __future__ import annotations

import argparse
import json
import random
from typing import Any

import imagehash
import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModel, CLIPModel, CLIPProcessor

from src.config import (
    CACHE_DIR,
    DEFAULT_CONFIG,
    DEV_GT_PATH,
    IMAGES_DIR,
    OUTPUTS_DIR,
    SHORTLISTS_PATH,
)
from src.geometry import compute_iou_matrix
from src.target_model import ensure_predictions, extract_seed_errors, load_split_records


def _l2_normalize(mat: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    return (mat / np.where(norms > 1e-12, norms, 1.0)).astype(np.float32)


def extract_image_embeddings(
    records: list[dict[str, Any]], backend: str = "clip", batch_size: int = 16
) -> np.ndarray:
    """Extract and cache L2-normalized image embeddings."""
    cache_file = CACHE_DIR / f"embeddings_{backend}_{len(records)}.npz"
    ids = [r["sample_id"] for r in records]
    if cache_file.exists():
        cached = np.load(cache_file, allow_pickle=False)
        if cached["ids"].tolist() == ids:
            return cached["embeddings"]

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    if backend == "clip":
        processor = CLIPProcessor.from_pretrained(DEFAULT_CONFIG.clip_model_id)
        model = CLIPModel.from_pretrained(DEFAULT_CONFIG.clip_model_id)
    elif backend == "dino":
        processor = AutoImageProcessor.from_pretrained(DEFAULT_CONFIG.dino_model_id)
        model = AutoModel.from_pretrained(DEFAULT_CONFIG.dino_model_id)
    else:
        raise ValueError(f"Unsupported backend: {backend}")

    model.eval()
    vecs: list[np.ndarray] = []
    with torch.no_grad():
        for start in range(0, len(records), batch_size):
            batch = records[start : start + batch_size]
            imgs = [Image.open(IMAGES_DIR / r["file_name"]).convert("RGB") for r in batch]
            inputs = processor(images=imgs, return_tensors="pt")
            if backend == "clip":
                feats = model.get_image_features(**inputs)
                if not isinstance(feats, torch.Tensor):
                    feats = feats.pooler_output
            else:
                feats = model(**inputs).last_hidden_state[:, 0, :]
            vecs.append(feats.cpu().numpy())
            for im in imgs:
                im.close()

    emb = _l2_normalize(np.vstack(vecs))
    np.savez_compressed(cache_file, ids=np.asarray(ids), embeddings=emb)
    return emb


def select_random(pool_ids: list[str], k: int, seed: int) -> list[str]:
    """Uniform random selection baseline under fixed budget k."""
    return random.Random(seed).sample(pool_ids, k)


def score_embedding_maxsim(E_pool: np.ndarray, E_seed: np.ndarray) -> np.ndarray:
    """Slide 58 cosine max-similarity: (E_pool @ E_seed.T).max(axis=1)."""
    if len(E_seed) == 0:
        return np.zeros(len(E_pool), dtype=np.float32)
    return (E_pool @ E_seed.T).max(axis=1).astype(np.float32)


def score_small_disagreement(
    pool_records: list[dict[str, Any]],
    target_preds: dict[str, list[dict[str, Any]]],
    aux_preds: dict[str, list[dict[str, Any]]],
    target_conf: float = DEFAULT_CONFIG.target_conf,
    aux_conf: float = DEFAULT_CONFIG.aux_conf,
    iou_match: float = DEFAULT_CONFIG.iou_match,
    small_area_px2: float = DEFAULT_CONFIG.small_area_px2,
) -> np.ndarray:
    """Score pool images by unmatched small-person detections between Aux and Target.

    Hai tầng tín hiệu (giữ nguyên hành vi đã khóa, chỉ ghi rõ để giải thích khi phản biện):
      1. Tầng chính, bất đồng: nếu Aux (YOLO11m) có box person nhỏ (score >= aux_conf,
         area < small_area_px2), điểm = tổng score các box nhỏ đó không khớp box Target
         >= target_conf (IoU < iou_match). Bằng 0 nếu mọi box nhỏ của Aux đều đã khớp.
      2. Tầng dự phòng, độ không chắc của Target: nếu Aux KHÔNG có box nhỏ nào, điểm =
         0.05 * tổng score các box person nhỏ của SSDlite có score trong [0.10, target_conf).
         Lưu ý: ảnh có rất nhiều box score thấp có thể đạt ~0.47, CHỒNG LẤN với tầng 1
         (ví dụ coco-val-225670 ở rank 18 lấy điểm từ tầng này, không phải từ YOLO11m).
    Xem `python -m src.analyze_methods` để biết ảnh nào trong top-K lấy điểm từ tầng nào.
    """
    scores = np.zeros(len(pool_records), dtype=np.float32)
    for idx, rec in enumerate(pool_records):
        sid = rec["sample_id"]
        t_boxes = [p for p in target_preds.get(sid, []) if p["score"] >= target_conf]
        a_small = [
            p
            for p in aux_preds.get(sid, [])
            if p["score"] >= aux_conf and p["bbox_area"] < small_area_px2
        ]
        if not a_small:
            sub = [
                p["score"]
                for p in target_preds.get(sid, [])
                if 0.10 <= p["score"] < target_conf and p["bbox_area"] < small_area_px2
            ]
            scores[idx] = 0.05 * sum(sub)
            continue

        if not t_boxes:
            scores[idx] = float(sum(p["score"] for p in a_small))
            continue

        iou = compute_iou_matrix([p["bbox_xyxy"] for p in a_small], [p["bbox_xyxy"] for p in t_boxes])
        max_iou = iou.max(axis=1)
        scores[idx] = float(sum(p["score"] for p, m in zip(a_small, max_iou) if float(m) < iou_match))
    return scores


def _minmax_norm(arr: np.ndarray) -> np.ndarray:
    lo, hi = float(arr.min()), float(arr.max())
    if hi - lo < 1e-12:
        return np.zeros_like(arr, dtype=np.float32)
    return ((arr - lo) / (hi - lo)).astype(np.float32)


def select_top_k(pool_ids: list[str], scores: np.ndarray, k: int) -> list[dict[str, Any]]:
    """Deterministic top-k ranked selection returning sample_id and score."""
    order = sorted(range(len(pool_ids)), key=lambda i: (-float(scores[i]), pool_ids[i]))
    return [{"sample_id": pool_ids[i], "score": round(float(scores[i]), 4)} for i in order[:k]]


def select_with_phash_dedup(
    pool_records: list[dict[str, Any]],
    scores: np.ndarray,
    k: int,
    phash_thresh: int = DEFAULT_CONFIG.phash_dedup_thresh,
) -> list[dict[str, Any]]:
    """Greedy top-k selection filtering near-duplicate pHash images."""
    order = sorted(
        range(len(pool_records)),
        key=lambda i: (-float(scores[i]), pool_records[i]["sample_id"]),
    )
    selected: list[dict[str, Any]] = []
    selected_hashes: list[imagehash.ImageHash] = []
    skipped: list[dict[str, Any]] = []

    for idx in order:
        rec = pool_records[idx]
        item = {"sample_id": rec["sample_id"], "score": round(float(scores[idx]), 4)}
        h = imagehash.hex_to_hash(str(rec["phash"]))
        if not any(int(h - sh) <= phash_thresh for sh in selected_hashes):
            selected.append(item)
            selected_hashes.append(h)
            if len(selected) == k:
                break
        else:
            skipped.append(item)

    if len(selected) < k:
        selected.extend(skipped[: k - len(selected)])
    return selected


def run_all_methods(k: int = DEFAULT_CONFIG.budget_k, seed: int = DEFAULT_CONFIG.seed) -> dict[str, Any]:
    """Run Baseline, Primary Proposed, and Ablation methods strictly without pool GT."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    dev_records = load_split_records("dev")
    pool_records = load_split_records("pool")
    pool_ids = [r["sample_id"] for r in pool_records]

    dev_preds, pool_target_preds, pool_aux_preds = ensure_predictions()
    dev_gt = json.loads(DEV_GT_PATH.read_text(encoding="utf-8"))
    seed_errors = extract_seed_errors(dev_gt, dev_preds)
    seed_error_ids = set(seed_errors.keys())
    seed_error_records = [r for r in dev_records if r["sample_id"] in seed_error_ids]

    E_pool_clip = extract_image_embeddings(pool_records, backend="clip")
    E_seed_clip = extract_image_embeddings(seed_error_records, backend="clip")
    clip_scores = score_embedding_maxsim(E_pool_clip, E_seed_clip)

    E_pool_dino = extract_image_embeddings(pool_records, backend="dino")
    E_seed_dino = extract_image_embeddings(seed_error_records, backend="dino")
    dino_scores = score_embedding_maxsim(E_pool_dino, E_seed_dino)

    dis_scores = score_small_disagreement(pool_records, pool_target_preds, pool_aux_preds)
    alpha = DEFAULT_CONFIG.fusion_alpha
    hybrid_scores = alpha * _minmax_norm(clip_scores) + (1.0 - alpha) * _minmax_norm(dis_scores)

    payload: dict[str, Any] = {
        "budget_k": k,
        "seed": seed,
        "seed_error_ids": sorted(seed_error_ids),
        "methods": {
            "baseline_random_seed16": [
                {"sample_id": sid, "score": None} for sid in select_random(pool_ids, k, seed=seed)
            ],
            "baseline_random_multi_seed": {
                str(s): [{"sample_id": sid, "score": None} for sid in select_random(pool_ids, k, seed=s)]
                for s in DEFAULT_CONFIG.random_eval_seeds
            },
            "embedding_maxsim_clip": select_top_k(pool_ids, clip_scores, k),
            "embedding_maxsim_dino": select_top_k(pool_ids, dino_scores, k),
            "proposed_small_box_disagreement": select_top_k(pool_ids, dis_scores, k),
            "hybrid_fusion_dedup": select_with_phash_dedup(pool_records, hybrid_scores, k),
        },
    }
    SHORTLISTS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"[methods] Saved ranked shortlists (K={k}) -> {SHORTLISTS_PATH}")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Day 16 Track A selection methods.")
    parser.add_argument("--seed", type=int, default=DEFAULT_CONFIG.seed)
    parser.add_argument("--k", type=int, default=DEFAULT_CONFIG.budget_k)
    args = parser.parse_args()
    run_all_methods(k=args.k, seed=args.seed)


if __name__ == "__main__":
    main()
