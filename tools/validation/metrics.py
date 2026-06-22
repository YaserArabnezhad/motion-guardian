"""
metrics.py — pure signal-computation functions for the offline validation tool.

NOT production code. NOT a live alerting engine. These functions take per-frame
MediaPipe Pose landmarks (pixel coordinates + visibility) and compute the derived
metrics referenced in mvp-rule-engine-contract.yaml.

Principle carried into the math: when a required landmark's visibility is below
the gate, the metric returns None so the rule layer can STAY SILENT rather than
compute on garbage.

MediaPipe Pose (BlazePose 33) landmark indices used here:
 11 L_shoulder 12 R_shoulder 13 L_elbow 14 R_elbow 15 L_wrist 16 R_wrist
 23 L_hip 24 R_hip 25 L_knee 26 R_knee 27 L_ankle 28 R_ankle
 31 L_foot_index 32 R_foot_index   7 L_ear 8 R_ear
"""
from __future__ import annotations
import math
from collections import deque
import numpy as np

L_SH, R_SH = 11, 12
L_EL, R_EL = 13, 14
L_WR, R_WR = 15, 16
L_HIP, R_HIP = 23, 24
L_KN, R_KN = 25, 26
L_AN, R_AN = 27, 28
L_FT, R_FT = 31, 32
L_EAR, R_EAR = 7, 8


def _pt(landmarks, idx, vis_gate):
    """Return (x, y) pixel point if visible enough, else None."""
    lm = landmarks.get(idx)
    if lm is None:
        return None
    x, y, vis = lm
    if vis < vis_gate:
        return None
    return np.array([x, y], dtype=float)


def angle(a, b, c):
    """Interior angle (deg) at b for points a-b-c. None if any point missing."""
    if a is None or b is None or c is None:
        return None
    ba, bc = a - b, c - b
    nba, nbc = np.linalg.norm(ba), np.linalg.norm(bc)
    if nba == 0 or nbc == 0:
        return None
    cosv = float(np.dot(ba, bc) / (nba * nbc))
    cosv = max(-1.0, min(1.0, cosv))
    return math.degrees(math.acos(cosv))


def elbow_angles(landmarks, vis_gate):
    l = angle(_pt(landmarks, L_SH, vis_gate), _pt(landmarks, L_EL, vis_gate), _pt(landmarks, L_WR, vis_gate))
    r = angle(_pt(landmarks, R_SH, vis_gate), _pt(landmarks, R_EL, vis_gate), _pt(landmarks, R_WR, vis_gate))
    return l, r


def midpoint(a, b):
    if a is None or b is None:
        return None
    return (a + b) / 2.0


def hip_center(landmarks, vis_gate):
    return midpoint(_pt(landmarks, L_HIP, vis_gate), _pt(landmarks, R_HIP, vis_gate))


def feet_mid(landmarks, vis_gate):
    return midpoint(_pt(landmarks, L_AN, vis_gate), _pt(landmarks, R_AN, vis_gate))


def shoulder_width(landmarks, vis_gate):
    a, b = _pt(landmarks, L_SH, vis_gate), _pt(landmarks, R_SH, vis_gate)
    if a is None or b is None:
        return None
    w = float(np.linalg.norm(a - b))
    return w if w > 1e-6 else None


def shrug_index(landmarks, vis_gate):
    """Normalized vertical gap shoulder->ear (smaller => shoulders nearer ears => shrug)."""
    torso = None
    hc = hip_center(landmarks, vis_gate)
    smid = midpoint(_pt(landmarks, L_SH, vis_gate), _pt(landmarks, R_SH, vis_gate))
    if hc is not None and smid is not None:
        torso = float(np.linalg.norm(smid - hc))
    if not torso:
        return None
    vals = []
    for sh, ear in ((L_SH, L_EAR), (R_SH, R_EAR)):
        s, e = _pt(landmarks, sh, vis_gate), _pt(landmarks, ear, vis_gate)
        if s is not None and e is not None:
            vals.append(abs(s[1] - e[1]) / torso)
    return min(vals) if vals else None


def lateral_com_offset(landmarks, vis_gate):
    """IMAGE-PLANE horizontal offset of hip-center from feet midpoint, normalized
    by shoulder width. Barn-door / weight-off-feet proxy. Depth NOT inferred."""
    hc, fm, sw = hip_center(landmarks, vis_gate), feet_mid(landmarks, vis_gate), shoulder_width(landmarks, vis_gate)
    if hc is None or fm is None or not sw:
        return None
    return abs(hc[0] - fm[0]) / sw


def trunk_rotation_proxy(landmarks, vis_gate):
    """Angular offset (deg) between shoulder-line and hip-line orientation.
    Gross out-of-plane rotation proxy only."""
    ls, rs = _pt(landmarks, L_SH, vis_gate), _pt(landmarks, R_SH, vis_gate)
    lh, rh = _pt(landmarks, L_HIP, vis_gate), _pt(landmarks, R_HIP, vis_gate)
    if any(p is None for p in (ls, rs, lh, rh)):
        return None
    sa = math.degrees(math.atan2((rs - ls)[1], (rs - ls)[0]))
    ha = math.degrees(math.atan2((rh - lh)[1], (rh - lh)[0]))
    d = abs(sa - ha) % 180
    return min(d, 180 - d)


def hip_visibility(landmarks):
    vals = [landmarks[i][2] for i in (L_HIP, R_HIP) if landmarks.get(i) is not None]
    return float(np.mean(vals)) if vals else 0.0


def harness_bias_proxy(landmarks):
    """HEURISTIC harness-contamination flag (NOT a true measurement — real bias
    needs paired with/without-harness clips). Flags when the hip landmark looks
    unreliable: low visibility, or hip y implausible vs shoulder<->knee interpolation.
    Returns (suspected: bool, reason: str, hip_vis: float)."""
    hv = hip_visibility(landmarks)
    if hv < 0.6:
        return True, "hip_visibility<0.6", hv
    smid = midpoint((np.array(landmarks[L_SH][:2]) if landmarks.get(L_SH) else None),
                    (np.array(landmarks[R_SH][:2]) if landmarks.get(R_SH) else None))
    kmid = midpoint((np.array(landmarks[L_KN][:2]) if landmarks.get(L_KN) else None),
                    (np.array(landmarks[R_KN][:2]) if landmarks.get(R_KN) else None))
    hc = hip_center(landmarks, 0.0)
    if smid is not None and kmid is not None and hc is not None:
        span = abs(kmid[1] - smid[1])
        if span > 1e-6:
            # expected hip roughly between shoulder and knee; flag large deviation
            expected_y = smid[1] + 0.5 * (kmid[1] - smid[1])
            dev = abs(hc[1] - expected_y) / span
            if dev > 0.35:
                return True, f"hip_y_implausible(dev={dev:.2f})", hv
    return False, "", hv


class TemporalState:
    """Per-video rolling buffers for dwell + fluency over a time window."""
    def __init__(self, fps, window_s=10.0):
        self.fps = max(1.0, float(fps))
        self.maxlen = int(self.window_s_to_frames(window_s))
        self.hip = deque(maxlen=self.maxlen)   # hip-center pixel points
        self.t = deque(maxlen=self.maxlen)

    def window_s_to_frames(self, s):
        return max(2, int(round(s * self.fps)))

    def push(self, hip_pt, t_s):
        self.hip.append(None if hip_pt is None else np.array(hip_pt, dtype=float))
        self.t.append(t_s)

    def displacement(self, recent_s=1.5):
        """Max spread of hip-center over the trailing `recent_s` seconds (px).
        Judges whether the climber is CURRENTLY static. None if too few points."""
        n = max(2, int(round(recent_s * self.fps)))
        pts = [p for p in list(self.hip)[-n:] if p is not None]
        if len(pts) < max(2, int(self.fps * 0.6)):
            return None
        arr = np.array(pts)
        return float(np.max(np.linalg.norm(arr - arr.mean(axis=0), axis=1)))

    def jerk_rms(self):
        """RMS of 3rd-difference of hip-center (fluency proxy; higher = less fluent)."""
        pts = [p for p in self.hip if p is not None]
        if len(pts) < 4:
            return None
        arr = np.array(pts)
        d3 = np.diff(arr, n=3, axis=0)
        return float(np.sqrt(np.mean(np.sum(d3 ** 2, axis=1))))
