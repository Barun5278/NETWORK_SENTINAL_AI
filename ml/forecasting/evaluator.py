# -*- coding: utf-8 -*-
"""Comprehensive evaluation suite for temporal attack forecasting and world models."""

import math
import logging
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    roc_auc_score,
    confusion_matrix
)

logger = logging.getLogger(__name__)


class TemporalForecastingEvaluator:
    """Evaluates volume regression, threat classification, and predictive lead time
    strictly on future held-out test splits.
    """

    @staticmethod
    def evaluate_model(
        y_vol_true: np.ndarray,
        y_threat_true: np.ndarray,
        pred_vol: np.ndarray,
        pred_threat_prob: np.ndarray,
        model_name: str,
        threshold: float = 0.5,
        window_duration_sec: float = 30.0
    ) -> Dict[str, Any]:
        """Compute all volume, threat classification, and lead-time metrics."""
        # Volume regression metrics
        mae = float(mean_absolute_error(y_vol_true, pred_vol))
        rmse = float(math.sqrt(mean_squared_error(y_vol_true, pred_vol)))

        # Binary classification predictions
        pred_threat_binary = (pred_threat_prob >= threshold).astype(int)

        # Handle edge cases where test set might have single class
        unique_classes = np.unique(y_threat_true)
        has_both_classes = len(unique_classes) > 1

        prec = float(precision_score(y_threat_true, pred_threat_binary, zero_division=0))
        rec = float(recall_score(y_threat_true, pred_threat_binary, zero_division=0))
        f1 = float(f1_score(y_threat_true, pred_threat_binary, zero_division=0))

        pr_auc = float(average_precision_score(y_threat_true, pred_threat_prob)) if has_both_classes else 0.0
        roc_auc = float(roc_auc_score(y_threat_true, pred_threat_prob)) if has_both_classes else 0.0

        cm = confusion_matrix(y_threat_true, pred_threat_binary, labels=[0, 1]).tolist()

        # Lead time calculation: check onset transitions (0 -> 1)
        # Find index where transition to attack occurs
        transitions = []
        for i in range(1, len(y_threat_true)):
            if y_threat_true[i - 1] == 0 and y_threat_true[i] == 1:
                transitions.append(i)

        lead_time_hits = 0
        for idx in transitions:
            if pred_threat_prob[idx] >= threshold:
                lead_time_hits += 1

        lead_time_accuracy = float(lead_time_hits / max(1, len(transitions)))

        return {
            "model_name": model_name,
            "volume_mae": round(mae, 2),
            "volume_rmse": round(rmse, 2),
            "threat_precision": round(prec, 4),
            "threat_recall": round(rec, 4),
            "threat_f1": round(f1, 4),
            "threat_pr_auc": round(pr_auc, 4),
            "threat_roc_auc": round(roc_auc, 4),
            "onset_transitions_detected": f"{lead_time_hits}/{len(transitions)}",
            "onset_lead_accuracy": round(lead_time_accuracy, 4),
            "lead_time_seconds": window_duration_sec,
            "confusion_matrix": cm
        }

    @classmethod
    def compare_models(
        cls,
        eval_results: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Create a comparative benchmark table against the persistence baseline."""
        df = pd.DataFrame(eval_results)
        
        # Calculate % improvement over persistence if present
        persistence_row = df[df["model_name"].str.contains("Persistence", case=False)]
        if not persistence_row.empty:
            base_mae = persistence_row["volume_mae"].iloc[0]
            df["mae_improvement_pct"] = [
                round(((base_mae - val) / max(0.01, base_mae)) * 100, 2)
                for val in df["volume_mae"]
            ]
        return df
