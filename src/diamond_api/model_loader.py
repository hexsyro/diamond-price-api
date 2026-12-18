"""Loads the saved pipeline once at application startup."""

import joblib
import json
import sklearn


def load_model(path):
    try:
        pipeline=joblib.load(f"{path}/diamond_pipeline.joblib")
    except FileNotFoundError:
        raise RuntimeError(f"'{path}/diamond_pipeline.joblib' file not found!")
    
    try:
        with open(f"{path}/diamond_pipeline_metadata.json", "r") as f:
            metadata=json.load(f)
        if not metadata["sklearn_version"] == sklearn.__version__:
            raise Warning("scikit-learn version is outdated...")
    except FileNotFoundError:
        raise RuntimeError(f"'{path}/diamond_pipeline_metadata.json' file not found!")
    
    return pipeline, metadata

