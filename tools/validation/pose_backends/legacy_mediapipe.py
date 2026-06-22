# -*- coding: utf-8 -*-
"""
legacy_mediapipe.py — the CURRENT backend: mediapipe.solutions.pose.

License: Apache-2.0 (free, open-source, on-device). No external/paid API.
This is unchanged behaviour from the original tool, just wrapped in the backend
contract so it can be compared against the newer Tasks API backend.
"""
from __future__ import annotations
import cv2
from .base import PoseBackend, empty_result


class LegacyMediaPipeBackend(PoseBackend):
    name = "legacy"

    def __init__(self, model_complexity=1):
        import mediapipe as mp  # imported lazily so module import never fails
        self._mp = mp
        self.pose = mp.solutions.pose.Pose(
            model_complexity=model_complexity, enable_segmentation=False,
            min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def process_frame(self, frame_bgr, timestamp_ms: int) -> dict:
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        res = self.pose.process(rgb)
        if not res.pose_landmarks:
            return empty_result(self.name, timestamp_ms)
        lms, vis = [], []
        for lm in res.pose_landmarks.landmark:
            lms.append({"x": lm.x, "y": lm.y, "z": lm.z})
            vis.append(float(lm.visibility))
        world = []
        if getattr(res, "pose_world_landmarks", None):
            for lm in res.pose_world_landmarks.landmark:
                world.append({"x": lm.x, "y": lm.y, "z": lm.z})
        return {"landmarks": lms, "world_landmarks": world, "visibility": vis,
                "presence": None,  # legacy solution does not expose presence
                "backend": self.name, "timestamp_ms": timestamp_ms}

    def close(self):
        try:
            self.pose.close()
        except Exception:
            pass
