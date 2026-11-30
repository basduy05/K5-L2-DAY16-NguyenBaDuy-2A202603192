"""Shared bounding-box geometry helpers for matching GT and predictions."""

from __future__ import annotations

import numpy as np


def compute_iou_matrix(boxes_a: list[list[float]], boxes_b: list[list[float]]) -> np.ndarray:
    """Compute pairwise IoU matrix of shape (len(boxes_a), len(boxes_b)) for xyxy boxes."""
    if not boxes_a or not boxes_b:
        return np.zeros((len(boxes_a), len(boxes_b)), dtype=np.float32)

    a = np.asarray(boxes_a, dtype=np.float32)
    b = np.asarray(boxes_b, dtype=np.float32)

    x1 = np.maximum(a[:, None, 0], b[None, :, 0])
    y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2])
    y2 = np.minimum(a[:, None, 3], b[None, :, 3])

    inter = np.maximum(0.0, x2 - x1) * np.maximum(0.0, y2 - y1)
    area_a = np.maximum(0.0, a[:, 2] - a[:, 0]) * np.maximum(0.0, a[:, 3] - a[:, 1])
    area_b = np.maximum(0.0, b[:, 2] - b[:, 0]) * np.maximum(0.0, b[:, 3] - b[:, 1])
    union = area_a[:, None] + area_b[None, :] - inter
    return np.where(union > 0.0, inter / union, 0.0)


def find_missed_small_persons(
    gt_boxes: list[dict],
    pred_boxes: list[dict],
    conf_thresh: float,
    iou_thresh: float,
) -> list[dict]:
    """Return small GT person boxes with no matched prediction >= conf_thresh."""
    small_gt = [g for g in gt_boxes if g.get("is_small")]
    if not small_gt:
        return []

    kept_preds = [p["bbox_xyxy"] for p in pred_boxes if p["score"] >= conf_thresh]
    if not kept_preds:
        return small_gt

    iou = compute_iou_matrix([g["bbox_xyxy"] for g in small_gt], kept_preds)
    max_iou = iou.max(axis=1)
    return [g for g, m in zip(small_gt, max_iou) if float(m) < iou_thresh]
