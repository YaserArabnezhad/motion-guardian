# -*- coding: utf-8 -*-
"""
pdf_export.py — OPTIONAL print-to-PDF of the existing Persian/RTL HTML reports.

The HTML report is the single source of truth; the PDF is just a printable copy
of that same report. Uses a headless Chrome/Chromium/Edge if one is installed.
FAILS SAFE: if no browser is found (or printing fails), returns False and the
caller keeps the HTML — no crash, no heavy mandatory dependency.

Persian/RTL is preserved because the PDF is rendered by the browser engine from
the same HTML (with system-font fallback if the CDN font can't load offline).
"""
from __future__ import annotations
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

# common macOS application paths (checked first)
MAC_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
]
# names to look for on PATH (Linux / other)
PATH_NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
              "chrome", "microsoft-edge", "msedge", "brave-browser"]


def find_browser():
    """Return path to a Chromium-family browser, or None."""
    env = os.environ.get("HAREKAT_PDF_BROWSER")
    if env and os.path.exists(env):
        return env
    for p in MAC_PATHS:
        if os.path.exists(p):
            return p
    for name in PATH_NAMES:
        w = shutil.which(name)
        if w:
            return w
    return None


def export_html_to_pdf(html_path, pdf_path, timeout=90):
    """Render an HTML file to PDF via headless browser. Returns True on success."""
    browser = find_browser()
    if not browser:
        return False
    html_path = os.path.abspath(str(html_path))
    pdf_path = os.path.abspath(str(pdf_path))
    if not os.path.exists(html_path):
        return False
    url = Path(html_path).as_uri()  # handles spaces / unicode safely

    # try several flag sets for cross-version compatibility
    flag_sets = [
        ["--headless=new", "--no-pdf-header-footer"],
        ["--headless", "--no-pdf-header-footer"],
        ["--headless=new"],
        ["--headless"],
    ]
    for flags in flag_sets:
        with tempfile.TemporaryDirectory() as ud:
            cmd = [browser, *flags, "--disable-gpu", "--no-sandbox", "--no-first-run",
                   f"--user-data-dir={ud}", "--virtual-time-budget=10000",
                   f"--print-to-pdf={pdf_path}", url]
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=timeout)
            except Exception:
                continue
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            return True
    return False
