# -*- coding: utf-8 -*-
"""Unit and integration tests for temporal network-state modeling and world models."""

import pytest
import numpy as np
import pandas as pd
import torch

from ml.temporal.schema import NetworkState
from ml.temporal.state_builder import NetworkStateBuilder, calculate_entropy
from ml.temporal.sequence_builder import TemporalSequenceBuilder
from ml.forecasting.baselines import PersistenceForecaster, MovingAverageForecaster, ClassicalMLTemporalForecaster
from ml.forecasting.neural import TemporalWorldModel, WorldModelForecaster


def test_entropy_calculation():
    # Uniform distribution of 4 distinct ports: H = - 4 * (0.25 * log2(0.25)) = 2.0
    ports_uniform = pd.Series([80, 443, 22, 53])
    assert pytest.approx(calculate_entropy(ports_uniform), 0.01) == 2.0

    # Constant port (only port 80): H = 0.0
    ports_constant = pd.Series([80, 80, 80, 80])
    assert calculate_entropy(ports_constant) == 0.0


def test_network_state_builder():
    data = {
        "Timestamp": [
            "2017-07-07 13:00:05",
            "2017-07-07 13:00:15",
            "2017-07-07 13:00:25",
            "2017-07-07 13:00:35",  # In next 30s window
            "2017-07-07 13:00:50"
        ],
        "Destination Port": [80, 80, 443, 22, 22],
        "Flow Duration": [1000, 2000, 1500, 500, 800],
        "Total Fwd Packets": [5, 4, 10, 2, 3],
        "Total Backward Packets": [3, 2, 8, 1, 1],
        "Total Length of Fwd Packets": [200, 150, 400, 80, 120],
        "Total Length of Bwd Packets": [500, 400, 900, 60, 90],
        "SYN Flag Count": [1, 0, 0, 1, 0],
        "ACK Flag Count": [1, 1, 1, 0, 1],
        "PSH Flag Count": [0, 1, 1, 0, 0],
        "FIN Flag Count": [0, 0, 0, 0, 0],
        "Average Packet Size": [50.0, 45.0, 60.0, 35.0, 40.0],
        "Packet Length Std": [10.0, 8.0, 12.0, 5.0, 7.0],
        "Label": ["BENIGN", "BENIGN", "BENIGN", "PortScan", "PortScan"]
    }
    df = pd.DataFrame(data)

    builder = NetworkStateBuilder(window_size="30s", min_flows_per_window=1)
    states = builder.process_flows(df)

    assert len(states) == 2
    # First window: 3 flows, all BENIGN
    assert states[0].flow_count == 3
    assert states[0].is_attack_active == 0
    assert states[0].primary_attack_category == "BENIGN"

    # Second window: 2 flows, PortScan
    assert states[1].flow_count == 2
    assert states[1].is_attack_active == 1
    assert states[1].primary_attack_category == "PortScan"


def test_sequence_builder_and_zero_leakage_split():
    # Create 30 synthetic states
    states = []
    base_time = pd.Timestamp("2017-07-07 13:00:00")
    for i in range(30):
        t_start = base_time + pd.Timedelta(seconds=i * 30)
        t_end = t_start + pd.Timedelta(seconds=30)
        s = NetworkState(
            window_id=i,
            start_time=t_start.isoformat(),
            end_time=t_end.isoformat(),
            duration_sec=30.0,
            flow_count=100 + i,
            packet_count=500 + i * 5,
            byte_count=10000 + i * 100,
            mean_duration=5000.0,
            flow_rate_per_sec=3.33,
            packet_rate_per_sec=16.6,
            byte_rate_per_sec=333.3,
            port_entropy=1.5,
            syn_flag_count=10,
            ack_flag_count=80,
            psh_flag_count=20,
            fin_flag_count=5,
            syn_ratio=0.1,
            avg_packet_size=60.0,
            packet_length_std=15.0,
            attack_count=10 if i > 15 else 0,
            attack_ratio=0.1 if i > 15 else 0.0,
            is_attack_active=1 if i > 15 else 0,
            primary_attack_category="DDoS" if i > 15 else "BENIGN"
        )
        states.append(s)

    lookback = 5
    horizon = 1
    seq_builder = TemporalSequenceBuilder(lookback_steps=lookback, forecast_horizon=horizon)
    X, y_vol, y_threat, ts = seq_builder.build_raw_sequences(states)

    # 30 states - 5 lookback - 1 horizon + 1 = 25 sequences
    assert len(X) == 25
    assert X.shape == (25, 5, 15)
    assert len(y_vol) == 25
    assert len(y_threat) == 25

    train_ds, val_ds, test_ds = seq_builder.split_and_scale(X, y_vol, y_threat, ts, train_ratio=0.7, val_ratio=0.15)
    assert len(train_ds.X) == int(25 * 0.7)
    assert len(test_ds.X) == 25 - len(train_ds.X) - len(val_ds.X)
    assert seq_builder.scaler is not None


def test_persistence_and_moving_average_baselines():
    X = np.random.randn(20, 5, 15).astype(np.float32)
    y_vol = np.random.uniform(0, 50, size=20).astype(np.float32)
    y_threat = np.random.randint(0, 2, size=20)

    pers = PersistenceForecaster()
    pers.fit(X, y_vol, y_threat)
    p_vol, p_threat = pers.predict(X)
    assert len(p_vol) == 20
    assert len(p_threat) == 20
    assert (p_vol >= 0).all()

    ma = MovingAverageForecaster(window_m=3)
    ma.fit(X, y_vol, y_threat)
    ma_vol, ma_threat = ma.predict(X)
    assert len(ma_vol) == 20
    assert len(ma_threat) == 20


def test_classical_ml_temporal_forecaster():
    X = np.random.randn(30, 5, 15).astype(np.float32)
    y_vol = np.random.uniform(0, 100, size=30).astype(np.float32)
    y_threat = np.array([0] * 15 + [1] * 15)

    forecaster = ClassicalMLTemporalForecaster()
    forecaster.fit(X, y_vol, y_threat)
    pred_vol, pred_threat = forecaster.predict(X)

    assert len(pred_vol) == 30
    assert len(pred_threat) == 30
    assert (pred_vol >= 0).all()
    assert ((pred_threat >= 0.0) & (pred_threat <= 1.0)).all()


def test_pytorch_world_models_cpu():
    x = torch.randn(8, 10, 15)  # Batch 8, lookback 10, dim 15

    # GRU Model
    gru = TemporalWorldModel(input_dim=15, hidden_dim=32, num_layers=1, rnn_type="gru")
    vol_g, threat_g = gru(x)
    assert vol_g.shape == (8,)
    assert threat_g.shape == (8,)
    assert (vol_g >= 0.0).all()
    assert ((threat_g >= 0.0) & (threat_g <= 1.0)).all()

    # LSTM Model
    lstm = TemporalWorldModel(input_dim=15, hidden_dim=32, num_layers=1, rnn_type="lstm")
    vol_l, threat_l = lstm(x)
    assert vol_l.shape == (8,)
    assert threat_l.shape == (8,)
    assert (vol_l >= 0.0).all()
    assert ((threat_l >= 0.0) & (threat_l <= 1.0)).all()


def test_world_model_training_loop():
    X_train = np.random.randn(40, 6, 15).astype(np.float32)
    y_vol_train = np.random.uniform(0, 50, size=40).astype(np.float32)
    y_threat_train = np.array([0] * 20 + [1] * 20).astype(np.float32)

    X_val = np.random.randn(10, 6, 15).astype(np.float32)
    y_vol_val = np.random.uniform(0, 50, size=10).astype(np.float32)
    y_threat_val = np.array([0] * 5 + [1] * 5).astype(np.float32)

    trainer = WorldModelForecaster(
        input_dim=15,
        hidden_dim=24,
        epochs=3,
        batch_size=16,
        rnn_type="gru"
    )
    history = trainer.fit(
        X_train=X_train,
        y_vol_train=y_vol_train,
        y_threat_train=y_threat_train,
        X_val=X_val,
        y_vol_val=y_vol_val,
        y_threat_val=y_threat_val
    )

    assert "train_loss" in history
    assert len(history["train_loss"]) == 3
    pred_vol, pred_threat = trainer.predict(X_val)
    assert len(pred_vol) == 10
    assert len(pred_threat) == 10
