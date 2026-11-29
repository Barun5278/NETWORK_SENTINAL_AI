# -*- coding: utf-8 -*-
"""Production-ready offline inference pipeline for incoming flow vectors and batch CSVs."""

import json
import logging
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List, Union, Optional

from ml.preprocessing.cleaner import (
    clean_column_names,
    handle_infinite_and_nan,
    KNOWN_CONSTANT_COLS,
    KNOWN_DUPLICATE_COLS
)

logger = logging.getLogger(__name__)


class SentinelPredictor:
    """End-to-end inference engine: sanitizes raw flows, aligns feature vectors,
    scales using pre-fitted transformers, and produces predictions with confidence scores.
    """

    def __init__(
        self,
        model_path: str = "models/baselines/xgboost.joblib",
        metadata_path: str = "data/processed/feature_metadata.json",
        imputer_path: str = "data/processed/imputer.joblib",
        scaler_path: str = "data/processed/scaler.joblib"
    ):
        self.model_path = Path(model_path)
        self.metadata_path = Path(metadata_path)
        self.imputer_path = Path(imputer_path)
        self.scaler_path = Path(scaler_path)

        self._load_artifacts()

    def _load_artifacts(self):
        if not self.model_path.exists():
            raise FileNotFoundError(f"Trained model not found at {self.model_path}")
        if not self.metadata_path.exists():
            raise FileNotFoundError(f"Feature metadata not found at {self.metadata_path}")
        if not self.imputer_path.exists():
            raise FileNotFoundError(f"Imputer artifact not found at {self.imputer_path}")
        if not self.scaler_path.exists():
            raise FileNotFoundError(f"Scaler artifact not found at {self.scaler_path}")

        self.model = joblib.load(self.model_path)
        self.imputer = joblib.load(self.imputer_path)
        self.scaler = joblib.load(self.scaler_path)

        with open(self.metadata_path, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        self.expected_features: List[str] = self.metadata["feature_names"]
        logger.info(f"Initialized SentinelPredictor with {len(self.expected_features)} expected features.")

    def preprocess_raw_dataframe(self, df: pd.DataFrame) -> np.ndarray:
        """Sanitize, align, impute, and scale a raw dataframe into model-ready tensor."""
        df = clean_column_names(df.copy())
        
        # Check and align features
        for feat in self.expected_features:
            if feat not in df.columns:
                df[feat] = 0.0  # Impute missing feature column safely
                
        # Reorder strictly to expected feature order
        df_aligned = df[self.expected_features].copy()
        
        # Handle infinities and NaNs
        df_aligned = handle_infinite_and_nan(df_aligned, self.expected_features)
        
        # Apply fitted imputer & scaler
        imputed = self.imputer.transform(df_aligned)
        scaled = self.scaler.transform(imputed).astype(np.float32)
        return scaled

    def predict(self, raw_input: Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]]) -> Dict[str, Any]:
        """Generate binary prediction, probabilities, and risk score for input flow(s)."""
        if isinstance(raw_input, dict):
            df = pd.DataFrame([raw_input])
        elif isinstance(raw_input, list):
            df = pd.DataFrame(raw_input)
        elif isinstance(raw_input, pd.DataFrame):
            df = raw_input
        else:
            raise TypeError("Input must be a DataFrame, list of dicts, or single dict.")

        X = self.preprocess_raw_dataframe(df)
        preds = self.model.predict(X)
        
        probs = None
        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(X)
            attack_probs = probs[:, 1] if probs.shape[1] == 2 else probs.max(axis=1)
        else:
            attack_probs = preds.astype(float)

        results = []
        for i in range(len(df)):
            pred_val = int(preds[i])
            prob_val = float(attack_probs[i])
            results.append({
                "prediction": "ATTACK" if pred_val == 1 else "BENIGN",
                "is_attack": bool(pred_val == 1),
                "attack_probability": round(prob_val, 4),
                "risk_score": round(prob_val * 100, 1),
                "severity": "CRITICAL" if prob_val > 0.85 else ("HIGH" if prob_val > 0.60 else ("MEDIUM" if prob_val > 0.35 else "LOW"))
            })

        return {
            "predictions": results,
            "total_flows": len(df),
            "attack_count": sum(1 for r in results if r["is_attack"]),
            "benign_count": sum(1 for r in results if not r["is_attack"])
        }
