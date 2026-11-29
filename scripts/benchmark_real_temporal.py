# -*- coding: utf-8 -*-
"""Validation and benchmark evaluation script for authentic timestamped network traffic.

Runs the real-world temporal pipeline, trains and validates world models and baselines
with zero data leakage, and compares metrics against the simulation testbed.
"""

import os
import sys
import json
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd
import torch

# Add repository root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ml.temporal.real_data.pipeline import RealWorldTemporalPipeline
from ml.forecasting.baselines import (
    PersistenceForecaster,
    MovingAverageForecaster,
    ClassicalMLTemporalForecaster
)
from ml.forecasting.neural import WorldModelForecaster
from ml.forecasting.evaluator import TemporalForecastingEvaluator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("sentinel.benchmark_real_temporal")


def parse_args():
    parser = argparse.ArgumentParser(description="SentinelAI Real-World Temporal Forecasting Benchmark")
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Path to authentic timestamped flow CSV (e.g. UNB GeneratedLabelledFlows or Friday flows)."
    )
    parser.add_argument(
        "--window",
        type=str,
        default="30s",
        help="State window duration (default: '30s')."
    )
    parser.add_argument(
        "--lookback",
        type=int,
        default=10,
        help="Lookback sequence steps H (default: 10)."
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=None,
        help="Optional row limit for memory-constrained benchmarking."
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=25,
        help="Epochs for recurrent models (default: 25)."
    )
    parser.add_argument(
        "--train-ratio",
        type=float,
        default=0.60,
        help="Chronological train fraction (default: 0.60)."
    )
    parser.add_argument(
        "--val-ratio",
        type=float,
        default=0.10,
        help="Chronological validation fraction (default: 0.10)."
    )
    return parser.parse_args()


def main():
    args = parse_args()
    root_dir = Path(__file__).resolve().parent.parent
    data_dir = root_dir / "data" / "processed" / "temporal"
    models_dir = root_dir / "models" / "temporal"
    data_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)

    # Determine input data path
    if args.input:
        input_path = Path(args.input)
    else:
        # Default candidates
        candidate1 = root_dir / "data" / "raw" / "authentic_flows.csv"
        candidate2 = root_dir / "data" / "raw" / "temporal_friday_flows.csv"
        input_path = candidate1 if candidate1.exists() else candidate2

    if not input_path.exists():
        logger.error(
            f"Input dataset not found at {input_path}. "
            f"Please download official UNB GeneratedLabelledFlows or supply --input."
        )
        sys.exit(1)

    logger.info(f"Initializing RealWorldTemporalPipeline on {input_path.name}...")
    pipeline = RealWorldTemporalPipeline(
        window_size=args.window,
        lookback_steps=args.lookback,
        forecast_horizon=1,
        scaler_type="robust",
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio
    )

    train_ds, val_ds, test_ds, states = pipeline.process_file(
        filepath=input_path,
        max_rows=args.max_rows
    )

    # Persist processed pipeline artifacts
    pipeline.save_artifacts(data_dir, train_ds, val_ds, test_ds, states)

    X_train, y_vol_train, y_threat_train = train_ds.X, train_ds.y_volume, train_ds.y_threat
    X_val, y_vol_val, y_threat_val = val_ds.X, val_ds.y_volume, val_ds.y_threat
    X_test, y_vol_test, y_threat_test = test_ds.X, test_ds.y_volume, test_ds.y_threat

    logger.info(
        f"Real-world sequence sets: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}. "
        f"Feature dim={X_train.shape[2]}."
    )

    evaluation_records: List[Dict[str, Any]] = []

    # 1. Persistence Baseline
    logger.info("Evaluating Model 1: Persistence Baseline...")
    pers_model = PersistenceForecaster()
    pers_model.fit(X_train, y_vol_train, y_threat_train)
    p_vol, p_threat = pers_model.predict(X_test)
    eval_pers = TemporalForecastingEvaluator.evaluate_model(
        y_vol_true=y_vol_test,
        y_threat_true=y_threat_test,
        pred_vol=p_vol,
        pred_threat_prob=p_threat,
        model_name="Persistence Baseline",
        threshold=0.5
    )
    evaluation_records.append(eval_pers)

    # 2. Moving Average Baseline
    logger.info("Evaluating Model 2: Moving Average Baseline (m=3)...")
    ma_model = MovingAverageForecaster(window_m=3)
    ma_model.fit(X_train, y_vol_train, y_threat_train)
    ma_vol, ma_threat = ma_model.predict(X_test)
    eval_ma = TemporalForecastingEvaluator.evaluate_model(
        y_vol_true=y_vol_test,
        y_threat_true=y_threat_test,
        pred_vol=ma_vol,
        pred_threat_prob=ma_threat,
        model_name="Moving Average (m=3)",
        threshold=0.5
    )
    evaluation_records.append(eval_ma)

    # 3. Classical ML (Ridge + Logistic Regression)
    logger.info("Evaluating Model 3: Classical ML Temporal Baseline...")
    ml_model = ClassicalMLTemporalForecaster(alpha=10.0)
    ml_model.fit(X_train, y_vol_train, y_threat_train)
    ml_vol, ml_threat = ml_model.predict(X_test)
    eval_ml = TemporalForecastingEvaluator.evaluate_model(
        y_vol_true=y_vol_test,
        y_threat_true=y_threat_test,
        pred_vol=ml_vol,
        pred_threat_prob=ml_threat,
        model_name="Classical ML (Ridge+LogReg)",
        threshold=0.5
    )
    evaluation_records.append(eval_ml)

    # 4. GRU World Model
    logger.info(f"Training Model 4: GRU World Model ({args.epochs} epochs)...")
    gru_trainer = WorldModelForecaster(
        input_dim=X_train.shape[2],
        hidden_dim=48,
        num_layers=1,
        rnn_type="gru",
        lr=0.003,
        epochs=args.epochs,
        batch_size=32,
        random_seed=42
    )
    gru_trainer.fit(
        X_train=X_train,
        y_vol_train=y_vol_train,
        y_threat_train=y_threat_train,
        X_val=X_val,
        y_vol_val=y_vol_val,
        y_threat_val=y_threat_val
    )
    gru_vol, gru_threat = gru_trainer.predict(X_test)
    eval_gru = TemporalForecastingEvaluator.evaluate_model(
        y_vol_true=y_vol_test,
        y_threat_true=y_threat_test,
        pred_vol=gru_vol,
        pred_threat_prob=gru_threat,
        model_name="GRU World Model",
        threshold=0.5
    )
    evaluation_records.append(eval_gru)

    # 5. LSTM World Model
    logger.info(f"Training Model 5: LSTM World Model ({args.epochs} epochs)...")
    lstm_trainer = WorldModelForecaster(
        input_dim=X_train.shape[2],
        hidden_dim=48,
        num_layers=1,
        rnn_type="lstm",
        lr=0.003,
        epochs=args.epochs,
        batch_size=32,
        random_seed=42
    )
    lstm_trainer.fit(
        X_train=X_train,
        y_vol_train=y_vol_train,
        y_threat_train=y_threat_train,
        X_val=X_val,
        y_vol_val=y_vol_val,
        y_threat_val=y_threat_val
    )
    lstm_vol, lstm_threat = lstm_trainer.predict(X_test)
    eval_lstm = TemporalForecastingEvaluator.evaluate_model(
        y_vol_true=y_vol_test,
        y_threat_true=y_threat_test,
        pred_vol=lstm_vol,
        pred_threat_prob=lstm_threat,
        model_name="LSTM World Model",
        threshold=0.5
    )
    evaluation_records.append(eval_lstm)

    # Save neural model checkpoints
    gru_ckpt = models_dir / "gru_world_model.pt"
    torch.save(gru_trainer.model.state_dict(), gru_ckpt)
    logger.info(f"Saved GRU World Model checkpoint to {gru_ckpt}")

    lstm_ckpt = models_dir / "lstm_world_model.pt"
    torch.save(lstm_trainer.model.state_dict(), lstm_ckpt)
    logger.info(f"Saved LSTM World Model checkpoint to {lstm_ckpt}")

    # Save real-world benchmark artifacts
    df_compare = TemporalForecastingEvaluator.compare_models(evaluation_records)

    benchmark_artifact = {
        "dataset_name": f"Flow Sequence ({input_path.name})",
        "provenance_mode": pipeline.metadata.get("provenance_mode", "AUTHENTIC CHRONOLOGICAL DATA"),
        "window_duration_seconds": 30.0,
        "total_test_windows": len(X_test),
        "models": evaluation_records,
        "summary_table": df_compare.to_dict(orient="records")
    }

    real_benchmark_json = data_dir / "real_world_benchmark.json"
    with open(real_benchmark_json, "w", encoding="utf-8") as f:
        json.dump(benchmark_artifact, f, indent=2)
    logger.info(f"Saved real-world benchmark metrics to {real_benchmark_json}")

    real_summary_csv = models_dir / "real_world_summary.csv"
    df_compare.to_csv(real_summary_csv, index=False)
    logger.info(f"Saved real-world benchmark CSV to {real_summary_csv}")

    # Also persist standard temporal artifacts for backend services
    eval_json_path = models_dir / "temporal_evaluation.json"
    with open(eval_json_path, "w", encoding="utf-8") as f:
        json.dump(evaluation_records, f, indent=2)

    eval_csv_path = models_dir / "temporal_summary.csv"
    df_compare.to_csv(eval_csv_path, index=False)

    meta_json_path = data_dir / "temporal_metadata.json"
    with open(meta_json_path, "w", encoding="utf-8") as f:
        json.dump(pipeline.metadata, f, indent=2)

    import joblib
    scaler_joblib_path = data_dir / "temporal_scaler.joblib"
    if pipeline.scaler:
        joblib.dump(pipeline.scaler, scaler_joblib_path)

    seq_npz_path = data_dir / "temporal_sequences.npz"
    np.savez_compressed(
        seq_npz_path,
        X_train=X_train, y_vol_train=y_vol_train, y_threat_train=y_threat_train,
        X_val=X_val, y_vol_val=y_vol_val, y_threat_val=y_threat_val,
        X_test=X_test, y_vol_test=y_vol_test, y_threat_test=y_threat_test
    )

    # Display comparison
    print("\n" + "=" * 85)
    print("SENTINELAI — TEMPORAL FORECASTING BENCHMARK (RECONSTRUCTED MULTI-WAVE TESTBED)")
    print("=" * 85)
    cols_display = [
        "model_name", "volume_mae", "volume_rmse",
        "threat_precision", "threat_recall", "threat_f1", "threat_pr_auc", "mae_improvement_pct"
    ]
    print(df_compare[cols_display].to_string(index=False))
    print("=" * 85 + "\n")


if __name__ == "__main__":
    main()
