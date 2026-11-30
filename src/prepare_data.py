"""Prepare COCO 2017 validation subset, day16-codex-v1 data_manifest.csv, and isolated splits."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import shutil
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import imagehash
from PIL import Image

from src.config import (
    CACHE_DIR,
    COCO_ANN_URL,
    COCO_PERSON_CATEGORY_ID,
    DATA_DIR,
    DEFAULT_CONFIG,
    DEV_GT_PATH,
    FALLBACK_CACHE_DIR,
    FALLBACK_IMAGES_DIR,
    HIDDEN_EVAL_GT_PATH,
    IMAGES_DIR,
    MANIFEST_CSV_PATH,
    SPLITS_PATH,
)


def make_sample_id(coco_id: int) -> str:
    """Canonical sample_id linking data_manifest.csv and evidence tables."""
    return f"coco-val-{int(coco_id):06d}"


def share_policy_for_license(license_id: int) -> str:
    """Map COCO Creative Commons license ID to day16-codex-v1 share_allowed flag."""
    if license_id in {4, 5, 7, 8}:
        return "yes"
    if license_id in {1, 2}:
        return "review"
    return "no"


def download_file(url: str, dest: Path, timeout: int = 30) -> Path:
    """Download a remote file atomically if not already present."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    tmp_path = dest.with_suffix(dest.suffix + ".part")
    # The original COCO metadata uses HTTP and its HTTPS image hostname can
    # have a certificate mismatch. Use the same official bucket over valid TLS.
    parts = urlsplit(url)
    if parts.hostname == "images.cocodataset.org":
        url = "https://s3.amazonaws.com/images.cocodataset.org" + parts.path
    req = urllib.request.Request(url, headers={"User-Agent": "AutoCVAT-Day16-TrackA/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp, tmp_path.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            out.write(chunk)
    tmp_path.replace(dest)
    return dest


def ensure_coco_annotations(cache_dir: Path) -> Path:
    """Locate or download instances_val2017.json."""
    ann_json = cache_dir / "instances_val2017.json"
    if ann_json.exists() and ann_json.stat().st_size > 0:
        return ann_json

    fallback_json = FALLBACK_CACHE_DIR / "instances_val2017.json"
    if fallback_json.exists() and fallback_json.stat().st_size > 0:
        cache_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fallback_json, ann_json)
        return ann_json

    zip_path = cache_dir / "annotations_trainval2017.zip"
    download_file(COCO_ANN_URL, zip_path, timeout=120)
    with zipfile.ZipFile(zip_path, "r") as zf:
        with zf.open("annotations/instances_val2017.json") as src, ann_json.open("wb") as dst:
            while True:
                chunk = src.read(1024 * 512)
                if not chunk:
                    break
                dst.write(chunk)
    return ann_json


def _prepare_one_image(img_meta: dict[str, Any], images_dir: Path) -> tuple[int, str, str]:
    """Ensure image exists locally and return (coco_id, phash_hex, sha256_hex)."""
    dest = images_dir / img_meta["file_name"]
    if not (dest.exists() and dest.stat().st_size > 0):
        fallback_img = FALLBACK_IMAGES_DIR / img_meta["file_name"]
        if fallback_img.exists() and fallback_img.stat().st_size > 0:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(fallback_img, dest)
        else:
            download_file(img_meta["coco_url"], dest, timeout=30)

    raw_bytes = dest.read_bytes()
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    with Image.open(dest) as im:
        if im.size != (int(img_meta["width"]), int(img_meta["height"])):
            raise ValueError(f"Image dimensions do not match COCO metadata: {dest.name}")
        phash_hex = str(imagehash.phash(im.convert("RGB")))
    return int(img_meta["id"]), phash_hex, sha256_hex


def assign_scene_groups(
    coco_ids: list[int], phashes: dict[int, str], thresh: int = DEFAULT_CONFIG.phash_dedup_thresh
) -> dict[int, str]:
    """Assign heuristic pHash clusters; these are not verified scene identities.

    The legacy 'scene-' IDs are retained to match the existing team artifacts.
    """
    hashes = {i: imagehash.hex_to_hash(phashes[i]) for i in coco_ids}
    clusters: list[tuple[str, imagehash.ImageHash]] = []
    group_map: dict[int, str] = {}
    for cid in coco_ids:
        h = hashes[cid]
        assigned = None
        for gid, rep_h in clusters:
            if int(h - rep_h) <= thresh:
                assigned = gid
                break
        if assigned is None:
            assigned = f"scene-{len(clusters) + 1:03d}"
            clusters.append((assigned, h))
        group_map[cid] = assigned
    return group_map


def build_person_annotations(
    annotations: list[dict[str, Any]],
    selected_ids: set[int],
    small_area_px2: float,
) -> dict[str, list[dict[str, Any]]]:
    """Group non-crowd COCO person bboxes keyed by canonical sample_id."""
    grouped: dict[str, list[dict[str, Any]]] = {make_sample_id(i): [] for i in sorted(selected_ids)}
    for ann in annotations:
        img_id = int(ann["image_id"])
        if img_id not in selected_ids:
            continue
        if int(ann.get("category_id", -1)) != COCO_PERSON_CATEGORY_ID:
            continue
        if int(ann.get("iscrowd", 0)) == 1:
            continue
        x, y, w, h = [float(v) for v in ann["bbox"]]
        if w < 2.0 or h < 2.0:
            continue
        bbox_area = w * h
        grouped[make_sample_id(img_id)].append(
            {
                "bbox_xyxy": [round(x, 2), round(y, 2), round(x + w, 2), round(y + h, 2)],
                "bbox_area": round(bbox_area, 2),
                "is_small": bbox_area < small_area_px2,
            }
        )
    return grouped


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Track A dataset and day16-codex-v1 manifest.")
    parser.add_argument("--seed", type=int, default=DEFAULT_CONFIG.seed)
    parser.add_argument("--total", type=int, default=DEFAULT_CONFIG.total_images)
    parser.add_argument("--dev-size", type=int, default=DEFAULT_CONFIG.dev_size)
    args = parser.parse_args()
    if args.total <= 0 or not 0 < args.dev_size < args.total:
        parser.error("Require total > 0 and 0 < dev-size < total")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    ann_json = ensure_coco_annotations(CACHE_DIR)
    with ann_json.open("r", encoding="utf-8") as f:
        coco = json.load(f)

    licenses_by_id = {int(lic["id"]): lic for lic in coco.get("licenses", [])}
    valid_images = [
        img
        for img in sorted(coco.get("images", []), key=lambda x: int(x["id"]))
        if int(img.get("license", -1)) in licenses_by_id
        and licenses_by_id[int(img["license"])].get("url", "").startswith("http")
        and img.get("coco_url", "").startswith("http")
        and int(img.get("width", 0)) > 0
        and int(img.get("height", 0)) > 0
    ]

    sampled = random.Random(args.seed).sample(valid_images, args.total)

    phashes: dict[int, str] = {}
    checksums: dict[int, str] = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(_prepare_one_image, img, IMAGES_DIR) for img in sampled]
        for fut in as_completed(futures):
            cid, ph, sh = fut.result()
            phashes[cid] = ph
            checksums[cid] = sh

    dev_imgs = sampled[: args.dev_size]
    pool_imgs = sampled[args.dev_size :]
    all_cids = [int(img["id"]) for img in sampled]
    group_map = assign_scene_groups(all_cids, phashes)

    # Check cross-split near-duplicates (pHash <= 4)
    dev_hashes = {int(i["id"]): imagehash.hex_to_hash(phashes[int(i["id"])]) for i in dev_imgs}
    pool_hashes = {int(i["id"]): imagehash.hex_to_hash(phashes[int(i["id"])]) for i in pool_imgs}
    near_dups = [
        {"dev_id": make_sample_id(di), "pool_id": make_sample_id(pi), "phash_dist": int(dh - ph)}
        for di, dh in dev_hashes.items()
        for pi, ph in pool_hashes.items()
        if int(dh - ph) <= 4
    ]
    if near_dups:
        raise ValueError(
            "Cross-split near-duplicates found; do not export an independent dev/pool split. "
            "Group the related samples and agree a new split before rerunning selection."
        )

    # Write exact 16-column day16-codex-v1 data_manifest.csv
    fieldnames = [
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
    with MANIFEST_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for role_name, subset in [("dev", dev_imgs), ("pool", pool_imgs)]:
            for img in subset:
                cid = int(img["id"])
                lid = int(img["license"])
                lic = licenses_by_id[lid]
                writer.writerow(
                    {
                        "sample_id": make_sample_id(cid),
                        "source_name": "COCO-2017-Val",
                        "source_url": img["coco_url"],
                        "source_version": "2017-val",
                        "source_item_id": str(cid),
                        "access_date": DEFAULT_CONFIG.access_date,
                        "license_ref": f"{lic['name']} ({lic['url']})",
                        "rights_status": "allowed",
                        "approved_use": "lab",
                        "rights_checked_on": DEFAULT_CONFIG.access_date,
                        "rights_checked_by": DEFAULT_CONFIG.rights_checked_by,
                        "share_allowed": share_policy_for_license(lid),
                        "transformations": "none",
                        "checksum": f"sha256:{checksums[cid]}",
                        "role": role_name,
                        "group_id": group_map[cid],
                    }
                )

    dev_sample_ids = [make_sample_id(int(img["id"])) for img in dev_imgs]
    pool_sample_ids = [make_sample_id(int(img["id"])) for img in pool_imgs]
    images_meta = {
        make_sample_id(int(img["id"])): {
            "coco_id": int(img["id"]),
            "file_name": img["file_name"],
            "width": int(img["width"]),
            "height": int(img["height"]),
            "license_id": int(img["license"]),
            "license_name": licenses_by_id[int(img["license"])]["name"],
            "license_url": licenses_by_id[int(img["license"])]["url"],
            "share_allowed": share_policy_for_license(int(img["license"])),
            "phash": phashes[int(img["id"])],
            "group_id": group_map[int(img["id"])],
            "role": "dev" if make_sample_id(int(img["id"])) in set(dev_sample_ids) else "pool",
        }
        for img in sampled
    }

    SPLITS_PATH.write_text(
        json.dumps(
            {
                "source": "COCO 2017 validation",
                "seed": args.seed,
                "total_images": args.total,
                "dev_size": len(dev_sample_ids),
                "pool_size": len(pool_sample_ids),
                "dev_sample_ids": dev_sample_ids,
                "pool_sample_ids": pool_sample_ids,
                "cross_split_near_duplicates": near_dups,
                "images_meta": images_meta,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    all_gt = build_person_annotations(
        coco.get("annotations", []),
        {int(i["id"]) for i in sampled},
        DEFAULT_CONFIG.small_area_px2,
    )
    DEV_GT_PATH.write_text(
        json.dumps({sid: all_gt[sid] for sid in dev_sample_ids}, indent=2),
        encoding="utf-8",
    )
    HIDDEN_EVAL_GT_PATH.write_text(
        json.dumps({sid: all_gt[sid] for sid in pool_sample_ids}, indent=2),
        encoding="utf-8",
    )
    print(
        f"[prepare_data] Ready: manifest={MANIFEST_CSV_PATH.name} ({args.total} rows), "
        f"dev={len(dev_sample_ids)}, pool={len(pool_sample_ids)}, cross_split_near_dups={len(near_dups)}"
    )


if __name__ == "__main__":
    main()
