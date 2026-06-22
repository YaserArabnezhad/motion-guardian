# -*- coding: utf-8 -*-
"""
fa_text.py — render shaped, RTL Persian text onto OpenCV (BGR) frames.

cv2.putText cannot shape/lay-out Arabic-script text, so Persian overlay text is
drawn with Pillow + arabic_reshaper + python-bidi using a Persian TTF font.

EVERYTHING here is optional and FAILS SAFE: if Pillow / arabic_reshaper /
python-bidi or a Persian font are missing, available() returns False and the
caller falls back to a short ASCII overlay. The tool always runs.

Provide a font via (first match wins):
  - env var HAREKAT_FA_FONT=/path/to/Vazirmatn-Regular.ttf
  - tools/validation/fonts/*.ttf   (drop Vazirmatn here)
  - common system locations (Noto Naskh Arabic, Vazirmatn, Arial Unicode)
"""
from __future__ import annotations
import os
import glob

_STATE = {"checked": False, "ok": False, "font": None}


def _find_font():
    cands = [os.environ.get("HAREKAT_FA_FONT")]
    here = os.path.dirname(os.path.abspath(__file__))
    cands += sorted(glob.glob(os.path.join(here, "fonts", "*.ttf")))
    cands += sorted(glob.glob(os.path.join(here, "fonts", "*.otf")))
    cands += [
        "/usr/share/fonts/truetype/vazirmatn/Vazirmatn-Regular.ttf",
        "/Library/Fonts/Vazirmatn-Regular.ttf",
        os.path.expanduser("~/Library/Fonts/Vazirmatn-Regular.ttf"),
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
        "/Library/Fonts/Arial Unicode.ms",
    ]
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def available():
    if _STATE["checked"]:
        return _STATE["ok"]
    _STATE["checked"] = True
    try:
        import PIL  # noqa
        import arabic_reshaper  # noqa
        from bidi.algorithm import get_display  # noqa
        font = _find_font()
        if font:
            _STATE["ok"] = True
            _STATE["font"] = font
    except Exception:
        _STATE["ok"] = False
    return _STATE["ok"]


def _shape(text):
    import arabic_reshaper
    from bidi.algorithm import get_display
    return get_display(arabic_reshaper.reshape(str(text)))


def draw_lines(img_bgr, lines, top=8, right_margin=12, size=18, line_h=24):
    """lines: list of (text, (b,g,r)). Right-aligned (RTL). Returns True on success."""
    if not available():
        return False
    try:
        import numpy as np
        from PIL import Image, ImageDraw, ImageFont
        img = Image.fromarray(img_bgr[:, :, ::-1].copy())  # BGR -> RGB
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype(_STATE["font"], size)
        x_right = img.width - right_margin
        y = top
        for text, (b, g, r) in lines:
            shaped = _shape(text)
            w = draw.textlength(shaped, font=font)
            draw.text((x_right - w, y), shaped, font=font, fill=(r, g, b))
            y += line_h
        img_bgr[:, :] = np.array(img)[:, :, ::-1]  # RGB -> BGR
        return True
    except Exception:
        return False


def draw_banner(img_bgr, text, color_bgr, y_from_bottom=40, size=22):
    """Centered banner text. Returns True on success (rectangle is drawn by caller)."""
    if not available():
        return False
    try:
        import numpy as np
        from PIL import Image, ImageDraw, ImageFont
        img = Image.fromarray(img_bgr[:, :, ::-1].copy())
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype(_STATE["font"], size)
        shaped = _shape(text)
        w = draw.textlength(shaped, font=font)
        draw.text(((img.width - w) / 2, img.height - y_from_bottom),
                  shaped, font=font, fill=(255, 255, 255))
        img_bgr[:, :] = np.array(img)[:, :, ::-1]
        return True
    except Exception:
        return False
