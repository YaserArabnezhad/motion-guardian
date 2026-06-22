# -*- coding: utf-8 -*-
"""
pose_backends — pluggable, all-local, free/open-source pose backends.

build_backend(name) returns a PoseBackend. The landmarker backend needs a local
.task model; if missing, ModelNotFoundError is raised with the model path so the
caller can print clear download instructions (never crash).
"""
from __future__ import annotations
import os
from .base import PoseBackend, ModelNotFoundError, empty_result

_HERE = os.path.dirname(os.path.abspath(__file__))
_TOOL_DIR = os.path.dirname(_HERE)


def default_model_path() -> str:
    return os.path.join(_TOOL_DIR, "models", "mediapipe", "pose_landmarker_full.task")


def available_backends():
    return ["legacy", "landmarker"]


def build_backend(name: str, model_path: str = None) -> PoseBackend:
    name = (name or "legacy").lower()
    if name == "legacy":
        from .legacy_mediapipe import LegacyMediaPipeBackend
        return LegacyMediaPipeBackend()
    if name == "landmarker":
        mp = model_path or default_model_path()
        if not os.path.exists(mp):
            raise ModelNotFoundError(mp)
        from .landmarker_mediapipe import LandmarkerMediaPipeBackend
        return LandmarkerMediaPipeBackend(mp)
    raise ValueError(f"unknown pose backend: {name}")
