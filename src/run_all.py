"""Chạy lại toàn bộ pipeline Track A bằng 1 lệnh: `python -m src.run_all`.

Thứ tự: prepare_data -> methods (khóa shortlist, mù nhãn pool) -> evaluate (mở nhãn) -> analyze_methods -> pytest.
  --fresh  xóa prediction/embedding cache để chạy lại SSDlite320, YOLO11m, CLIP, DINOv2 từ đầu (CPU ~5–10 phút).
  --skip-data  bỏ qua bước tải dữ liệu nếu data/raw_subset đã đủ ảnh.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time

from src.config import (
    AUX_PREDS_POOL_PATH,
    CACHE_DIR,
    DEFAULT_CONFIG,
    SUBMISSION_ROOT,
    TARGET_PREDS_DEV_PATH,
    TARGET_PREDS_POOL_PATH,
)


def step(name: str, args: list[str]) -> None:
    t0 = time.time()
    print(f"\n=== [{name}] {' '.join(args)}", flush=True)
    rc = subprocess.call([sys.executable, *args], cwd=SUBMISSION_ROOT)
    if rc != 0:
        sys.exit(f"[run_all] Bước '{name}' lỗi (exit {rc}). Dừng pipeline.")
    print(f"=== [{name}] xong sau {time.time() - t0:.1f}s", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--skip-data", action="store_true")
    a = ap.parse_args()
    c = DEFAULT_CONFIG

    if a.fresh:
        for p in [TARGET_PREDS_DEV_PATH, TARGET_PREDS_POOL_PATH, AUX_PREDS_POOL_PATH, *CACHE_DIR.glob("embeddings_*.npz")]:
            p.unlink(missing_ok=True)
        print("[run_all] --fresh: đã xóa prediction và embedding cache")

    import json
    from src.config import IMAGES_DIR, SPLITS_PATH
    meta = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))["images_meta"] if SPLITS_PATH.exists() else {}
    missing = [m["file_name"] for m in meta.values() if not (IMAGES_DIR / m["file_name"]).exists()]
    if a.skip_data and (missing or not meta):
        print(f"[run_all] --skip-data bị bỏ qua: thiếu {len(missing) if meta else 'toàn bộ'} ảnh trong {IMAGES_DIR.name}/")
    if not a.skip_data or missing or not meta:
        step("prepare_data", ["-m", "src.prepare_data", "--seed", str(c.seed), "--total", str(c.total_images),
                              "--dev-size", str(c.dev_size)])
    step("methods", ["-m", "src.methods", "--seed", str(c.seed), "--k", str(c.budget_k)])
    step("evaluate", ["-m", "src.evaluate", "--k", str(c.budget_k)])
    step("analyze_methods", ["-m", "src.analyze_methods"])
    step("pytest", ["-m", "pytest", "-q", "tests/test_submission_contract.py"])
    print("\n[run_all] Hoàn tất. Kết quả: evidence/ablation_table.csv, evidence/selected.csv, submission.json")


if __name__ == "__main__":
    main()
