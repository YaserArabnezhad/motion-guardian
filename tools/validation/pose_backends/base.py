# -*- coding: utf-8 -*-
"""
base.py — pluggable pose-backend contract for the offline validation tool.

A backend turns one BGR frame into a uniform result dict so the rest of the tool
(metrics, rule_runner, overlay, reports) does not care which model produced it.

Uniform result schema:
  {
    "landmarks":       [ {"x","y","z"}, ... ]   # normalized 0..1 image coords (33 pts) or []
    "world_landmarks": [ {"x","y","z"}, ... ]   # metric meters, or []
    "visibility":      [ float, ... ]           # per-landmark, 0..1
    "presence":        [ float, ... ] | None    # per-landmark, 0..1 (None if backend lacks it)
    "backend":         "legacy" | "landmarker"
    "timestamp_ms":    int
  }

NOT production. No live alerts, no UI, no backend service, no DB.
"""
from __future__ import annotations


class ModelNotFoundError(Exception):
    """Raised when a backend needs a model file that is not present locally."""


class PoseBackend:
    name = "base"

    def process_frame(self, frame_bgr, timestamp_ms: int) -> dict:
        raise NotImplementedError

    def close(self):
        pass


def empty_result(backend: str, timestamp_ms: int) -> dict:
    return {"landmarks": [], "world_landmarks": [], "visibility": [],
            "presence": None, "backend": backend, "timestamp_ms": timestamp_ms}
