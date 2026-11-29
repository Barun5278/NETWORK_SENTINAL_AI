# -*- coding: utf-8 -*-
"""Production interface for temporal attack forecasting and world model inference."""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
import torch
import joblib

from ml.temporal.schema import NetworkState, ForecastPrediction
from ml.forecasting.neural import TemporalWorldModel

logger = logging.getLogger(__name__)


class SentinelForecastEngine:
    """Inference engine for temporal attack forecasting.
    Loads trained PyTorch World Model checkpoints and pre-fitted sequence scalers
    to generate prospective threat predictions for upcoming time windows.
    """

    def __init__(
        self,
        model_path: str = "models/temporal/gru_world_model.pt",
        scaler_path: str = "data/processed/temporal/temporal_scaler.joblib",
        metadata_path: str = "data/processed/temporal/temporal_metadata.json"
    ):
        self.model_path = Path(model_path)
        self.scaler_path = Path(scaler_path)
        self.metadata_path = Path(metadata_path)
        self.is_loaded = False
        self.metadata: Dict[str, Any] = {}
        self.scaler = None
        self.model: Optional[TemporalWorldModel] = None

        if self.model_path.exists() and self.scaler_path.exists() and self.metadata_path.exists():
            self.load()

    def load(self):
        """Load model weights, scaler, and metadata."""
        with open(self.metadata_path, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        self.scaler = joblib.load(self.scaler_path)

        input_dim = self.metadata.get("input_dim", 15)
        hidden_dim = self.metadata.get("hidden_dim", 48)
        num_layers = self.metadata.get("num_layers", 1)
        
        # Detect rnn_type from model file name or metadata
        if "lstm" in str(self.model_path).lower():
            rnn_type = "lstm"
        elif "gru" in str(self.model_path).lower():
            rnn_type = "gru"
        else:
            rnn_type = self.metadata.get("rnn_type", "gru")

        self.model = TemporalWorldModel(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            rnn_type=rnn_type
        )
        self.model.load_state_dict(torch.load(self.model_path, map_location="cpu"))
        self.model.eval()
        self.is_loaded = True
        logger.info(f"Loaded {rnn_type.upper()} World Model for forecasting from {self.model_path}.")

    def forecast_next_window(
        self, recent_states: List[NetworkState], horizon_steps: int = 1
    ) -> ForecastPrediction:
        """Given the most recent lookback_steps NetworkStates, forecast state at t + horizon_steps."""
        if not self.is_loaded or self.model is None:
            raise RuntimeError("Forecast engine is not loaded.")

        lookback = self.metadata.get("lookback_steps", 10)
        if len(recent_states) < lookback:
            raise ValueError(f"Need at least {lookback} historical states, got {len(recent_states)}.")

        # Extract last lookback states
        selected = recent_states[-lookback:]
        raw_vecs = np.array([s.to_feature_vector() for s in selected], dtype=np.float32)  # (lookback, D)

        # Scale features
        D = raw_vecs.shape[1]
        scaled_vecs = self.scaler.transform(raw_vecs)  # (lookback, D)
        tensor_x = torch.from_numpy(scaled_vecs).unsqueeze(0).float()  # (1, lookback, D)

        with torch.no_grad():
            pred_vol, pred_threat = self.model(tensor_x)
            vol = float(pred_vol.item())
            prob = float(pred_threat.item())

        is_alert = prob >= 0.5
        if prob > 0.85 or vol > 100:
            risk = "CRITICAL"
        elif prob > 0.60 or vol > 40:
            risk = "HIGH"
        elif prob > 0.35 or vol > 10:
            risk = "MEDIUM"
        else:
            risk = "LOW"

        last_timestamp = selected[-1].end_time

        return ForecastPrediction(
            timestamp=last_timestamp,
            horizon_steps=horizon_steps,
            predicted_attack_volume=round(max(0.0, vol), 1),
            predicted_threat_probability=round(prob, 4),
            is_threat_alert=is_alert,
            risk_level=risk,
            model_name=self.metadata.get("model_name", "GRU World Model")
        )
