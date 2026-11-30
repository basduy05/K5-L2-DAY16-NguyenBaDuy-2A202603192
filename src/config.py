"""Locked protocol parameters and paths for Day 16 Track A submission."""

from dataclasses import dataclass
from pathlib import Path

SUBMISSION_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = SUBMISSION_ROOT / "data"
CACHE_DIR = SUBMISSION_ROOT / ".cache"
IMAGES_DIR = DATA_DIR / "raw_subset"
EVIDENCE_DIR = SUBMISSION_ROOT / "evidence"
FIGURES_DIR = EVIDENCE_DIR / "figures"
OUTPUTS_DIR = SUBMISSION_ROOT / "outputs"

SUBMISSION_JSON_PATH = SUBMISSION_ROOT / "submission.json"
MANIFEST_CSV_PATH = SUBMISSION_ROOT / "data_manifest.csv"
SELECTED_CSV_PATH = EVIDENCE_DIR / "selected.csv"
ABLATION_SELECTED_CSV_PATH = EVIDENCE_DIR / "ablation_selected.csv"
ABLATION_TABLE_CSV_PATH = EVIDENCE_DIR / "ablation_table.csv"
ABLATION_SUMMARY_JSON_PATH = EVIDENCE_DIR / "ablation_summary.json"
PER_IMAGE_EVAL_CSV_PATH = EVIDENCE_DIR / "per_image_eval.csv"

SPLITS_PATH = DATA_DIR / "splits.json"
DEV_GT_PATH = DATA_DIR / "dev_gt.json"
HIDDEN_EVAL_GT_PATH = DATA_DIR / "hidden_eval_gt.json"

TARGET_PREDS_DEV_PATH = OUTPUTS_DIR / "target_preds_dev.json"
TARGET_PREDS_POOL_PATH = OUTPUTS_DIR / "target_preds_pool.json"
AUX_PREDS_POOL_PATH = OUTPUTS_DIR / "aux_preds_pool.json"
SHORTLISTS_PATH = OUTPUTS_DIR / "shortlists.json"

# Optional local caches from sibling AutoCVAT workspace to avoid redundant downloads
AUTOCVAT_ROOT = Path(r"C:\Users\basduy05\Downloads\VINAI\autotools\AutoCVAT")
FALLBACK_CACHE_DIR = AUTOCVAT_ROOT / "day16_poc" / ".cache"
FALLBACK_IMAGES_DIR = AUTOCVAT_ROOT / "day16_poc" / "data" / "raw_subset"
FALLBACK_YOLO_WEIGHTS = AUTOCVAT_ROOT / "yolo11m.pt"

COCO_ANN_URL = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
COCO_PERSON_CATEGORY_ID = 1
TV_PERSON_LABEL_ID = 1
YOLO_PERSON_CLASS_ID = 0


@dataclass(frozen=True)
class ProtocolConfig:
    """Immutable experiment protocol locked prior to evaluation."""

    group_id: str = "A-005"
    access_date: str = "2026-11-30"
    rights_checked_by: str = "Nhom A-005 (Crack The Egg)"
    seed: int = 16
    total_images: int = 150
    dev_size: int = 30
    budget_k: int = 20
    small_area_px2: float = 1024.0  # 32 x 32 px
    target_conf: float = 0.30
    aux_conf: float = 0.35
    iou_match: float = 0.50
    phash_dedup_thresh: int = 6
    fusion_alpha: float = 0.50
    random_eval_seeds: tuple[int, ...] = (16, 17, 18, 19, 20)
    clip_model_id: str = "openai/clip-vit-base-patch32"
    dino_model_id: str = "facebook/dinov2-small"


DEFAULT_CONFIG = ProtocolConfig()
