#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
download_models.py — fetch the official MediaPipe Pose Landmarker model locally.

License: Apache-2.0 (Google AI Edge / MediaPipe). The model runs fully on-device;
nothing is sent to any server at inference time. This script only downloads the
model file once into the project.

Fails safe: if there is no internet / the URL is blocked, it prints a clear
message with the URL so you can download it manually. It never crashes the tool.

Usage:
  python tools/validation/download_models.py            # downloads 'full'
  python tools/validation/download_models.py --variant lite   # lite/full/heavy
"""
from __future__ import annotations
import argparse
import os
import sys
import urllib.request

BASE = "https://storage.googleapis.com/mediapipe-models/pose_landmarker"
URLS = {
    "lite":  f"{BASE}/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task",
    "full":  f"{BASE}/pose_landmarker_full/float16/latest/pose_landmarker_full.task",
    "heavy": f"{BASE}/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task",
}
HERE = os.path.dirname(os.path.abspath(__file__))
DEST_DIR = os.path.join(HERE, "models", "mediapipe")


def download(variant="full"):
    url = URLS.get(variant)
    if not url:
        print(f"[!] unknown variant '{variant}'. choose: {', '.join(URLS)}")
        return False
    os.makedirs(DEST_DIR, exist_ok=True)
    # canonical filename the tool looks for is always pose_landmarker_full.task
    dest = os.path.join(DEST_DIR, f"pose_landmarker_{variant}.task")
    canonical = os.path.join(DEST_DIR, "pose_landmarker_full.task")
    print(f"[*] downloading {variant} model ...\n    {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "harekatban-validation"})
        with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
            f.write(r.read())
    except Exception as e:
        print("[!] دانلود مدل ناموفق بود (اینترنت/دسترسی محدود است).")
        print(f"    خطا: {e}")
        print("    لطفاً فایل مدل را دستی دانلود کن و در این مسیر بگذار:")
        print(f"      {canonical}")
        print(f"    آدرس دانلود:\n      {url}")
        return False
    if variant != "full" and not os.path.exists(canonical):
        try:
            import shutil
            shutil.copyfile(dest, canonical)
        except Exception:
            pass
    size = os.path.getsize(dest) / 1e6
    print(f"[+] saved: {dest}  ({size:.1f} MB)")
    if os.path.exists(canonical):
        print(f"[+] tool will use: {canonical}")
    return True


def main():
    ap = argparse.ArgumentParser(description="Download MediaPipe Pose Landmarker model (Apache-2.0, on-device).")
    ap.add_argument("--variant", default="full", choices=list(URLS))
    args = ap.parse_args()
    ok = download(args.variant)
    sys.exit(0 if ok else 0)  # exit 0 even on failure: never break a pipeline


if __name__ == "__main__":
    main()
