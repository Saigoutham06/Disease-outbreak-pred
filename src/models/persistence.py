"""Model persistence and serialization using Joblib."""

import os
from pathlib import Path
from typing import List, Optional
import joblib
from src.models.trainer import TrainedModelPackage


MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "models"


def save_model(
    package: TrainedModelPackage,
    filename: Optional[str] = None
) -> Path:
    """Saves a TrainedModelPackage to disk in the models directory."""
    os.makedirs(MODELS_DIR, exist_ok=True)
    if filename is None:
        filename = f"{package.model_id}.joblib"
    
    file_path = MODELS_DIR / filename
    joblib.dump(package, file_path)
    return file_path


def load_model(filepath_or_name: str) -> TrainedModelPackage:
    """Loads a TrainedModelPackage from a file path or filename in the models directory."""
    target_path = Path(filepath_or_name)
    if not target_path.is_absolute():
        target_path = MODELS_DIR / filepath_or_name

    if not target_path.exists():
        raise FileNotFoundError(f"Model artifact not found at: {target_path}")

    package = joblib.load(target_path)
    if not isinstance(package, TrainedModelPackage):
        raise ValueError(f"Loaded artifact is not a valid TrainedModelPackage: {type(package)}")

    return package


def get_latest_model() -> Optional[TrainedModelPackage]:
    """Finds and loads the most recently created model in the models directory."""
    if not MODELS_DIR.exists():
        return None

    model_files = list(MODELS_DIR.glob("*.joblib"))
    if not model_files:
        return None

    latest_file = max(model_files, key=lambda f: f.stat().st_mtime)
    return load_model(str(latest_file))
