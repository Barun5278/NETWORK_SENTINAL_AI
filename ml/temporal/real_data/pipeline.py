# -*- coding: utf-8 -*-
"""End-to-end preprocessing, windowing, and sequence building for authentic timestamped network traffic."""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
import joblib

from ml.temporal.schema import NetworkState, TemporalSequenceDataset
from ml.temporal.state_builder import NetworkStateBuilder
from ml.temporal.sequence_builder import TemporalSequenceBuilder
from ml.temporal.real_data.loader import (
    UNBFlowDataLoader,
    validate_real_flow_schema,
    parse_unb_timestamp,
)

logger = logging.getLogger(__name__)


class RealWorldTemporalPipeline:
    """Orchestrates genuine timestamped network flow records into zero-leakage
    macro-state sequence tensors for temporal world modeling.
    """

    def __init__(
        self,
        window_size: str = "30s",
        lookback_steps: int = 10,
        forecast_horizon: int = 1,
        min_flows_per_window: int = 1,
        scaler_type: str = "robust",
        train_ratio: float = 0.70,
        val_ratio: float = 0.15
    ):
        """
        Args:
            window_size: Aggregation duration per macro state (e.g. '30s', '60s').
            lookback_steps: Historical context windows H for sequence tensors.
            forecast_horizon: Future lead step k (k=1 corresponds to window_size ahead).
            min_flows_per_window: Minimum flows required to form a valid state window.
            scaler_type: 'robust' or 'standard'.
            train_ratio: Chronological fraction allocated to training set.
            val_ratio: Chronological fraction allocated to validation set.
        """
        self.window_size = window_size
        self.lookback_steps = lookback_steps
        self.forecast_horizon = forecast_horizon
        self.min_flows_per_window = min_flows_per_window
        self.scaler_type = scaler_type
        self.train_ratio = train_ratio
        self.val_ratio = val_ratio
        
        self.loader = UNBFlowDataLoader(drop_topological_ids=False, handle_inf_nan=True)
        self.state_builder = NetworkStateBuilder(
            window_size=self.window_size,
            min_flows_per_window=self.min_flows_per_window
        )
        self.sequence_builder = TemporalSequenceBuilder(
            lookback_steps=self.lookback_steps,
            forecast_horizon=self.forecast_horizon,
            scaler_type=self.scaler_type
        )
        self.scaler = None
        self.metadata: Dict[str, Any] = {}

    def process_file(
        self,
        filepath: Union[str, Path],
        max_rows: Optional[int] = None
    ) -> Tuple[TemporalSequenceDataset, TemporalSequenceDataset, TemporalSequenceDataset, List[NetworkState]]:
        """Process an authentic CSV file into train/val/test sequence datasets.
        
        Args:
            filepath: Path to authentic timestamped CSV file.
            max_rows: Optional maximum rows to load.
            
        Returns:
            (train_ds, val_ds, test_ds, states)
        """
        df_raw = self.loader.load_and_clean_file(filepath, max_rows=max_rows)
        return self.process_dataframe(df_raw, source_name=Path(filepath).name)

    def process_dataframe(
        self,
        df: pd.DataFrame,
        source_name: str = "Authentic UNB Ingestion"
    ) -> Tuple[TemporalSequenceDataset, TemporalSequenceDataset, TemporalSequenceDataset, List[NetworkState]]:
        """Transform a preloaded, timestamped flow DataFrame into sequence datasets.
        
        Args:
            df: DataFrame containing authentic timestamped flow records.
            source_name: Name of the input data source.
            
        Returns:
            (train_ds, val_ds, test_ds, states)
        """
        if df.empty:
            raise ValueError("Input DataFrame is empty. Cannot construct temporal pipeline.")

        is_valid, missing = validate_real_flow_schema(df)
        if not is_valid:
            logger.warning(f"Schema validation warning: missing expected column categories: {missing}")

        diagnostics = self.loader.compute_diagnostics(df)
        logger.info(f"Loaded {diagnostics.get('total_flow_count', len(df))} flows from {source_name}.")

        # Pre-parse timestamps using robust multi-format UNB parser
        ts_col = self.loader._get_timestamp_column(df)
        if ts_col:
            df = df.copy()
            df[ts_col] = parse_unb_timestamp(df[ts_col])

        # 1. Aggregate chronological flows into macro network-state windows
        states = self.state_builder.process_flows(df)
        if len(states) < (self.lookback_steps + self.forecast_horizon + 5):
            raise ValueError(
                f"Generated only {len(states)} state windows, which is insufficient for "
                f"lookback={self.lookback_steps} and horizon={self.forecast_horizon}."
            )

        # 2. Build sliding sequences
        X, y_vol, y_threat, timestamps = self.sequence_builder.build_raw_sequences(states)

        # 3. Strictly chronological train/val/test split with zero leakage scaling
        train_ds, val_ds, test_ds = self.sequence_builder.split_and_scale(
            X, y_vol, y_threat, timestamps,
            train_ratio=self.train_ratio,
            val_ratio=self.val_ratio
        )
        self.scaler = self.sequence_builder.scaler

        # 4. Compute split metrics & sequence distribution
        has_topological = all(any(k in c.lower() for c in df.columns) for k in ["flow id", "source ip", "protocol"])
        provenance_tier = "AUTHENTIC CHRONOLOGICAL DATA" if has_topological else "RECONSTRUCTED TEMPORAL TESTBED"

        self.metadata = {
            "source_dataset": source_name,
            "provenance_mode": provenance_tier,
            "window_size": self.window_size,
            "window_delta_sec": self.state_builder.window_delta_sec,
            "lookback_steps": self.lookback_steps,
            "forecast_horizon": self.forecast_horizon,
            "num_macro_states": len(states),
            "num_sequence_samples": len(X),
            "scaler_type": self.scaler_type,
            "splits": {
                "train_samples": len(train_ds.X),
                "val_samples": len(val_ds.X),
                "test_samples": len(test_ds.X),
                "train_attack_ratio": float(np.mean(train_ds.y_threat)),
                "val_attack_ratio": float(np.mean(val_ds.y_threat)),
                "test_attack_ratio": float(np.mean(test_ds.y_threat)),
            },
            "diagnostics": diagnostics,
            "feature_names": NetworkState.feature_names()
        }

        logger.info(
            f"RealWorldTemporalPipeline completed: {len(X)} sequences -> "
            f"Train={len(train_ds.X)}, Val={len(val_ds.X)}, Test={len(test_ds.X)}."
        )
        return train_ds, val_ds, test_ds, states

    def save_artifacts(
        self,
        output_dir: Union[str, Path],
        train_ds: TemporalSequenceDataset,
        val_ds: TemporalSequenceDataset,
        test_ds: TemporalSequenceDataset,
        states: List[NetworkState]
    ) -> Dict[str, str]:
        """Persist processed authentic sequence tensors, scaler, states, and metadata."""
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        npz_file = out_path / "real_temporal_sequences.npz"
        np.savez_compressed(
            npz_file,
            X_train=train_ds.X, y_vol_train=train_ds.y_volume, y_threat_train=train_ds.y_threat,
            X_val=val_ds.X, y_vol_val=val_ds.y_volume, y_threat_val=val_ds.y_threat,
            X_test=test_ds.X, y_vol_test=test_ds.y_volume, y_threat_test=test_ds.y_threat
        )

        scaler_file = out_path / "real_temporal_scaler.joblib"
        if self.scaler:
            joblib.dump(self.scaler, scaler_file)

        meta_file = out_path / "real_temporal_metadata.json"
        with open(meta_file, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, indent=2)

        df_states = self.state_builder.to_dataframe(states)
        states_file = out_path / "real_temporal_states.csv"
        df_states.to_csv(states_file, index=False)

        logger.info(f"Saved real-world temporal artifacts to {out_path}.")
        return {
            "sequences": str(npz_file),
            "scaler": str(scaler_file),
            "metadata": str(meta_file),
            "states": str(states_file)
        }
