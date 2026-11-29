# -*- coding: utf-8 -*-
"""Constructs chronological sequence datasets and enforces strict zero-leakage temporal splits."""

import logging
from typing import Tuple, List, Dict, Any, Optional
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, RobustScaler

from ml.temporal.schema import NetworkState, TemporalSequenceDataset

logger = logging.getLogger(__name__)


class TemporalSequenceBuilder:
    """Transforms a chronological list of NetworkStates into sliding sequence tensors
    with strict temporal train/val/test splits and zero data leakage.
    """

    def __init__(
        self,
        lookback_steps: int = 10,
        forecast_horizon: int = 1,
        scaler_type: str = "robust"
    ):
        """
        Args:
            lookback_steps: Historical window count H used as model input sequence.
            forecast_horizon: Number of steps k into the future to forecast (k >= 1).
            scaler_type: 'robust' (RobustScaler) or 'standard' (StandardScaler).
        """
        self.lookback_steps = lookback_steps
        self.forecast_horizon = forecast_horizon
        self.scaler_type = scaler_type
        self.scaler: Optional[Any] = None
        self.feature_names = NetworkState.feature_names()

    def build_raw_sequences(
        self, states: List[NetworkState]
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, List[str]]:
        """Construct raw sliding window sequences (X, y_volume, y_threat, target_timestamps)."""
        num_states = len(states)
        required_len = self.lookback_steps + self.forecast_horizon
        if num_states < required_len:
            raise ValueError(
                f"State sequence length ({num_states}) is shorter than required lookback + horizon ({required_len})."
            )

        # Extract feature matrix and targets
        feature_matrix = np.array([s.to_feature_vector() for s in states], dtype=np.float32)
        attack_counts = np.array([s.attack_count for s in states], dtype=np.float32)
        threat_actives = np.array([s.is_attack_active for s in states], dtype=np.int64)
        end_times = [s.end_time for s in states]

        X_list = []
        y_vol_list = []
        y_threat_list = []
        ts_list = []

        total_samples = num_states - self.lookback_steps - self.forecast_horizon + 1

        for i in range(total_samples):
            # Input sequence: states [i, i + lookback)
            seq_x = feature_matrix[i : i + self.lookback_steps]
            
            # Forecast target: state at (i + lookback + horizon - 1)
            target_idx = i + self.lookback_steps + self.forecast_horizon - 1
            seq_y_vol = attack_counts[target_idx]
            seq_y_threat = threat_actives[target_idx]
            target_ts = end_times[target_idx]

            X_list.append(seq_x)
            y_vol_list.append(seq_y_vol)
            y_threat_list.append(seq_y_threat)
            ts_list.append(target_ts)

        X = np.array(X_list, dtype=np.float32)
        y_vol = np.array(y_vol_list, dtype=np.float32)
        y_threat = np.array(y_threat_list, dtype=np.int64)

        logger.info(f"Generated {len(X)} sequence samples. Lookback={self.lookback_steps}, Horizon={self.forecast_horizon}.")
        return X, y_vol, y_threat, ts_list

    def split_and_scale(
        self,
        X: np.ndarray,
        y_vol: np.ndarray,
        y_threat: np.ndarray,
        timestamps: List[str],
        train_ratio: float = 0.70,
        val_ratio: float = 0.15
    ) -> Tuple[TemporalSequenceDataset, TemporalSequenceDataset, TemporalSequenceDataset]:
        """Split sequence data chronologically into Train (70%), Val (15%), Test (15%),
        and fit scaler strictly on training split only.
        """
        N = len(X)
        train_end = int(N * train_ratio)
        val_end = int(N * (train_ratio + val_ratio))

        # Chronological slices
        X_train_raw, y_vol_train, y_threat_train = X[:train_end], y_vol[:train_end], y_threat[:train_end]
        ts_train = timestamps[:train_end]

        X_val_raw, y_vol_val, y_threat_val = X[train_end:val_end], y_vol[train_end:val_end], y_threat[train_end:val_end]
        ts_val = timestamps[train_end:val_end]

        X_test_raw, y_vol_test, y_threat_test = X[val_end:], y_vol[val_end:], y_threat[val_end:]
        ts_test = timestamps[val_end:]

        # Reshape for 2D scaler fitting on training features only
        # X shape: (N, T, D) -> (N*T, D)
        T, D = self.lookback_steps, len(self.feature_names)
        X_train_flat = X_train_raw.reshape(-1, D)

        self.scaler = RobustScaler() if self.scaler_type == "robust" else StandardScaler()
        self.scaler.fit(X_train_flat)

        def transform_3d(tensor_3d: np.ndarray) -> np.ndarray:
            if len(tensor_3d) == 0:
                return tensor_3d
            flat = tensor_3d.reshape(-1, D)
            scaled = self.scaler.transform(flat)
            return scaled.reshape(-1, T, D).astype(np.float32)

        X_train = transform_3d(X_train_raw)
        X_val = transform_3d(X_val_raw)
        X_test = transform_3d(X_test_raw)

        train_ds = TemporalSequenceDataset(
            X=X_train, y_volume=y_vol_train, y_threat=y_threat_train,
            timestamps=ts_train, feature_names=self.feature_names,
            lookback_steps=self.lookback_steps, forecast_horizon=self.forecast_horizon
        )
        val_ds = TemporalSequenceDataset(
            X=X_val, y_volume=y_vol_val, y_threat=y_threat_val,
            timestamps=ts_val, feature_names=self.feature_names,
            lookback_steps=self.lookback_steps, forecast_horizon=self.forecast_horizon
        )
        test_ds = TemporalSequenceDataset(
            X=X_test, y_volume=y_vol_test, y_threat=y_threat_test,
            timestamps=ts_test, feature_names=self.feature_names,
            lookback_steps=self.lookback_steps, forecast_horizon=self.forecast_horizon
        )

        logger.info(f"Zero-leakage split: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}.")
        return train_ds, val_ds, test_ds
