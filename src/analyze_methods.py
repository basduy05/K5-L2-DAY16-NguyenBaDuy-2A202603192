"""Phân tích SAU đánh giá cho phần PoC (Nguyễn Đức Cường): tín hiệu nào tạo ra từng ảnh trong top-K.

Chỉ chạy sau `python -m src.evaluate` vì cần evidence/per_image_eval.csv (nhãn đã mở).
Không được import từ target_model.py / methods.py, nên không ảnh hưởng tính mù nhãn khi chọn.

Đầu ra:
  evidence/method_signal_breakdown.csv  top-K của Proposed: rank, score, tầng tín hiệu, đúng/sai
  evidence/hybrid_vs_proposed_swap.csv  các ảnh khác nhau giữa Hybrid và Proposed
"""

from __future__ import annotations

import csv
import json

import pandas as pd

from src.config import (
    AUX_PREDS_POOL_PATH,
    DEFAULT_CONFIG,
    EVIDENCE_DIR,
    PER_IMAGE_EVAL_CSV_PATH,
    SHORTLISTS_PATH,
    TARGET_PREDS_POOL_PATH,
)
from src.geometry import compute_iou_matrix

BREAKDOWN_CSV = EVIDENCE_DIR / "method_signal_breakdown.csv"
SWAP_CSV = EVIDENCE_DIR / "hybrid_vs_proposed_swap.csv"


def signal_tier(sid: str, target: dict, aux: dict) -> tuple[str, int]:
    """Trả về (tầng tín hiệu, số box nhỏ của Aux không khớp Target) cho một ảnh."""
    c = DEFAULT_CONFIG
    a_small = [p for p in aux.get(sid, []) if p["score"] >= c.aux_conf and p["bbox_area"] < c.small_area_px2]
    if not a_small:
        return "fallback_target_uncertainty", 0
    t_boxes = [p["bbox_xyxy"] for p in target.get(sid, []) if p["score"] >= c.target_conf]
    if not t_boxes:
        return "disagreement", len(a_small)
    iou = compute_iou_matrix([p["bbox_xyxy"] for p in a_small], t_boxes).max(axis=1)
    n = int((iou < c.iou_match).sum())
    return ("disagreement" if n else "aux_all_matched"), n


def main() -> None:
    sl = json.loads(SHORTLISTS_PATH.read_text(encoding="utf-8"))["methods"]
    target = json.loads(TARGET_PREDS_POOL_PATH.read_text(encoding="utf-8"))
    aux = json.loads(AUX_PREDS_POOL_PATH.read_text(encoding="utf-8"))
    pie = pd.read_csv(PER_IMAGE_EVAL_CSV_PATH).set_index("sample_id")
    truth = pie["is_target_error"].astype(bool).to_dict()

    # 1) Top-K của Proposed theo tầng tín hiệu
    rows = []
    for rank, it in enumerate(sl["proposed_small_box_disagreement"], 1):
        tier, n_unmatched = signal_tier(it["sample_id"], target, aux)
        rows.append({"rank": rank, "sample_id": it["sample_id"], "score": it["score"], "signal_tier": tier,
                     "aux_unmatched_small": n_unmatched, "verified": str(truth[it["sample_id"]]).lower(),
                     "num_missed_small": int(pie.loc[it["sample_id"], "num_missed_small"])})
    with BREAKDOWN_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    bd = pd.DataFrame(rows)
    print("[analyze] Proposed top-K theo tầng tín hiệu:")
    for tier, g in bd.groupby("signal_tier"):
        print(f"  {tier:30s} {(g.verified == 'true').sum()}/{len(g)} đúng (rank {g['rank'].min()}–{g['rank'].max()})")

    # Toàn pool: tín hiệu bất đồng phủ được bao nhiêu ảnh lỗi
    pool_ids = list(truth)
    tiers = {sid: signal_tier(sid, target, aux)[0] for sid in pool_ids}
    dis = [s for s in pool_ids if tiers[s] == "disagreement"]
    n_err = sum(truth.values())
    print(f"  Toàn pool: {len(dis)}/{len(pool_ids)} ảnh có bất đồng > 0, trong đó {sum(truth[s] for s in dis)} ảnh lỗi;"
          f" phủ {sum(truth[s] for s in dis)}/{n_err} ảnh lỗi của pool")

    # 2) Hybrid so với Proposed
    P = [it["sample_id"] for it in sl["proposed_small_box_disagreement"]]
    H = [it["sample_id"] for it in sl["hybrid_fusion_dedup"]]
    swap = [{"change": "added_by_hybrid", "sample_id": s, "rank_in_hybrid": H.index(s) + 1,
             "verified": str(truth[s]).lower()} for s in H if s not in P]
    swap += [{"change": "dropped_by_hybrid", "sample_id": s, "rank_in_proposed": P.index(s) + 1,
              "verified": str(truth[s]).lower()} for s in P if s not in H]
    with SWAP_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["change", "sample_id", "rank_in_hybrid", "rank_in_proposed", "verified"])
        w.writeheader(); w.writerows(swap)
    add = [r for r in swap if r["change"] == "added_by_hybrid"]
    drop = [r for r in swap if r["change"] == "dropped_by_hybrid"]
    print(f"[analyze] Hybrid đổi {len(add)} ảnh so với Proposed: thêm {sum(r['verified'] == 'true' for r in add)} đúng /"
          f" {len(add)}; bỏ {sum(r['verified'] == 'true' for r in drop)} đúng / {len(drop)}")
    print(f"[analyze] Đã ghi {BREAKDOWN_CSV.name}, {SWAP_CSV.name}")


if __name__ == "__main__":
    main()
