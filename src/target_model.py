"""Run Target detector (SSDlite320) and Auxiliary detector (YOLO11m) on raw images."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import torch
from PIL import Image
from torchvision.models.detection import (
    SSDLite320_MobileNet_V3_Large_Weights,
    ssdlite320_mobilenet_v3_large,
)
from torchvision.transforms.functional import to_tensor
from ultralytics import YOLO

from src.config import (
    AUX_PREDS_POOL_PATH,
    DEFAULT_CONFIG,
    DEV_GT_PATH,
    FALLBACK_YOLO_WEIGHTS,
    IMAGES_DIR,
    OUTPUTS_DIR,
    SPLITS_PATH,
    SUBMISSION_ROOT,
    TARGET_PREDS_DEV_PATH,
    TARGET_PREDS_POOL_PATH,
    TV_PERSON_LABEL_ID,
    YOLO_PERSON_CLASS_ID,
)
from src.geometry import find_missed_small_persons


def load_split_records(role: str) -> list[dict[str, Any]]:
    """Load non-GT image metadata records for role ('dev' or 'pool')."""
    splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))
    ids = splits["dev_sample_ids"] if role == "dev" else splits["pool_sample_ids"]
    meta = splits["images_meta"]
    return [{"sample_id": sid, **meta[sid]} for sid in ids]


def _format_box(xyxy: list[float], score: float) -> dict[str, Any]:
    x1, y1, x2, y2 = [float(v) for v in xyxy]
    area = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    return {
        "bbox_xyxy": [round(x1, 2), round(y1, 2), round(x2, 2), round(y2, 2)],
        "score": round(float(score), 4),
        "bbox_area": round(area, 2),
    }


def run_ssdlite320(records: list[dict[str, Any]], conf_floor: float = 0.05) -> dict[str, list[dict[str, Any]]]:
    """Run torchvision SSDlite320 MobileNetV3 detector and extract person boxes."""
    model = ssdlite320_mobilenet_v3_large(weights=SSDLite320_MobileNet_V3_Large_Weights.DEFAULT)
    model.eval()
    results: dict[str, list[dict[str, Any]]] = {}
    with torch.no_grad():
        for rec in records:
            with Image.open(IMAGES_DIR / rec["file_name"]) as im:
                tensor = to_tensor(im.convert("RGB"))
            out = model([tensor])[0]
            results[rec["sample_id"]] = [
                _format_box(b, s)
                for b, lbl, s in zip(
                    out["boxes"].cpu().tolist(),
                    out["labels"].cpu().tolist(),
                    out["scores"].cpu().tolist(),
                )
                if int(lbl) == TV_PERSON_LABEL_ID and float(s) >= conf_floor
            ]
    return results


def run_yolo_aux(
    records: list[dict[str, Any]], weights_path: Path, conf_floor: float = 0.15
) -> dict[str, list[dict[str, Any]]]:
    """Run auxiliary YOLO detector on raw images."""
    model = YOLO(str(weights_path))
    paths = [str(IMAGES_DIR / rec["file_name"]) for rec in records]
    preds_iter = model.predict(
        source=paths,
        conf=conf_floor,
        classes=[YOLO_PERSON_CLASS_ID],
        imgsz=640,
        verbose=False,
        device="cpu",
    )
    results: dict[str, list[dict[str, Any]]] = {}
    for rec, res in zip(records, preds_iter):
        boxes = res.boxes.xyxy.cpu().tolist() if res.boxes is not None else []
        scores = res.boxes.conf.cpu().tolist() if res.boxes is not None else []
        results[rec["sample_id"]] = [_format_box(b, s) for b, s in zip(boxes, scores)]
    return results


def extract_seed_errors(
    dev_gt: dict[str, list[dict[str, Any]]],
    dev_preds: dict[str, list[dict[str, Any]]],
    conf_thresh: float = DEFAULT_CONFIG.target_conf,
    iou_thresh: float = DEFAULT_CONFIG.iou_match,
) -> dict[str, list[dict[str, Any]]]:
    """Return dev images where Target Model missed >=1 small person."""
    return {
        sid: missed
        for sid, gt in dev_gt.items()
        if (missed := find_missed_small_persons(gt, dev_preds.get(sid, []), conf_thresh, iou_thresh))
    }


def ensure_predictions() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Run or load cached Target (dev+pool) and Auxiliary (pool) predictions."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    dev_records = load_split_records("dev")
    pool_records = load_split_records("pool")

    if TARGET_PREDS_DEV_PATH.exists():
        dev_preds = json.loads(TARGET_PREDS_DEV_PATH.read_text(encoding="utf-8"))
    else:
        dev_preds = run_ssdlite320(dev_records)
        TARGET_PREDS_DEV_PATH.write_text(json.dumps(dev_preds, indent=2), encoding="utf-8")

    if TARGET_PREDS_POOL_PATH.exists():
        pool_preds = json.loads(TARGET_PREDS_POOL_PATH.read_text(encoding="utf-8"))
    else:
        pool_preds = run_ssdlite320(pool_records)
        TARGET_PREDS_POOL_PATH.write_text(json.dumps(pool_preds, indent=2), encoding="utf-8")

    if AUX_PREDS_POOL_PATH.exists():
        aux_preds = json.loads(AUX_PREDS_POOL_PATH.read_text(encoding="utf-8"))
    else:
        # Luôn dùng YOLO11m như protocol đã khóa. Trước đây máy không có file weights sẽ âm thầm
        # rơi về yolo11n.pt (model khác) -> số liệu không tái lập. Nay nếu không có bản local,
        # truyền tên "yolo11m.pt" để ultralytics tự tải đúng bản v8.4.0 release.
        local_w = SUBMISSION_ROOT / "yolo11m.pt"
        weights = local_w if local_w.exists() else (FALLBACK_YOLO_WEIGHTS if FALLBACK_YOLO_WEIGHTS.exists() else Path("yolo11m.pt"))
        print(f"[target_model] Auxiliary detector weights: {weights}")
        aux_preds = run_yolo_aux(pool_records, weights)
        AUX_PREDS_POOL_PATH.write_text(json.dumps(aux_preds, indent=2), encoding="utf-8")

    return dev_preds, pool_preds, aux_preds


if __name__ == "__main__":
    dp, _, _ = ensure_predictions()
    dgt = json.loads(DEV_GT_PATH.read_text(encoding="utf-8"))
    errs = extract_seed_errors(dgt, dp)
    print(f"[target_model] dev target-error images: {len(errs)}/{len(dgt)}")
