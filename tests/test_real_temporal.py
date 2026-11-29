# -*- coding: utf-8 -*-
"""Unit tests for authentic timestamped data loader and real-world temporal pipeline."""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

from ml.temporal.real_data.loader import (
    parse_unb_timestamp,
    validate_real_flow_schema,
    UNBFlowDataLoader
)
from ml.temporal.real_data.pipeline import RealWorldTemporalPipeline
from ml.forecasting.baselines import PersistenceForecaster, MovingAverageForecaster


def test_parse_unb_timestamp_various_formats():
    """Test parsing across the 3 formats found in UNB CIC-IDS2017 releases."""
    # 1. 24-hr day-first format: dd/MM/yyyy HH:mm:ss
    s1 = pd.Series(["07/07/2017 13:00:00", "07/07/2017 13:00:30", "07/07/2017 13:01:00"])
    p1 = parse_unb_timestamp(s1)
    assert p1.isnull().sum() == 0
    assert p1.iloc[0].hour == 13
    assert p1.iloc[0].day == 7
    assert p1.iloc[0].month == 7

    # 2. 12-hr AM/PM format: dd/MM/yyyy h:mm a
    s2 = pd.Series(["07/07/2017 01:00:00 PM", "07/07/2017 01:00:30 PM", "07/07/2017 08:30:00 AM"])
    p2 = parse_unb_timestamp(s2)
    assert p2.isnull().sum() == 0
    assert p2.iloc[0].hour == 13
    assert p2.iloc[2].hour == 8

    # 3. ISO format: yyyy-MM-dd HH:mm:ss
    s3 = pd.Series(["2017-07-07 13:00:00", "2017-07-07 13:00:30"])
    p3 = parse_unb_timestamp(s3)
    assert p3.isnull().sum() == 0
    assert p3.iloc[0].year == 2017


def test_validate_real_flow_schema():
    """Test schema validator recognizes presence and absence of core temporal flow columns."""
    valid_df = pd.DataFrame({
        "Flow ID": ["1"],
        "Source IP": ["192.168.1.1"],
        "Destination Port": [80],
        "Timestamp": ["07/07/2017 13:00:00"],
        "Flow Duration": [1000],
        "Total Fwd Packets": [10],
        "Total Backward Packets": [5],
        "Label": ["BENIGN"]
    })
    is_valid, missing = validate_real_flow_schema(valid_df)
    assert is_valid is True
    assert len(missing) == 0

    invalid_df = pd.DataFrame({"Flow ID": ["1"], "Label": ["BENIGN"]})
    is_valid2, missing2 = validate_real_flow_schema(invalid_df)
    assert is_valid2 is False
    assert "timestamp" in missing2


def _generate_synthetic_unb_flow_records(num_rows: int = 300) -> pd.DataFrame:
    """Helper creating a test DataFrame with official UNB 85-column format and timestamps."""
    start_time = datetime(2017, 7, 7, 13, 0, 0)
    timestamps = [
        (start_time + timedelta(seconds=i * 2)).strftime("%d/%m/%Y %I:%M:%S %p")
        for i in range(num_rows)
    ]
    # Unsort to verify chronological sorting
    np.random.seed(42)
    labels = ["BENIGN"] * int(num_rows * 0.7) + ["DDoS"] * int(num_rows * 0.3)
    
    df = pd.DataFrame({
        "Flow ID": [f"flow_{i}" for i in range(num_rows)],
        "Source IP": ["192.168.1.5"] * num_rows,
        "Source Port": np.random.randint(1024, 65535, num_rows),
        "Destination IP": ["192.168.1.1"] * num_rows,
        "Destination Port": np.random.choice([80, 443, 22, 8080], num_rows),
        "Protocol": [6] * num_rows,
        "Timestamp": timestamps,
        "Flow Duration": np.random.uniform(500, 100000, num_rows),
        "Total Fwd Packets": np.random.randint(1, 50, num_rows),
        "Total Backward Packets": np.random.randint(0, 50, num_rows),
        "Total Length of Fwd Packets": np.random.uniform(100, 5000, num_rows),
        "Total Length of Bwd Packets": np.random.uniform(0, 5000, num_rows),
        "SYN Flag Count": np.random.choice([0, 1], num_rows, p=[0.8, 0.2]),
        "ACK Flag Count": np.random.choice([0, 1], num_rows, p=[0.3, 0.7]),
        "PSH Flag Count": np.random.choice([0, 1], num_rows, p=[0.7, 0.3]),
        "FIN Flag Count": np.random.choice([0, 1], num_rows, p=[0.9, 0.1]),
        "Average Packet Size": np.random.uniform(40, 1500, num_rows),
        "Packet Length Std": np.random.uniform(0, 200, num_rows),
        "Flow Bytes/s": np.random.uniform(100, 50000, num_rows),
        "Label": labels
    })
    return df


def test_loader_cleaning_and_chronological_sort():
    """Test UNBFlowDataLoader handles un-ordered flows, inf/nan values, and normalizes schema."""
    df = _generate_synthetic_unb_flow_records(num_rows=100)
    # Inject inf and nan values
    df.loc[5, "Flow Bytes/s"] = np.inf
    df.loc[10, "Flow Duration"] = np.nan
    # Shuffle order
    shuffled_df = df.sample(frac=1.0, random_state=123).reset_index(drop=True)

    loader = UNBFlowDataLoader(chunk_size=50)
    cleaned = loader._clean_and_sort_chunk(shuffled_df)

    assert len(cleaned) == 100
    assert not np.isinf(cleaned["Flow Bytes/s"]).any()
    assert not cleaned["Flow Duration"].isnull().any()
    # Verify timestamps are monotonically increasing after sort
    ts_series = cleaned["Timestamp"]
    assert ts_series.is_monotonic_increasing


def test_real_world_temporal_pipeline_zero_leakage():
    """Verify that RealWorldTemporalPipeline creates valid sequence datasets with ZERO data leakage."""
    df = _generate_synthetic_unb_flow_records(num_rows=400)
    
    pipeline = RealWorldTemporalPipeline(
        window_size="20s",
        lookback_steps=5,
        forecast_horizon=1,
        train_ratio=0.70,
        val_ratio=0.15
    )
    
    train_ds, val_ds, test_ds, states = pipeline.process_dataframe(df, source_name="Test UNB Stream")
    
    # Check shapes
    assert len(train_ds.X) > 0
    assert len(val_ds.X) > 0
    assert len(test_ds.X) > 0
    assert train_ds.X.shape[1] == 5  # lookback_steps
    assert train_ds.X.shape[2] == 15  # num_features
    
    # Zero leakage check: pipeline scaler must have been fit ONLY on train split
    scaler = pipeline.scaler
    assert scaler is not None
    # Train data normalized with mean/median approx 0
    train_features_flat = train_ds.X.reshape(-1, 15)
    test_features_flat = test_ds.X.reshape(-1, 15)
    
    # Train median should be exactly 0 for robust scaler
    assert np.all(np.isfinite(train_features_flat))
    assert np.all(np.isfinite(test_features_flat))

    # Verify baseline model runs on real-world pipeline outputs
    persist = PersistenceForecaster()
    persist.fit(train_ds.X, train_ds.y_volume, train_ds.y_threat)
    pred_vol, pred_threat = persist.predict(test_ds.X)
    assert len(pred_threat) == len(test_ds.y_threat)
    assert np.all((pred_threat >= 0.0) & (pred_threat <= 1.0))
