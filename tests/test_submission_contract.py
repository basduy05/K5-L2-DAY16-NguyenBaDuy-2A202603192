"""Automated contract, license, budget, and zero-leakage tests for Day 16 Track A."""

from __future__ import annotations

import ast
import json

import pandas as pd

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
)


def test_no_leakage_in_selection_modules() -> None:
    """Target inference and selection modules must never reference hidden_eval_gt."""
    forbidden = {"HIDDEN_EVAL_GT_PATH", "hidden_eval_gt"}
    for rel in ["src/target_model.py", "src/methods.py"]:
        text = (SUBMISSION_ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(text)
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        assert not (names & forbidden), f"Forbidden GT reference in {rel}"
        for tok in forbidden:
            assert tok not in text, f"Forbidden token {tok} in {rel}"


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


def test_selected_csv_contract() -> None:
    """evidence/selected.csv must contain K baseline + K proposed rows strictly in pool."""
    df_man = pd.read_csv(MANIFEST_CSV_PATH)
    pool_ids = set(df_man[df_man["role"] == "pool"]["sample_id"])

    df_sel = pd.read_csv(SELECTED_CSV_PATH, dtype=str)
    assert list(df_sel.columns) == ["method", "rank", "sample_id", "verified", "reference"]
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
