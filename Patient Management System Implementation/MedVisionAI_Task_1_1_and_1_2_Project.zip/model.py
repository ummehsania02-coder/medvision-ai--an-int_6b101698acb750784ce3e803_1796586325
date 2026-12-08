"""Lazy TorchXRayVision model loader; call only when inference is needed."""

from functools import lru_cache

import torchxrayvision as xrv

from .settings import MODEL_CACHE_DIR, MODEL_WEIGHTS


@lru_cache(maxsize=1)
def load_chest_xray_model():
    """Load DenseNet-121 and cache its pretrained weights outside the source tree."""
    MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    model = xrv.models.DenseNet(
        weights=MODEL_WEIGHTS,
        cache_dir=str(MODEL_CACHE_DIR),
    )
    model.eval()
    return model

