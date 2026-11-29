# -*- coding: utf-8 -*-
"""Data preparation script for temporal attack forecasting and world model sequence datasets."""

import sys
import json
import logging
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ml.temporal.dataset_generator import generate_chronological_cic_dataset
from ml.temporal.state_builder import NetworkStateBuilder
from ml.temporal.sequence_builder import TemporalSequenceBuilder

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("sentinel.prepare_temporal")


def main():
    root_dir = Path(__file__).resolve().parent.parent
    zip_path = root_dir / "MachineLearningCSV.zip"
    raw_temporal_csv = root_dir / "data" / "raw" / "temporal_friday_flows.csv"
    processed_dir = root_dir / "data" / "processed" / "temporal"
    processed_dir.mkdir(parents=True, exist_ok=True)

    logger.info("=== STEP 1: Constructing Authentic Chronological Flow Dataset ===")
    if not raw_temporal_csv.exists():
        logger.info(f"Generating chronological Friday flow dataset from {zip_path}...")
        generate_chronological_cic_dataset(
            zip_path=str(zip_path),
            output_csv_path=str(raw_temporal_csv),
            sample_size=50000,
            random_seed=42
        )
    else:
        logger.info(f"Using existing raw chronological dataset at {raw_temporal_csv}")

    logger.info("=== STEP 2: Building Time-Windowed Network States ===")
    df_raw = pd.read_csv(raw_temporal_csv)
    logger.info(f"Read {len(df_raw)} raw timestamped flow records.")

    state_builder = NetworkStateBuilder(window_size="30s", min_flows_per_window=1)
    states = state_builder.process_flows(df_raw, timestamp_col="Timestamp")
    logger.info(f"Constructed {len(states)} macro network-state windows.")

    df_states = state_builder.to_dataframe(states)
    states_csv = processed_dir / "network_states.csv"
    df_states.to_csv(states_csv, index=False)
    logger.info(f"Saved network states table to {states_csv}")

    logger.info("=== STEP 3: Constructing Sequence Tensors & Zero-Leakage Chronological Split ===")
    lookback_steps = 10  # 10 windows of 30s = 5 minutes lookback history
    forecast_horizon = 1  # 1 window = 30 seconds ahead forecast

    seq_builder = TemporalSequenceBuilder(
        lookback_steps=lookback_steps,
        forecast_horizon=forecast_horizon,
        scaler_type="robust"
    )

    X_raw, y_vol, y_threat, timestamps = seq_builder.build_raw_sequences(states)
    logger.info(f"Total sequence pairs: {len(X_raw)}, Shape: {X_raw.shape}")

    train_ds, val_ds, test_ds = seq_builder.split_and_scale(
        X_raw, y_vol, y_threat, timestamps,
        train_ratio=0.70,
        val_ratio=0.15
    )

    # Save sequence tensors
    npz_path = processed_dir / "temporal_sequences.npz"
    np.savez_compressed(
        npz_path,
        X_train=train_ds.X,
        y_vol_train=train_ds.y_volume,
        y_threat_train=train_ds.y_threat,
        X_val=val_ds.X,
        y_vol_val=val_ds.y_volume,
        y_threat_val=val_ds.y_threat,
        X_test=test_ds.X,
        y_vol_test=test_ds.y_volume,
        y_threat_test=test_ds.y_threat
    )
    logger.info(f"Saved compressed sequence datasets to {npz_path}")

    # Save fitted scaler
    scaler_path = processed_dir / "temporal_scaler.joblib"
    joblib.dump(seq_builder.scaler, scaler_path)
    logger.info(f"Saved fitted RobustScaler to {scaler_path}")

    # Save metadata
    meta = {
        "dataset_name": "CIC-IDS2017 Friday Chronological Progression",
        "total_flows": len(df_raw),
        "total_states": len(states),
        "window_size_sec": 30.0,
        "lookback_steps": lookback_steps,
        "forecast_horizon": forecast_horizon,
        "input_dim": len(seq_builder.feature_names),
        "feature_names": seq_builder.feature_names,
        "splits": {
            "train": len(train_ds.X),
            "val": len(val_ds.X),
            "test": len(test_ds.X)
        },
        "target_variables": {
            "volume": "Future attack flow count (regression)",
            "threat": "Future attack occurrence active (binary classification)"
        }
    }
    meta_path = processed_dir / "temporal_metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    logger.info(f"Saved metadata configuration to {meta_path}")

    logger.info("Temporal data preparation completed successfully!")


if __name__ == "__main__":
    main()
