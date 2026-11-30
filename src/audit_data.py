"""Audit the frozen team dataset without changing IDs, splits or selection results.

Owned handoff: Hoang Nhat Anh, 2A202603183. This audit reads hidden GT only
to verify its exported partition, never to compute candidate selection scores.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import platform
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import imagehash
from PIL import Image

from src.config import DEFAULT_CONFIG, SUBMISSION_ROOT, CACHE_DIR, IMAGES_DIR
from src.prepare_data import build_person_annotations, make_sample_id, share_policy_for_license

MANIFEST_COLUMNS = "sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id".split(",")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def csv_write(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online-credits", action="store_true", help="Resolve authors/licenses of the four existing illustrations using Flickr oEmbed")
    parser.add_argument("--out", type=Path, default=SUBMISSION_ROOT / "contributions/2A202603183/evidence")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    splits = read(SUBMISSION_ROOT / "data/splits.json")
    with (SUBMISSION_ROOT / "data_manifest.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == MANIFEST_COLUMNS
        rows = list(reader)
    assert len(rows) == 150 and len({r["sample_id"] for r in rows}) == 150
    meta = splits["images_meta"]
    dev, pool = splits["dev_sample_ids"], splits["pool_sample_ids"]
    assert len(dev) == 30 and len(pool) == 120 and not set(dev) & set(pool)
    source = CACHE_DIR / "instances_val2017.json"
    if not source.exists():
        raise FileNotFoundError("Restore .cache/instances_val2017.json using prepare_data before this audit")
    coco = read(source)
    licenses = {lic["id"]: lic for lic in coco["licenses"]}
    source_images = {im["id"]: im for im in coco["images"]}
    eligible = [im for im in sorted(coco["images"], key=lambda im: int(im["id"]))
                if int(im.get("license", -1)) in licenses and licenses[int(im["license"])].get("url", "").startswith("http")
                and im.get("coco_url", "").startswith("http") and im.get("width", 0) > 0 and im.get("height", 0) > 0]
    expected_ids = [make_sample_id(im["id"]) for im in random.Random(16).sample(eligible, 150)]
    assert expected_ids == dev + pool
    image_checks = []
    for row in rows:
        sid = row["sample_id"]
        info = meta[sid]
        original = source_images[int(row["source_item_id"])]
        assert info["license_id"] == original["license"]
        assert info["license_url"] == licenses[original["license"]]["url"]
        assert row["share_allowed"] == share_policy_for_license(original["license"])
        assert info["role"] == row["role"] == ("dev" if sid in set(dev) else "pool")
        path = IMAGES_DIR / info["file_name"]
        assert path.exists(), str(path)
        actual = digest(path)
        assert row["checksum"] == "sha256:" + actual, sid
        with Image.open(path) as im:
            assert im.size == (info["width"], info["height"]), sid
            assert str(imagehash.phash(im.convert("RGB"))) == info["phash"], sid
        image_checks.append({"sample_id": sid, "sha256": actual, "phash": info["phash"],
                             "width": info["width"], "height": info["height"], "status": "pass"})
    cross = []
    minimum = 64
    for d in dev:
        for p in pool:
            distance = int(imagehash.hex_to_hash(meta[d]["phash"]) - imagehash.hex_to_hash(meta[p]["phash"]))
            minimum = min(minimum, distance)
            if distance <= 4:
                cross.append({"dev": d, "pool": p, "distance": distance})
    assert not cross
    expected_gt = build_person_annotations(coco["annotations"], {v["coco_id"] for v in meta.values()}, DEFAULT_CONFIG.small_area_px2)
    for role, ids, filename in [("dev", dev, "dev_gt.json"), ("pool", pool, "hidden_eval_gt.json")]:
        actual = read(SUBMISSION_ROOT / "data" / filename)
        assert set(actual) == set(ids)
        assert actual == {sid: expected_gt[sid] for sid in ids}, role
    static_modules = []
    for rel in ["src/target_model.py", "src/methods.py"]:
        text = (SUBMISSION_ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(text)
        tokens = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name)]
        assert "HIDDEN_EVAL_GT_PATH" not in tokens and "hidden_eval_gt" not in text
        static_modules.append(rel)
    selected = read(SUBMISSION_ROOT / "outputs/shortlists.json")
    protected_files = ["data_manifest.csv", "data/splits.json", "data/dev_gt.json", "data/hidden_eval_gt.json",
                       "outputs/shortlists.json", "outputs/target_preds_dev.json", "outputs/target_preds_pool.json",
                       "outputs/aux_preds_pool.json", "evidence/selected.csv", "submission.json"]
    license_rows = [{"license_id": lid, "license_name": licenses[lid]["name"], "license_url": licenses[lid]["url"],
                     "images": count, "share_allowed_policy": share_policy_for_license(lid)}
                    for lid, count in sorted(Counter(v["license_id"] for v in meta.values()).items())]
    examples = read(SUBMISSION_ROOT / "evidence/ablation_summary.json")["illustrative_examples"]
    rights_rows = []
    for example in examples:
        sid = example["sample_id"]
        info = meta[sid]
        image = source_images[info["coco_id"]]
        row = {"sample_id": sid, "coco_id": info["coco_id"], "coco_license_id": info["license_id"],
               "license_url": info["license_url"], "share_allowed_policy": info["share_allowed"],
               "no_derivatives": info["license_id"] in {3, 6}, "original_flickr_url": image.get("flickr_url", ""),
               "author_name": "", "author_url": "", "source_page": "", "title": "",
               "current_license_id": "", "current_license_url": "", "live_status": "not_requested"}
        assert not row["no_derivatives"]
        if args.online_credits:
            try:
                url = "https://www.flickr.com/services/oembed/?" + urlencode({"url": image["flickr_url"], "format": "json"})
                with urlopen(url, timeout=25) as response:
                    data = json.load(response)
                row.update(author_name=data.get("author_name", ""), author_url=data.get("author_url", ""),
                           source_page=data.get("web_page", ""), title=data.get("title", ""),
                           current_license_id=str(data.get("license_id", "")), current_license_url=data.get("license_url", ""))
                row["live_status"] = "same_license" if str(info["license_id"]) == row["current_license_id"] else "changed_review"
            except Exception as exc:
                row["live_status"] = f"unresolved: {type(exc).__name__}"
        rights_rows.append(row)
    report = {
        "member": "Hoàng Nhật Anh", "student_id": "2A202603183", "team": "A-005",
        "checked_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
        "source_annotations_sha256": digest(source), "source_image_count": len(eligible),
        "seed": 16, "sampling_matches_original": True, "total_images": len(rows), "dev": len(dev), "pool": len(pool),
        "manifest_exact_columns": len(MANIFEST_COLUMNS), "sha256_pass": len(image_checks), "phash_pass": len(image_checks),
        "dimensions_pass": len(image_checks), "gt_export_matches_official_annotations": True,
        "cross_split_pairs_checked": len(dev)*len(pool), "cross_split_near_duplicates_le4": len(cross),
        "minimum_cross_split_phash_distance": minimum, "share_allowed_counts": dict(Counter(r["share_allowed"] for r in rows)),
        "static_no_hidden_gt_reference_modules": static_modules,
        "shortlist_ids_are_pool": all(it["sample_id"] in set(pool) for method, items in selected["methods"].items()
                                    if method != "baseline_random_multi_seed" for it in items),
        "artifact_sha256": {name: digest(SUBMISSION_ROOT / name) for name in protected_files},
        "limitations": ["pHash clusters are not verified independent scene identities; legacy scene-* IDs retained",
                        "hidden_eval_gt.json is separated by convention; no filesystem access lock is asserted",
                        "static source checks and current file hashes do not prove original selection/evaluation chronology",
                        "audit does not rerun detectors or CLIP/DINO embeddings",
                        "share_allowed is the project's review policy, not blanket legal or commercial permission"],
    }
    (args.out / "data_audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_write(args.out / "image_integrity.csv", image_checks)
    csv_write(args.out / "license_summary.csv", license_rows)
    csv_write(args.out / "illustrative_rights.csv", rights_rows)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
