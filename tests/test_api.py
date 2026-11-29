# -*- coding: utf-8 -*-
"""Unit and integration tests for FastAPI backend routes and service layer."""

import io
import pytest
import pandas as pd
from pathlib import Path
from fastapi import HTTPException, UploadFile

from backend.app.services.model_service import model_service
from backend.app.services.forecast_service import forecast_service
from backend.app.schemas.predict import PredictionRequest, BatchPredictionRequest
from backend.app.schemas.forecast import ForecastPredictRequest, StateObservationInput
from backend.app.api.health import get_health
from backend.app.api.models import list_models, get_metrics
from backend.app.api.predict import predict_single, predict_batch, predict_csv
from backend.app.api.forecast import get_forecast_health, get_forecast_benchmark, predict_future_threat
from backend.app.main import root

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

@pytest.fixture(scope="session", autouse=True)
def setup_models():
    """Ensure static and temporal models are loaded once before any tests execute."""
    model_service.load_all_models()
    forecast_service.initialize()

@pytest.fixture(scope="session")
def attack_sample():
    csv_path = DATA_DIR / "sample_attack_flows.csv"
    df = pd.read_csv(csv_path, nrows=1)
    return df.to_dict(orient="records")[0]

@pytest.fixture(scope="session")
def benign_sample():
    csv_path = DATA_DIR / "sample_test_flows.csv"
    df = pd.read_csv(csv_path, nrows=1)
    return df.to_dict(orient="records")[0]


def test_root_endpoint():
    res = root()
    assert res["project"] == "SentinelAI"
    assert "/docs" in res["docs"]
    assert "/api/health" in res["health"]


def test_health_endpoint():
    res = get_health()
    assert res.status in ["healthy", "degraded"]
    assert "xgboost" in res.models_loaded
    assert res.models_loaded["xgboost"] is True
    assert res.features_count == 69
    assert res.active_champion == "xgboost"


def test_models_endpoint():
    res = list_models()
    assert len(res.models) >= 3
    model_ids = [m.id for m in res.models]
    assert "xgboost" in model_ids
    assert "randomforest" in model_ids
    assert "logisticregression" in model_ids
    assert res.champion == "xgboost"


def test_metrics_endpoint():
    res = get_metrics()
    assert "XGBoost" in res.models
    assert res.models["XGBoost"]["accuracy"] > 0.99
    assert len(res.summary_table) >= 3
    assert res.features_metadata["num_features"] == 69


def test_predict_single_flow_attack(attack_sample):
    req = PredictionRequest(features=attack_sample, model_name="xgboost")
    res = predict_single(req)
    assert res.prediction == "ATTACK"
    assert res.is_attack is True
    assert res.risk_score > 80.0
    assert res.severity in ["HIGH", "CRITICAL"]
    assert res.model_name == "xgboost"


def test_predict_single_flow_benign(benign_sample):
    req = PredictionRequest(features=benign_sample, model_name="xgboost")
    res = predict_single(req)
    assert res.prediction == "BENIGN"
    assert res.is_attack is False
    assert res.risk_score < 40.0
    assert res.severity == "LOW"


def test_predict_invalid_model(benign_sample):
    req = PredictionRequest(features=benign_sample, model_name="invalid_model_name")
    with pytest.raises(HTTPException) as exc_info:
        predict_single(req)
    assert exc_info.value.status_code == 400
    assert "not loaded" in exc_info.value.detail


def test_predict_empty_features():
    req = PredictionRequest(features={}, model_name="xgboost")
    with pytest.raises(HTTPException) as exc_info:
        predict_single(req)
    assert exc_info.value.status_code == 422


def test_predict_batch(attack_sample, benign_sample):
    flows = [attack_sample, benign_sample]
    req = BatchPredictionRequest(flows=flows, model_name="xgboost")
    res = predict_batch(req)
    assert res.total_flows == 2
    assert len(res.predictions) == 2
    assert res.attack_count == 1
    assert res.benign_count == 1
    assert res.attack_ratio == 0.5


def test_predict_csv_upload():
    csv_path = DATA_DIR / "sample_attack_flows.csv"
    with open(csv_path, "rb") as f:
        csv_bytes = f.read()
    file_obj = UploadFile(file=io.BytesIO(csv_bytes), filename="sample_attack_flows.csv")
    res = predict_csv(file=file_obj, model_name="xgboost")
    assert res.filename == "sample_attack_flows.csv"
    assert res.total_flows > 0
    assert res.attack_count > 0
    assert "CRITICAL" in res.severity_breakdown


def test_forecast_health_endpoint():
    res = get_forecast_health()
    assert res.status in ["ready", "degraded"]
    assert isinstance(res.is_simulation_testbed, bool)
    assert res.provenance_mode in ["AUTHENTIC CHRONOLOGICAL DATA", "RECONSTRUCTED TEMPORAL TESTBED"]
    assert "LSTM World Model" in res.available_models or "GRU World Model" in res.available_models
    assert res.forecast_horizon_seconds == 30.0


def test_forecast_benchmark_endpoint():
    res = get_forecast_benchmark()
    assert len(res.models) >= 3
    model_names = [m.model_name for m in res.models]
    assert any("Persistence" in name for name in model_names)
    assert any("LSTM" in name or "GRU" in name for name in model_names)
    assert res.total_test_windows > 0


def test_forecast_predict_endpoint():
    # Construct a sample observation sequence
    dummy_obs = StateObservationInput(
        flow_count=150.0,
        packet_count=1200.0,
        byte_count=85000.0,
        mean_duration=4500.0,
        flow_rate_per_sec=5.0,
        packet_rate_per_sec=40.0,
        byte_rate_per_sec=2833.0,
        port_entropy=1.2,
        syn_flag_count=12.0,
        ack_flag_count=130.0,
        psh_flag_count=45.0,
        fin_flag_count=10.0,
        syn_ratio=0.08,
        avg_packet_size=70.8,
        packet_length_std=18.5
    )
    req = ForecastPredictRequest(history=[dummy_obs] * 10, horizon_steps=1)
    res = predict_future_threat(req)
    assert res.horizon_steps == 1
    assert res.lead_time_seconds == 30.0
    assert res.predicted_attack_volume >= 0.0
    assert 0.0 <= res.predicted_threat_probability <= 1.0
    assert res.risk_level in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    assert isinstance(res.is_simulation, bool)
    assert res.provenance_mode in ["AUTHENTIC CHRONOLOGICAL DATA", "RECONSTRUCTED TEMPORAL TESTBED"]

