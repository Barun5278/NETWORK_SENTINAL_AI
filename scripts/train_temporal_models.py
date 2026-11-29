# -*- coding: utf-8 -*-
"""Training and benchmark evaluation script for temporal world models and attack forecasting."""

import sys
import json
import logging
from pathlib import Path
import numpy as np
import pandas as pd
import torch

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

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
logger = logging.getLogger("sentinel.train_temporal")


def main():
    root_dir = Path(__file__).resolve().parent.parent
    data_dir = root_dir / "data" / "processed" / "temporal"
    npz_path = data_dir / "temporal_sequences.npz"
    models_dir = root_dir / "models" / "temporal"
    models_dir.mkdir(parents=True, exist_ok=True)

    if not npz_path.exists():
        logger.error(f"Sequence datasets not found at {npz_path}. Please run scripts/prepare_temporal_data.py first.")
        sys.exit(1)

    logger.info("Loading preprocessed sequence datasets...")
    npz = np.load(npz_path)
    X_train, y_vol_train, y_threat_train = npz["X_train"], npz["y_vol_train"], npz["y_threat_train"]
    X_val, y_vol_val, y_threat_val = npz["X_val"], npz["y_vol_val"], npz["y_threat_val"]
    X_test, y_vol_test, y_threat_test = npz["X_test"], npz["y_vol_test"], npz["y_threat_test"]

    logger.info(f"Loaded datasets: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}.")
    logger.info(f"Input tensor shape: {X_train.shape} (Lookback={X_train.shape[1]}, Dim={X_train.shape[2]}).")

    evaluation_records = []

    # -------------------------------------------------------------
    # 1. Persistence Baseline
    # -------------------------------------------------------------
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

    # -------------------------------------------------------------
    # 2. Moving Average Baseline
    # -------------------------------------------------------------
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

    # -------------------------------------------------------------
    # 3. Classical ML Temporal Baseline (Ridge + Logistic Regression)
    # -------------------------------------------------------------
    logger.info("Training Model 3: Classical ML Temporal Baseline (Ridge + LogReg)...")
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

    # -------------------------------------------------------------
    # 4. GRU World Model
    # -------------------------------------------------------------
    logger.info("Training Model 4: GRU World Model (PyTorch, CPU)...")
    input_dim = X_train.shape[2]
    gru_trainer = WorldModelForecaster(
        input_dim=input_dim,
        hidden_dim=48,
        num_layers=1,
        rnn_type="gru",
        lr=0.003,
        epochs=30,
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

    # Save PyTorch GRU checkpoint
    gru_ckpt_path = models_dir / "gru_world_model.pt"
    torch.save(gru_trainer.model.state_dict(), gru_ckpt_path)
    logger.info(f"Saved GRU World Model checkpoint to {gru_ckpt_path}")

    eval_gru = TemporalForecastingEvaluator.evaluate_model(
        y_vol_true=y_vol_test,
        y_threat_true=y_threat_test,
        pred_vol=gru_vol,
        pred_threat_prob=gru_threat,
        model_name="GRU World Model (Champion)",
        threshold=0.5
    )
    evaluation_records.append(eval_gru)

    # -------------------------------------------------------------
    # 5. LSTM World Model
    # -------------------------------------------------------------
    logger.info("Training Model 5: LSTM World Model (PyTorch, CPU)...")
    lstm_trainer = WorldModelForecaster(
        input_dim=input_dim,
        hidden_dim=48,
        num_layers=1,
        rnn_type="lstm",
        lr=0.003,
        epochs=30,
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

    # Save PyTorch LSTM checkpoint
    lstm_ckpt_path = models_dir / "lstm_world_model.pt"
    torch.save(lstm_trainer.model.state_dict(), lstm_ckpt_path)
    logger.info(f"Saved LSTM World Model checkpoint to {lstm_ckpt_path}")

    eval_lstm = TemporalForecastingEvaluator.evaluate_model(
        y_vol_true=y_vol_test,
        y_threat_true=y_threat_test,
        pred_vol=lstm_vol,
        pred_threat_prob=lstm_threat,
        model_name="LSTM World Model",
        threshold=0.5
    )
    evaluation_records.append(eval_lstm)

    # -------------------------------------------------------------
    # Summary & Comparison Report
    # -------------------------------------------------------------
    df_compare = TemporalForecastingEvaluator.compare_models(evaluation_records)

    # Save JSON results
    eval_json_path = models_dir / "temporal_evaluation.json"
    with open(eval_json_path, "w", encoding="utf-8") as f:
        json.dump(evaluation_records, f, indent=2)
    logger.info(f"Saved evaluation metrics to {eval_json_path}")

    # Save CSV summary
    eval_csv_path = models_dir / "temporal_summary.csv"
    df_compare.to_csv(eval_csv_path, index=False)
    logger.info(f"Saved benchmark summary table to {eval_csv_path}")

    print("\n" + "=" * 80)
    print("SENTINELAI TEMPORAL ATTACK FORECASTING BENCHMARK (HELD-OUT TEST SET)")
    print("=" * 80)
    cols_display = [
        "model_name", "volume_mae", "volume_rmse",
        "threat_precision", "threat_recall", "threat_f1", "threat_pr_auc", "mae_improvement_pct"
    ]
    print(df_compare[cols_display].to_string(index=False))
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
