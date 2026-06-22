#!/usr/bin/env python3
"""
analyze_video.py — OFFLINE validation + human REVIEW PACK builder.

Two modes:
  (A) ANALYZE videos -> overlay video, event clips, contact sheet, frame CSV,
      rules JSON, summary HTML, and a pre-filled annotation TEMPLATE CSV.
  (B) RERUN from a FILLED annotation CSV -> precision/recall/FP + per-rule
      recommendation (KEEP_LIVE_AUDIO / DOWNGRADE_TO_VISUAL / DOWNGRADE_TO_REPORT
      / DEFER / REJECT), written as decision_report.html.

NOT production. No UI, no live alerts, no backend, no database.

Examples:
  python analyze_video.py --videos ./videos --out ../../outputs/validation_reports
  python analyze_video.py --annotations-csv ../../outputs/validation_reports/annotations_template.csv

Dependencies: mediapipe, opencv-python, pandas, pyyaml
"""
from __future__ import annotations
import argparse
import json
import os
import glob

import cv2
import metrics as M
import rule_runner as RR
import report_writer as RW
import overlay as OV
import fa_labels as FL
import pdf_export as PDF
import pose_backends as PB

VIDEO_EXTS = (".mp4", ".mov", ".avi", ".mkv", ".m4v")
LM_IDX = [M.L_SH, M.R_SH, M.L_EL, M.R_EL, M.L_WR, M.R_WR, M.L_HIP, M.R_HIP,
          M.L_KN, M.R_KN, M.L_AN, M.R_AN, M.L_FT, M.R_FT, M.L_EAR, M.R_EAR]


def _result_to_pixel_dict(res, w, h):
    """Adapt a backend result to the {idx:(px,py,visibility)} dict the metrics use."""
    lms = res.get("landmarks") or []
    vis = res.get("visibility") or []
    d = {}
    if not lms:
        return d
    for i in LM_IDX:
        if i < len(lms):
            lm = lms[i]
            v = vis[i] if i < len(vis) else 0.0
            d[i] = (lm["x"] * w, lm["y"] * h, float(v))
    return d


def make_backend(name, model_path=None):
    """Build a backend; on missing landmarker model, print clear instructions and
    return None (never crash)."""
    try:
        return PB.build_backend(name, model_path)
    except PB.ModelNotFoundError as e:
        print("[!] مدل Pose Landmarker پیدا نشد. ابتدا این دستور را اجرا کن:")
        print("    python tools/validation/download_models.py")
        print(f"    (مسیر مورد انتظار مدل: {e})")
        return None
    except Exception as e:
        print(f"[!] ساخت backend '{name}' ناموفق بود: {e}")
        return None


def load_annotations(ann_dir, video_stem):
    if not ann_dir:
        return None
    for cand in (f"{video_stem}.json", f"{video_stem}.annotations.json"):
        p = os.path.join(ann_dir, cand)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("annotations", data) if isinstance(data, dict) else data
    return None


def annotation_user_state(annotations, t_s):
    if not annotations:
        return None
    for a in annotations:
        if a.get("label") == "user_state" and a["start_s"] <= t_s <= a["end_s"]:
            return a.get("technique_type") or a.get("state")
    return None


def analyze_one(path, contract, ann_dir, backend):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1280)
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 720)
    stem = os.path.splitext(os.path.basename(path))[0]
    annotations = load_annotations(ann_dir, stem)

    runner = RR.RuleRunner(contract, fps, h)
    frame_rows, frames_data = [], []
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t_s = idx / fps
        res = backend.process_frame(frame, int(t_s * 1000))
        landmarks = _result_to_pixel_dict(res, w, h)
        el, er = M.elbow_angles(landmarks, RR.DEFAULTS["vis_gate_default"])
        hc = M.hip_center(landmarks, RR.DEFAULTS["vis_gate_feet_hip"])
        off = M.lateral_com_offset(landmarks, RR.DEFAULTS["vis_gate_feet_hip"])
        susp, hreason, hv = M.harness_bias_proxy(landmarks) if landmarks else (False, "no_pose", 0.0)
        ustate = annotation_user_state(annotations, t_s)
        status = runner.step(landmarks, t_s, user_state=ustate)
        frame_rows.append({
            "frame": idx, "t_s": round(t_s, 3), "pose_detected": bool(landmarks),
            "elbow_l": round(el, 1) if el is not None else "",
            "elbow_r": round(er, 1) if er is not None else "",
            "hip_x": round(hc[0], 1) if hc is not None else "",
            "hip_y": round(hc[1], 1) if hc is not None else "",
            "lateral_offset": round(off, 3) if off is not None else "",
            "hip_visibility": round(hv, 3), "harness_suspect": int(susp),
            "user_state": ustate or "",
        })
        frames_data.append({"idx": idx, "t_s": t_s, "landmarks": landmarks,
                            "status": status, "harness_suspect": susp, "hreason": hreason})
        idx += 1
    cap.release()
    runner.finalize(idx / fps if fps else 0.0)
    return runner, frame_rows, frames_data, {"name": os.path.basename(path), "stem": stem,
                                             "frames": idx, "fps": fps, "w": w, "h": h,
                                             "harness_rate": runner.harness_rate(),
                                             "backend": getattr(backend, "name", "?"),
                                             "has_annotations": annotations is not None}


def build_rules_out(runner, harness_rate, annotations=None):
    rules_out = []
    for rid, rr in runner.results.items():
        ev = None
        if annotations and rid in RR.RuleRunner.LIVE_IMPLEMENTED:
            ev = RW.evaluate_against_annotations(rr.fire_events, annotations, rid)
        mean_conf = (round(sum(e["mean_confidence"] for e in rr.fire_events) / len(rr.fire_events), 3)
                     if rr.fire_events else None)
        rec, reason = RW.recommend(rid, rr.channel, rr.verdict_contract, ev, rr.skips,
                                   rr.frames_total, mean_conf, harness_rate)
        rules_out.append({"rule_id": rid, "name": runner.rules[rid].get("name", ""),
                          "channel": rr.channel, "fires": len(rr.fire_events),
                          "fire_events": rr.fire_events, "near_fire": rr.near_fire,
                          "skipped": sum(rr.skips.values()), "skip_counts": rr.skips,
                          "mean_conf": mean_conf, "eval": ev,
                          "recommendation": rec, "reason": reason})
    return rules_out


STATUS_FA = {"fire": "فعال شد", "near_fire": "نزدیک به فعال‌شدن",
             "silence": "سکوت", "skip": "سکوت / رد شد", "low_confidence": "سکوت (اطمینان پایین)",
             "harness_suspect": "سکوت (احتمال خطای هارنس)"}


def _reason_tag(reason):
    r = reason or ""
    if "confidence" in r or "occlusion" in r:
        return "low_confidence"
    if "harness" in r:
        return "harness_suspect"
    if "legit" in r or "user_state" in r:
        return "silence"
    return "skip"


def pick_review_frames(runner, frames_data, max_skip_examples=8):
    """Choose informative frames for the image-rich contact sheet / gallery.
    Each pick carries rule_id, status_fa, reason_fa, conf for the cards."""
    if not frames_data:
        return []
    last_t = max(0.001, frames_data[-1]["t_s"])
    n = len(frames_data)
    picks, seen = [], set()
    # fire + near-fire midpoints
    for ev in runner.event_index():
        mid_t = (ev["start_s"] + ev["end_s"]) / 2
        idx = min(n - 1, int(mid_t * (n / last_t)))
        conf = frames_data[idx]["status"].get(ev["rule_id"], {}).get("conf")
        picks.append({"idx": idx, "tag": ev["kind"], "rule_id": ev["rule_id"],
                      "status_fa": STATUS_FA.get(ev["kind"], FL.fa_tag(ev["kind"])),
                      "reason_fa": f"{ev['start_s']}–{ev['end_s']} ثانیه"
                                   + ("" if ev.get("would_fire_audio", True) else " — صدا محدود شد"),
                      "conf": conf,
                      "caption": f"{ev['rule_id']} — {FL.fa_tag(ev['kind'])}"})
    # one example per distinct skip reason + harness
    for fd in frames_data:
        for rid, st in fd["status"].items():
            reason = st.get("reason") or ""
            key = (rid, reason)
            if st["status"] in ("skip", "silent") and reason and key not in seen:
                seen.add(key)
                tag = _reason_tag(reason)
                picks.append({"idx": fd["idx"], "tag": tag, "rule_id": rid,
                              "status_fa": STATUS_FA.get(tag, "سکوت"),
                              "reason_fa": FL.fa_reason(reason), "conf": st.get("conf"),
                              "caption": f"{rid} — سکوت: {FL.fa_reason(reason)}"})
        if fd["harness_suspect"] and ("__harness__",) not in seen:
            seen.add(("__harness__",))
            picks.append({"idx": fd["idx"], "tag": "harness_suspect", "rule_id": "",
                          "status_fa": STATUS_FA["harness_suspect"],
                          "reason_fa": FL.fa_reason(fd["hreason"]) or fd["hreason"], "conf": None,
                          "caption": "احتمال اختلال هارنس"})
        if len(seen) >= max_skip_examples + 2:
            break
    # de-dup by idx, cap
    uniq, used = [], set()
    for p in picks:
        if p["idx"] in used:
            continue
        used.add(p["idx"]); uniq.append(p)
    return uniq[:24]


def make_template_rows(video_name, rules_out):
    rows = []
    for r in rules_out:
        for ev in r["fire_events"]:
            rows.append({"video_name": video_name, "start_time": ev["start_s"],
                         "end_time": ev["end_s"], "rule_id": r["rule_id"],
                         "observed_by_tool": "yes", "coach_label": "", "physio_label": "",
                         "actual_context": "", "should_live_audio": "", "should_visual_only": "",
                         "notes": f"تشخیص ابزار (صدا={ev.get('would_fire_audio')})"})
        for ev in r["near_fire"]:
            rows.append({"video_name": video_name, "start_time": ev["start_s"],
                         "end_time": ev["end_s"], "rule_id": r["rule_id"],
                         "observed_by_tool": "near", "coach_label": "", "physio_label": "",
                         "actual_context": "", "should_live_audio": "", "should_visual_only": "",
                         "notes": "نزدیک به فعال‌شدن (واجد شرایط ولی کوتاه)"})
    return rows


def run_analyze(args):
    os.makedirs(args.out, exist_ok=True)
    vids = [p for p in sorted(glob.glob(os.path.join(args.videos, "*")))
            if p.lower().endswith(VIDEO_EXTS)]
    if not vids:
        print(f"[!] no videos found in {args.videos} ({VIDEO_EXTS})")
        return
    # validate backend once (clear message + safe exit if landmarker model missing)
    probe = make_backend(args.pose_backend, args.model)
    if probe is None:
        return
    probe.close()

    all_videos, all_template_rows = [], []
    html_reports = []   # HTML paths we may also export to PDF
    all_gallery = []    # saved frame records for the report.html image gallery
    agg = {}
    for vp in vids:
        print(f"[*] analyzing {os.path.basename(vp)} (backend={args.pose_backend}) ...")
        backend = make_backend(args.pose_backend, args.model)
        if backend is None:
            return
        try:
            runner, frame_rows, frames_data, vsum = analyze_one(vp, args.contract, args.annotations, backend)
        finally:
            backend.close()
        rules_out = build_rules_out(runner, vsum["harness_rate"])
        stem = vsum["stem"]
        RW.write_csv(os.path.join(args.out, f"{stem}.frames.csv"), frame_rows,
                     list(frame_rows[0].keys()) if frame_rows else [])
        RW.write_json(os.path.join(args.out, f"{stem}.rules.json"), {"video": vsum, "rules": rules_out})
        all_template_rows += make_template_rows(vsum["name"], rules_out)

        if not args.no_overlay:
            print("    - overlay video ...")
            OV.render_overlay(vp, frames_data, runner, os.path.join(args.out, f"{stem}.overlay.mp4"))
        if not args.no_clips:
            print("    - event clips ...")
            OV.export_clips(vp, runner.event_index(), frames_data, runner,
                            os.path.join(args.out, "clips"), pad_s=args.pad)
        if not args.no_contact:
            print("    - contact sheet + assets ...")
            picks = pick_review_frames(runner, frames_data)
            assets_dir = os.path.join(args.out, "assets")
            saved = OV.save_review_frames(vp, picks, frames_data, runner, assets_dir, stem)
            for s in saved:
                s.setdefault("video", vsum["name"])
            cs_path = os.path.join(args.out, "review_contact_sheet.html"
                                   if len(vids) == 1 else f"{stem}.contact_sheet.html")
            RW.write_contact_sheet_html(cs_path, vsum["name"], saved, "assets")
            html_reports.append(cs_path)
            all_gallery.extend(saved)

        all_videos.append(vsum)
        for r in rules_out:
            a = agg.setdefault(r["rule_id"], {"name": r["name"], "channel": r["channel"],
                                              "fires": 0, "skipped": 0, "skip_counts": {}, "confs": []})
            a["fires"] += r["fires"]; a["skipped"] += r["skipped"]
            for k, v in r["skip_counts"].items():
                a["skip_counts"][k] = a["skip_counts"].get(k, 0) + v
            if r["mean_conf"] is not None:
                a["confs"].append(r["mean_conf"])

    # annotation template (pre-filled with tool detections)
    RW.write_annotation_template(os.path.join(args.out, "annotations_template.csv"), all_template_rows)

    # provisional summary (no annotations yet)
    hr = sum(v["harness_rate"] for v in all_videos) / len(all_videos)
    rules_summary = []
    for rid, a in agg.items():
        frames_total = max(1, a["fires"] + a["skipped"])
        mean_conf = round(sum(a["confs"]) / len(a["confs"]), 3) if a["confs"] else None
        rec, reason = RW.recommend(rid, a["channel"], "", None, a["skip_counts"], frames_total, mean_conf, hr)
        rules_summary.append({"rule_id": rid, "name": a["name"], "channel": a["channel"],
                              "fires": a["fires"], "skipped": a["skipped"],
                              "skip_counts": a["skip_counts"], "mean_conf": mean_conf,
                              "eval": None, "recommendation": rec, "reason": reason})
    # pick a representative subset for the report gallery (prioritise key tags)
    order = {"fire": 0, "near_fire": 1, "harness_suspect": 2, "low_confidence": 3, "silence": 4, "skip": 5}
    gallery = sorted(all_gallery, key=lambda g: order.get(g.get("tag"), 9))[:8]
    overlays = [] if args.no_overlay else [f"{v['stem']}.overlay.mp4" for v in all_videos]
    summary = {"videos": all_videos, "rules": rules_summary, "harness_rate_mean": round(hr, 3),
               "gallery": gallery, "assets_subdir": "assets", "overlay_videos": overlays}
    RW.write_json(os.path.join(args.out, "summary.json"),
                  {k: v for k, v in summary.items() if k != "gallery"})
    report_html = os.path.join(args.out, "report.html")
    RW.write_html(report_html, summary)
    html_reports.insert(0, report_html)

    # ---- optional PDF export (printable copy of the same Persian/RTL HTML) ----
    pdf_made = export_pdfs(html_reports, args)   # set() , filled set, or None (no browser)
    made_set = pdf_made or set()

    print(f"[+] wrote reports to {args.out}")
    for hp in html_reports:
        print(f"    - {os.path.basename(hp)}")
        pdfp = os.path.splitext(hp)[0] + ".pdf"
        if pdfp in made_set:
            print(f"    - {os.path.basename(pdfp)}")
    for vsum in all_videos:
        if not args.no_overlay:
            print(f"    - {vsum['stem']}.overlay.mp4")
    if not args.no_pdf and pdf_made is None:
        print("[!] PDF export skipped: Chrome/Chromium/Edge not found. HTML reports are still available.")
    print("    next: fill annotations_template.csv -> rerun with --annotations-csv")


def export_pdfs(html_reports, args):
    import os
    if os.environ.get("HAREKAT_SKIP_PDF") == "1":
        print("[!] PDF export skipped by HAREKAT_SKIP_PDF=1")
        return set()
    """Export each HTML report to a sibling .pdf. Returns set of pdf paths made,
    or None if PDF export was skipped because no browser was found."""
    if getattr(args, 'no_pdf', False):
        return set()
    if PDF.find_browser() is None:
        return None
    made = set()
    for hp in html_reports:
        pdfp = os.path.splitext(hp)[0] + ".pdf"
        if PDF.export_html_to_pdf(hp, pdfp):
            made.add(pdfp)
        else:
            print(f"[!] PDF export failed for {os.path.basename(hp)} (HTML still available).")
    return made


def run_rerun(args):
    res = RW.evaluate_from_annotation_csv(args.annotations_csv)
    out = os.path.join(args.out, "decision_report.html")
    os.makedirs(args.out, exist_ok=True)
    RW.write_decision_report_html(out, res)
    RW.write_json(os.path.join(args.out, "decision_report.json"), res)
    print(f"[+] decision report written: {out}")
    if not args.no_pdf:
        pdfp = os.path.splitext(out)[0] + ".pdf"
        if PDF.export_html_to_pdf(out, pdfp):
            print(f"    - {os.path.basename(pdfp)}")
        else:
            print("[!] PDF export skipped: Chrome/Chromium/Edge not found. HTML report is still available.")
    for rid, r in sorted(res.items()):
        print(f"    {rid}: {r['recommendation']}  (P={r['precision']} R={r['recall']} FP={r['fp_rate']})")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description="Offline climbing rule validation + review pack (no UI/alerts/backend).")
    ap.add_argument("--videos", default=os.path.join(here, "videos"))
    ap.add_argument("--contract", default=os.path.join(here, "..", "..", "mvp-rule-engine-contract.yaml"))
    ap.add_argument("--annotations", default=os.path.join(here, "annotations"))
    ap.add_argument("--out", default=os.path.join(here, "..", "..", "outputs", "validation_reports"))
    ap.add_argument("--annotations-csv", default=None, help="filled annotation CSV -> decision report (rerun mode)")
    ap.add_argument("--no-overlay", action="store_true")
    ap.add_argument("--no-clips", action="store_true")
    ap.add_argument("--no-contact", action="store_true")
    ap.add_argument("--no-pdf", action="store_true", help="skip PDF export of HTML reports")
    ap.add_argument("--pad", type=float, default=3.0, help="seconds before/after each event in clips")
    ap.add_argument("--pose-backend", default="legacy", choices=PB.available_backends(),
                    help="pose model backend (default: legacy = current behaviour)")
    ap.add_argument("--model", default=None, help="path to landmarker .task model (optional)")
    ap.add_argument("--compare-backends", action="store_true",
                    help="run legacy vs landmarker and write backend_comparison.html/json")
    args = ap.parse_args()
    if args.compare_backends:
        import compare
        compare.run_compare(args, analyze_one, make_backend)
    elif args.annotations_csv:
        run_rerun(args)
    else:
        run_analyze(args)


if __name__ == "__main__":
    main()
