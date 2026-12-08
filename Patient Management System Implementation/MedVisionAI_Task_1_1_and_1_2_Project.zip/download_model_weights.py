"""Fetch and cache the configured TorchXRayVision weights."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.model import load_chest_xray_model


if __name__ == "__main__":
    model = load_chest_xray_model()
    print(f"Cached {model.__class__.__name__} weights successfully.")

