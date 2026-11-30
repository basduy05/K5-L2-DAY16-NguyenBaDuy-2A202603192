"""Automated contract, license metadata, budget, and direct GT-reference checks for Day 16 Track A."""

from __future__ import annotations

import ast
import json
import hashlib
import re

import pandas as pd
import imagehash
from PIL import Image

from src.config import (
    ABLATION_SUMMARY_JSON_PATH,
    DEFAULT_CONFIG,
    DEV_GT_PATH,
    HIDDEN_EVAL_GT_PATH,
    MANIFEST_CSV_PATH,
    SELECTED_CSV_PATH,
    SPLITS_PATH,
    SUBMISSION_JSON_PATH,
    SUBMISSION_ROOT,
    IMAGES_DIR,
)


def test_no_leakage_in_selection_modules() -> None:
    """Check direct GT references in two modules; this does not attest access history."""
    forbidden = {"HIDDEN_EVAL_GT_PATH", "hidden_eval_gt"}
    for rel in ["src/target_model.py", "src/methods.py"]:
        text = (SUBMISSION_ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(text)
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        assert not (names & forbidden), f"Forbidden GT reference in {rel}"
        for tok in forbidden:
            assert tok not in text, f"Forbidden token {tok} in {rel}"
        # Also catch direct path literals even if a different variable is used.
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                assert "hidden_eval_gt.json" not in node.value.replace("\\", "/"), rel


def test_submission_json_schema() -> None:
    """submission.json must obey day16-codex-v1 schema and track A."""
    data = json.loads(SUBMISSION_JSON_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "day16-codex-v1"
    assert data["track"] == "A"
    assert data["status"] == "completed"
    assert data["group_id"]
    proto = data["protocol"]
    assert proto["k"] == DEFAULT_CONFIG.budget_k
    assert proto["evaluation_unit"] == "image"
    assert proto["target_failure"]


def test_data_manifest_csv_contract() -> None:
    """data_manifest.csv must match exact 16-column schema with valid licenses & disjoint roles."""
    expected_cols = [
        "sample_id",
        "source_name",
        "source_url",
        "source_version",
        "source_item_id",
        "access_date",
        "license_ref",
        "rights_status",
        "approved_use",
        "rights_checked_on",
        "rights_checked_by",
        "share_allowed",
        "transformations",
        "checksum",
        "role",
        "group_id",
    ]
    df = pd.read_csv(MANIFEST_CSV_PATH)
    assert list(df.columns) == expected_cols
    assert len(df) == DEFAULT_CONFIG.total_images
    assert df["sample_id"].nunique() == DEFAULT_CONFIG.total_images
    assert (df["rights_status"] == "allowed").all()
    assert df["checksum"].astype(str).str.startswith("sha256:").all()
    assert all(re.fullmatch(r"sha256:[0-9a-f]{64}", value) for value in df["checksum"])
    assert set(df["share_allowed"]).issubset({"yes", "no", "review"})

    dev_ids = set(df[df["role"] == "dev"]["sample_id"])
    pool_ids = set(df[df["role"] == "pool"]["sample_id"])
    assert len(dev_ids) == DEFAULT_CONFIG.dev_size
    assert len(pool_ids) == DEFAULT_CONFIG.total_images - DEFAULT_CONFIG.dev_size
    assert dev_ids.isdisjoint(pool_ids)

    dev_gt = json.loads(DEV_GT_PATH.read_text(encoding="utf-8"))
    hidden_gt = json.loads(HIDDEN_EVAL_GT_PATH.read_text(encoding="utf-8"))
    assert set(dev_gt.keys()) == dev_ids
    assert set(hidden_gt.keys()) == pool_ids
    splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))
    assert set(splits["dev_sample_ids"]) == dev_ids
    assert set(splits["pool_sample_ids"]) == pool_ids
    meta = splits["images_meta"]
    assert set(meta) == dev_ids | pool_ids
    # Recompute rather than trusting the saved empty near-duplicate list.
    for dev_id in dev_ids:
        for pool_id in pool_ids:
            distance = imagehash.hex_to_hash(meta[dev_id]["phash"]) - imagehash.hex_to_hash(meta[pool_id]["phash"])
            assert int(distance) > 4, (dev_id, pool_id, int(distance))
    # Source images are intentionally absent from Git. When restored locally,
    # verify every file rather than accepting a checksum-shaped string.
    if IMAGES_DIR.exists():
        for row in df.to_dict("records"):
            info = meta[row["sample_id"]]
            path = IMAGES_DIR / info["file_name"]
            assert path.is_file(), str(path)
            assert "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest() == row["checksum"]
            with Image.open(path) as im:
                assert im.size == (info["width"], info["height"])
                assert str(imagehash.phash(im.convert("RGB"))) == info["phash"]


def test_selected_csv_contract() -> None:
    """evidence/selected.csv must contain K baseline + K proposed rows strictly in pool."""
    df_man = pd.read_csv(MANIFEST_CSV_PATH)
    pool_ids = set(df_man[df_man["role"] == "pool"]["sample_id"])

    df_sel = pd.read_csv(SELECTED_CSV_PATH, dtype=str)
    assert list(df_sel.columns) == ["method", "rank", "sample_id", "verified", "reference"]
    assert len(df_sel) == 2 * DEFAULT_CONFIG.budget_k
    assert set(df_sel["method"]) == {"baseline", "proposed"}
    for m in ["baseline", "proposed"]:
        sub = df_sel[df_sel["method"] == m]
        assert len(sub) == DEFAULT_CONFIG.budget_k
        assert list(sub["rank"].astype(int)) == list(range(1, DEFAULT_CONFIG.budget_k + 1))
        assert sub["sample_id"].nunique() == DEFAULT_CONFIG.budget_k
        assert set(sub["sample_id"]).issubset(pool_ids)
        assert set(sub["verified"]).issubset({"true", "false"})


def test_ablation_illustrative_licenses() -> None:
    """Illustrative images shared in figures must not violate NoDerivs (license 3 or 6)."""
    splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))
    meta = splits["images_meta"]
    summary = json.loads(ABLATION_SUMMARY_JSON_PATH.read_text(encoding="utf-8"))
    assert len(summary["illustrative_examples"]) >= 3
    for ex in summary["illustrative_examples"]:
        assert meta[ex["sample_id"]]["license_id"] not in {3, 6}
        assert meta[ex["sample_id"]]["license_url"].startswith("http")
        assert meta[ex["sample_id"]]["share_allowed"] in {"yes", "review"}
