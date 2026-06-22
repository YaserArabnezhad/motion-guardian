"""
overlay.py — drawing + clip + contact-sheet helpers for the human review pack.

Pure visualization for human judgement. No product UI, no live alerts. Uses the
landmarks + per-frame rule status captured during the single analysis pass, so it
re-reads the original video frames WITHOUT recomputing pose.
"""
from __future__ import annotations
import os
import cv2
import metrics as M
import fa_labels as FL
import fa_text as FT

# skeleton connections (MediaPipe indices we track)
BONES = [
    (M.L_SH, M.R_SH), (M.L_SH, M.L_EL), (M.L_EL, M.L_WR),
    (M.R_SH, M.R_EL), (M.R_EL, M.R_WR), (M.L_SH, M.L_HIP), (M.R_SH, M.R_HIP),
    (M.L_HIP, M.R_HIP), (M.L_HIP, M.L_KN), (M.L_KN, M.L_AN),
    (M.R_HIP, M.R_KN), (M.R_KN, M.R_AN), (M.L_AN, M.L_FT), (M.R_AN, M.R_FT),
]
GREEN = (80, 200, 80); YELLOW = (60, 200, 240); ORANGE = (40, 130, 240)
RED = (60, 60, 230); GREY = (160, 160, 160); WHITE = (245, 245, 245); BLACK = (20, 20, 20)


def _conf_color(v):
    if v is None:
        return GREY
    if v >= 0.7:
        return GREEN
    if v >= 0.5:
        return YELLOW
    return RED


def draw_frame(frame, landmarks, status, t_s, harness_suspect, fired_now):
    """Draw skeleton + metrics + rule status panel onto a frame (in place)."""
    h, w = frame.shape[:2]
    # bones
    for a, b in BONES:
        pa, pb = landmarks.get(a), landmarks.get(b)
        if pa and pb and pa[2] >= 0.5 and pb[2] >= 0.5:
            cv2.line(frame, (int(pa[0]), int(pa[1])), (int(pb[0]), int(pb[1])), WHITE, 2)
    # joints colored by visibility
    for idx, p in landmarks.items():
        cv2.circle(frame, (int(p[0]), int(p[1])), 4, _conf_color(p[2]), -1)

    vg = 0.65
    # elbow angle labels (when elbow rule relevant)
    el, er = M.elbow_angles(landmarks, vg)
    if el is not None and landmarks.get(M.L_EL):
        cv2.putText(frame, f"{el:.0f}", (int(landmarks[M.L_EL][0]) + 6, int(landmarks[M.L_EL][1])),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, YELLOW, 2)
    if er is not None and landmarks.get(M.R_EL):
        cv2.putText(frame, f"{er:.0f}", (int(landmarks[M.R_EL][0]) + 6, int(landmarks[M.R_EL][1])),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, YELLOW, 2)
    # hip center + feet mid + offset line (hip rules)
    hc = M.hip_center(landmarks, 0.7); fm = M.feet_mid(landmarks, 0.7)
    if hc is not None:
        cv2.circle(frame, (int(hc[0]), int(hc[1])), 6, ORANGE, -1)
    if fm is not None:
        cv2.circle(frame, (int(fm[0]), int(fm[1])), 6, GREEN, -1)
    if hc is not None and fm is not None:
        cv2.line(frame, (int(fm[0]), int(fm[1])), (int(hc[0]), int(fm[1])), ORANGE, 1)

    # ---- build status lines (both Persian and ASCII fallback) ----
    # each entry: (fa_text, ascii_text, color)
    rows = [(f"زمان = {t_s:6.2f} ثانیه", f"t={t_s:6.2f}s", WHITE)]
    for rid, st in status.items():
        if st["status"] == "idle" and st["reason"] not in ("below_threshold",):
            continue
        col = YELLOW if st["status"] == "qualifying" else WHITE
        tag_fa = FL.STATUS.get(st["status"], st["status"])
        tag_en = {"qualifying": "QUALIFY", "skip": "SILENT", "silent": "SILENT",
                  "idle": "...", "fire": "FIRE"}.get(st["status"], st["status"])
        conf = f" c={st['conf']:.2f}" if st.get("conf") is not None else ""
        reason_fa = f" ({FL.fa_reason(st['reason'])})" if st.get("reason") else ""
        reason_en = f" ({st['reason']})" if st.get("reason") else ""
        rows.append((f"{rid}: {tag_fa}{conf}{reason_fa}",
                     f"{rid}: {tag_en}{conf}{reason_en}", col))
    if harness_suspect:
        rows.append(("احتمال خطای هارنس (لگن نامطمئن)",
                     "HARNESS-SUSPECT (hip landmark unreliable)", ORANGE))

    # translucent panel (neutral cv2 rectangle). Persian = right-aligned panel,
    # ASCII fallback = left-aligned panel, so rectangle matches the text side.
    use_fa = FT.available()
    overlay = frame.copy()
    if use_fa:
        cv2.rectangle(overlay, (max(0, w - 600), 0), (w, 24 + 24 * len(rows)), BLACK, -1)
    else:
        cv2.rectangle(overlay, (0, 0), (600, 16 + 16 * len(rows)), BLACK, -1)
    cv2.addWeighted(overlay, 0.45, frame, 0.55, 0, frame)

    ok = False
    if use_fa:
        ok = FT.draw_lines(frame, [(fa, col) for fa, en, col in rows],
                           top=10, right_margin=12, size=18, line_h=24)
    if not ok:
        # ASCII fallback (cv2 cannot shape Persian)
        y = 18
        for fa, en, col in rows:
            cv2.putText(frame, en, (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 1, cv2.LINE_AA)
            y += 16

    # ---- fire banner ----
    if fired_now:
        for i, (rid, would_audio) in enumerate(fired_now):
            bar_col = RED if would_audio else ORANGE
            cv2.rectangle(frame, (0, h - 40 - 34 * i), (w, h - 6 - 34 * i), bar_col, -1)
            txt_fa = (f"فعال شد: {rid}  " +
                      ("هشدار صوتی" if would_audio else "تشخیص (صدا محدود شد)"))
            txt_en = f"FIRE: {rid}  " + ("AUDIO" if would_audio else "detection (audio throttled)")
            if not FT.draw_banner(frame, txt_fa, bar_col, y_from_bottom=34 + 34 * i, size=22):
                cv2.putText(frame, txt_en, (12, h - 16 - 34 * i),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2, cv2.LINE_AA)
    return frame


class VideoWriter:
    def __init__(self, path, fps, size):
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        self.w = cv2.VideoWriter(path, fourcc, fps, size)

    def write(self, frame):
        self.w.write(frame)

    def close(self):
        self.w.release()


def render_overlay(video_path, frames_data, runner, out_path):
    """frames_data: list per frame of {idx, t_s, landmarks, status, harness_suspect}."""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = VideoWriter(out_path, fps, (w, h))
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok or idx >= len(frames_data):
            break
        fd = frames_data[idx]
        fired = runner.active_fire_at(fd["t_s"])
        draw_frame(frame, fd["landmarks"], fd["status"], fd["t_s"], fd["harness_suspect"], fired)
        writer.write(frame)
        idx += 1
    cap.release(); writer.close()


def export_clips(video_path, events, frames_data, runner, out_dir, pad_s=3.0):
    os.makedirs(out_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = len(frames_data)
    made = []
    for ev in events:
        s = max(0, int((ev["start_s"] - pad_s) * fps))
        e = min(n - 1, int((ev["end_s"] + pad_s) * fps))
        ts = ev["start_s"]
        name = f"{ev['rule_id']}_{ev['kind']}_{int(ts//60):02d}-{int(ts%60):02d}-{int((ts%1)*1000):03d}.mp4"
        path = os.path.join(out_dir, name)
        cap.set(cv2.CAP_PROP_POS_FRAMES, s)
        writer = VideoWriter(path, fps, (w, h))
        for idx in range(s, e + 1):
            ok, frame = cap.read()
            if not ok:
                break
            fd = frames_data[idx]
            fired = runner.active_fire_at(fd["t_s"])
            draw_frame(frame, fd["landmarks"], fd["status"], fd["t_s"], fd["harness_suspect"], fired)
            writer.write(frame)
        writer.close()
        made.append({"name": name, **ev})
    cap.release()
    return made


def _mmss(t):
    return f"{int(t // 60):02d}-{int(t % 60):02d}-{int((t % 1) * 1000):03d}"


def save_review_frames(video_path, picks, frames_data, runner, assets_dir, stem):
    """Save each important frame (with overlay) as a PNG in assets/, descriptive
    filename, and return rich records for the image-rich HTML/PDF.

    picks carry: idx, tag, rule_id, status_fa, reason_fa, conf, caption.
    """
    os.makedirs(assets_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    out = []
    for i, pk in enumerate(picks):
        idx = pk["idx"]
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            continue
        fd = frames_data[idx]
        fired = runner.active_fire_at(fd["t_s"])
        draw_frame(frame, fd["landmarks"], fd["status"], fd["t_s"], fd["harness_suspect"], fired)
        rule = (pk.get("rule_id") or "general").replace("/", "_")
        fn = f"{stem}_{pk['tag']}_{rule}_{_mmss(fd['t_s'])}_{i:03d}.png"
        try:
            cv2.imwrite(os.path.join(assets_dir, fn), frame)
        except Exception:
            continue
        out.append({"file": fn, "t_s": round(fd["t_s"], 2), **pk})
    cap.release()
    return out
