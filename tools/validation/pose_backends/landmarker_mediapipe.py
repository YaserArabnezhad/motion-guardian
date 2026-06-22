# -*- coding: utf-8 -*-
"""
landmarker_mediapipe.py — the NEWER backend: MediaPipe Tasks API PoseLandmarker.

License: Apache-2.0. The .task model is downloaded from Google's public model
storage and runs fully ON-DEVICE / locally. No external/paid API, no video sent
anywhere. Designed for image / video / live-stream and aligned with future
mobile + web paths (same Tasks API).

Outputs the same 33 BlazePose landmark indices as the legacy backend, PLUS a
per-landmark `presence` score that legacy lacks.
"""
from __future__ import annotations
import cv2
from .base import PoseBackend, empty_result


class LandmarkerMediaPipeBackend(PoseBackend):
    name = "landmarker"

    def __init__(self, model_path, num_poses=1):
        import mediapipe as mp
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision
        self._mp = mp
        opts = vision.PoseLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=model_path),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=num_poses,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_segmentation_masks=False)
        self.landmarker = vision.PoseLandmarker.create_from_options(opts)
        self._last_ts = -1

    def process_frame(self, frame_bgr, timestamp_ms: int) -> dict:
        # VIDEO mode requires strictly increasing timestamps
        ts = int(timestamp_ms)
        if ts <= self._last_ts:
            ts = self._last_ts + 1
        self._last_ts = ts
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=rgb)
        res = self.landmarker.detect_for_video(image, ts)
        if not res.pose_landmarks:
            return empty_result(self.name, ts)
        lms, vis, pres = [], [], []
        for lm in res.pose_landmarks[0]:
            lms.append({"x": lm.x, "y": lm.y, "z": lm.z})
            vis.append(float(getattr(lm, "visibility", 0.0) or 0.0))
            pres.append(float(getattr(lm, "presence", 0.0) or 0.0))
        world = []
        if getattr(res, "pose_world_landmarks", None):
            for lm in res.pose_world_landmarks[0]:
                world.append({"x": lm.x, "y": lm.y, "z": lm.z})
        return {"landmarks": lms, "world_landmarks": world, "visibility": vis,
                "presence": pres, "backend": self.name, "timestamp_ms": ts}

    def close(self):
        try:
            self.landmarker.close()
        except Exception:
            pass
