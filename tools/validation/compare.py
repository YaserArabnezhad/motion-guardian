# -*- coding: utf-8 -*-
"""
compare.py — run the SAME pipeline with the legacy backend and the landmarker
backend over the test videos and produce a Persian/RTL comparison report.

Does NOT change validation logic, rule_ids, schema, or the existing reports.
Output: outputs/validation_reports/backend_comparison.{html,json}
"""
from __future__ import annotations
import os
import glob
import statistics as stats

import metrics as M
import report_writer as RW

LM_IDX = [M.L_SH, M.R_SH, M.L_EL, M.R_EL, M.L_WR, M.R_WR, M.L_HIP, M.R_HIP,
          M.L_KN, M.R_KN, M.L_AN, M.R_AN, M.L_FT, M.R_FT, M.L_EAR, M.R_EAR]
VIDEO_EXTS = (".mp4", ".mov", ".avi", ".mkv", ".m4v")
IMPLEMENTED = ("RC-ELB-01", "RC-DWELL-01", "RC-HIP-01", "RC-HIP-01b", "RC-FOOT-01")


def _frame_stats(fd):
    lm = fd["landmarks"]
    vis = [lm[i][2] for i in LM_IDX if i in lm]
    mean_vis = sum(vis) / len(vis) if vis else 0.0
    full = (len(vis) == len(LM_IDX)) and all(v >= 0.5 for v in vis)
    el = M.elbow_angles(lm, 0.0)
    elbow = min([a for a in el if a is not None], default=None)
    hip = M.hip_center(lm, 0.0)
    return mean_vis, full, elbow, hip


def _rule_summary(runner):
    out = {}
    for rid, res in runner.results.items():
        conf_skips = sum(v for k, v in res.skips.items()
                         if "confidence" in k or "occlusion" in k or "harness" in k)
        out[rid] = {"fires": len(res.fire_events), "skips": sum(res.skips.values()),
                    "conf_skips": conf_skips, "channel": res.channel}
    return out


def compute_comparison(name, fd1, r1, fd2, r2):
    n = min(len(fd1), len(fd2))
    vis1, vis2, full1, full2 = [], [], 0, 0
    el_diffs, hip_diffs = [], []
    harness1 = sum(1 for fd in fd1 if fd["harness_suspect"])
    harness2 = sum(1 for fd in fd2 if fd["harness_suspect"])
    for i in range(n):
        m1, f1, e1, h1 = _frame_stats(fd1[i])
        m2, f2, e2, h2 = _frame_stats(fd2[i])
        vis1.append(m1); vis2.append(m2)
        full1 += int(f1); full2 += int(f2)
        if e1 is not None and e2 is not None:
            el_diffs.append(abs(e1 - e2))
        if h1 is not None and h2 is not None:
            hip_diffs.append(((h1[0] - h2[0]) ** 2 + (h1[1] - h2[1]) ** 2) ** 0.5)
    rs1, rs2 = _rule_summary(r1), _rule_summary(r2)

    def side(vis, full, harness, rs):
        return {"mean_visibility": round(sum(vis) / len(vis), 3) if vis else 0.0,
                "full_body_pct": round(100.0 * full / n, 1) if n else 0.0,
                "harness_suspect": harness,
                "fires": {rid: rs[rid]["fires"] for rid in IMPLEMENTED if rid in rs},
                "skips_total": sum(rs[rid]["skips"] for rid in rs)}
    per_rule_better = {}
    for rid in IMPLEMENTED:
        c1 = rs1.get(rid, {}).get("conf_skips", 0)
        c2 = rs2.get(rid, {}).get("conf_skips", 0)
        per_rule_better[rid] = ("landmarker" if c2 < c1 else "legacy" if c1 < c2 else "tie")
    return {"video": name, "frames": n,
            "legacy": side(vis1, full1, harness1, rs1),
            "landmarker": side(vis2, full2, harness2, rs2),
            "elbow_mean_abs_diff_deg": round(stats.mean(el_diffs), 1) if el_diffs else None,
            "hip_center_mean_diff_px": round(stats.mean(hip_diffs), 1) if hip_diffs else None,
            "per_rule_better": per_rule_better}


def _overall_verdict(videos):
    """Advisory: which backend looks better for validation. Default stays legacy
    unless landmarker is clearly better (higher visibility + full-body + fewer harness)."""
    if not videos:
        return "legacy", "ویدئویی برای مقایسه نبود."
    lv = stats.mean(v["legacy"]["mean_visibility"] for v in videos)
    nv = stats.mean(v["landmarker"]["mean_visibility"] for v in videos)
    lf = stats.mean(v["legacy"]["full_body_pct"] for v in videos)
    nf = stats.mean(v["landmarker"]["full_body_pct"] for v in videos)
    lh = sum(v["legacy"]["harness_suspect"] for v in videos)
    nh = sum(v["landmarker"]["harness_suspect"] for v in videos)
    better = (nv > lv + 0.02) and (nf >= lf) and (nh <= lh)
    if better:
        return "landmarker", (f"دیده‌شدن میانگین بالاتر ({nv:.2f} در برابر {lv:.2f})، "
                              f"بدن کامل بیشتر، و خطای هارنس کمتر/مساوی.")
    return "legacy", (f"backend جدید برتری روشن نشان نداد (دیده‌شدن {nv:.2f} در برابر {lv:.2f})؛ "
                      "تا اثبات برتری، legacy پیش‌فرض می‌ماند.")


def run_compare(args, analyze_one, make_backend):
    os.makedirs(args.out, exist_ok=True)
    vids = [p for p in sorted(glob.glob(os.path.join(args.videos, "*")))
            if p.lower().endswith(VIDEO_EXTS)]
    if not vids:
        print(f"[!] no videos found in {args.videos}")
        return
    out_videos = []
    for vp in vids:
        print(f"[*] comparing backends on {os.path.basename(vp)} ...")
        bl = make_backend("legacy")
        if bl is None:
            return
        try:
            r1, _, fd1, v1 = analyze_one(vp, args.contract, args.annotations, bl)
        finally:
            bl.close()
        bk = make_backend("landmarker", args.model)
        if bk is None:
            print("[!] backend جدید (landmarker) برای مقایسه در دسترس نیست. "
                  "ابتدا مدل را دانلود کن: python tools/validation/download_models.py")
            return
        try:
            r2, _, fd2, v2 = analyze_one(vp, args.contract, args.annotations, bk)
        finally:
            bk.close()
        out_videos.append(compute_comparison(v1["name"], fd1, r1, fd2, r2))

    verdict, reason = _overall_verdict(out_videos)
    data = {"videos": out_videos, "overall_recommendation": verdict, "reason": reason}
    RW.write_json(os.path.join(args.out, "backend_comparison.json"), data)
    RW.write_backend_comparison_html(os.path.join(args.out, "backend_comparison.html"), data)
    print(f"[+] wrote backend comparison to {args.out}")
    print("    - backend_comparison.html")
    print("    - backend_comparison.json")
    print(f"    overall recommendation (advisory): {verdict}")
