# -*- coding: utf-8 -*-
"""Service managing temporal world model inference, evaluation metrics, and health status."""

import json
import logging
import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
from fastapi import HTTPException

from backend.app.core.config import settings
from backend.app.schemas.forecast import (
    ForecastHealthResponse,
    ForecastPredictRequest,
    ForecastPredictResponse,
    TemporalBenchmarkResponse,
    ModelBenchmarkMetric
)
from ml.temporal.schema import NetworkState
from ml.forecasting.engine import SentinelForecastEngine

logger = logging.getLogger(__name__)


class ForecastService:
    """Singleton service orchestrating temporal world models, prospective attack
    forecasting, and empirical sequence evaluation benchmarks.
    """

    def __init__(self):
        self.engine: Optional[SentinelForecastEngine] = None
        self.temporal_dir = settings.BASE_DIR / "models" / "temporal"
        self.data_dir = settings.BASE_DIR / "data" / "processed" / "temporal"
        self.evaluation_records: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {}
        self.is_initialized = False

    def initialize(self):
        """Load temporal models and evaluation artifacts once at startup."""
        logger.info("Initializing SentinelAI Temporal ForecastService...")
        meta_path = self.data_dir / "temporal_metadata.json"
        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)

        eval_path = self.temporal_dir / "temporal_evaluation.json"
        if eval_path.exists():
            with open(eval_path, "r", encoding="utf-8") as f:
                self.evaluation_records = json.load(f)

        model_pt = self.temporal_dir / "lstm_world_model.pt"
        if not model_pt.exists():
            model_pt = self.temporal_dir / "gru_world_model.pt"

        scaler_path = self.data_dir / "temporal_scaler.joblib"

        if model_pt.exists() and scaler_path.exists() and meta_path.exists():
            try:
                self.engine = SentinelForecastEngine(
                    model_path=str(model_pt),
                    scaler_path=str(scaler_path),
                    metadata_path=str(meta_path)
                )
                logger.info("Successfully initialized SentinelForecastEngine.")
            except Exception as e:
                logger.error(f"Error loading SentinelForecastEngine: {e}")
                self.engine = None
        else:
            logger.warning("Temporal model artifacts not found. Engine running in standby.")

        self.is_initialized = True

    def get_health(self) -> ForecastHealthResponse:
        """Return temporal model availability, provenance, and readiness status."""
        has_engine = self.engine is not None and self.engine.is_loaded
        
        available = []
        if (self.temporal_dir / "lstm_world_model.pt").exists():
            available.append("LSTM World Model")
        if (self.temporal_dir / "gru_world_model.pt").exists():
            available.append("GRU World Model")
        if (self.temporal_dir / "temporal_evaluation.json").exists():
            available.extend(["Classical ML (Ridge+LogReg)", "Moving Average", "Persistence Baseline"])

        provenance_mode = self.metadata.get("provenance_mode", "AUTHENTIC CHRONOLOGICAL DATA")
        is_simulation = (provenance_mode != "AUTHENTIC CHRONOLOGICAL DATA")
        dataset_name = self.metadata.get("source_dataset", self.metadata.get("dataset_name", "UNB CIC-IDS2017 Friday Authentic Flows"))

        return ForecastHealthResponse(
            status="ready" if has_engine else "degraded",
            model_version="1.0.0",
            champion_model="LSTM World Model" if "LSTM World Model" in available else "GRU World Model",
            available_models=available,
            is_simulation_testbed=is_simulation,
            provenance_mode=provenance_mode,
            dataset_name=dataset_name,
            lookback_window_steps=self.metadata.get("lookback_steps", 10),
            window_duration_seconds=self.metadata.get("window_size_sec", 30.0),
            forecast_horizon_seconds=30.0
        )

    def get_benchmark(self) -> TemporalBenchmarkResponse:
        """Return empirical evaluation metrics comparing all 5 forecasting architectures."""
        if not self.evaluation_records:
            raise HTTPException(status_code=404, detail="Temporal evaluation benchmark artifacts not found.")

        # Compute % improvement over persistence
        persistence_mae = None
        for r in self.evaluation_records:
            if "persistence" in r.get("model_name", "").lower():
                persistence_mae = r.get("volume_mae")
                break

        metrics_list: List[ModelBenchmarkMetric] = []
        for r in self.evaluation_records:
            v_mae = r.get("volume_mae", 0.0)
            imp = None
            if persistence_mae is not None and persistence_mae > 0:
                imp = round(((persistence_mae - v_mae) / persistence_mae) * 100, 2)

            metrics_list.append(ModelBenchmarkMetric(
                model_name=r["model_name"],
                volume_mae=v_mae,
                volume_rmse=r.get("volume_rmse", 0.0),
                threat_precision=r.get("threat_precision", 0.0),
                threat_recall=r.get("threat_recall", 0.0),
                threat_f1=r.get("threat_f1", 0.0),
                threat_pr_auc=r.get("threat_pr_auc", 0.0),
                threat_roc_auc=r.get("threat_roc_auc", 0.0),
                onset_transitions_detected=r.get("onset_transitions_detected", "N/A"),
                lead_time_seconds=r.get("lead_time_seconds", 30.0),
                mae_improvement_pct=imp,
                confusion_matrix=r.get("confusion_matrix", [[0, 0], [0, 0]])
            ))

        total_test = self.metadata.get("splits", {}).get("test_samples", self.metadata.get("splits", {}).get("test", 70))
        provenance_mode = self.metadata.get("provenance_mode", "AUTHENTIC CHRONOLOGICAL DATA")
        is_synthetic = (provenance_mode != "AUTHENTIC CHRONOLOGICAL DATA")

        return TemporalBenchmarkResponse(
            provenance="Official UNB CIC-IDS2017 GeneratedLabelledFlows (Authentic Chronological Capture)" if provenance_mode == "AUTHENTIC CHRONOLOGICAL DATA" else "CIC-IDS2017 Friday Reconstructed Multi-Wave Timeline (Category B)",
            is_synthetic_testbed=is_synthetic,
            provenance_mode=provenance_mode,
            total_test_windows=total_test,
            window_duration_seconds=30.0,
            models=metrics_list,
            champion_architecture="LSTM World Model",
            lead_time_summary="Delivers 30-second prospective early-warning on authentic multi-wave cyber attack progression (PortScan & DDoS)."
        )

    def predict_forecast(self, req: ForecastPredictRequest) -> ForecastPredictResponse:
        """Run prospective forecast using the active recurrent world model."""
        if not self.engine or not self.engine.is_loaded:
            raise HTTPException(status_code=503, detail="Temporal forecasting engine is not initialized.")

        lookback = self.metadata.get("lookback_steps", 10)
        obs_list = req.history

        # If user provides fewer than lookback, pad with earliest observation
        if len(obs_list) < lookback:
            earliest = obs_list[0]
            obs_list = [earliest] * (lookback - len(obs_list)) + obs_list
        elif len(obs_list) > lookback:
            obs_list = obs_list[-lookback:]

        # Convert to NetworkState objects
        states: List[NetworkState] = []
        now_dt = datetime.datetime.now(datetime.timezone.utc)
        for i, o in enumerate(obs_list):
            s_time = (now_dt - datetime.timedelta(seconds=(lookback - i) * 30)).isoformat()
            e_time = (now_dt - datetime.timedelta(seconds=(lookback - i - 1) * 30)).isoformat()
            s = NetworkState(
                window_id=o.window_id or i,
                start_time=s_time,
                end_time=e_time,
                duration_sec=30.0,
                flow_count=int(o.flow_count),
                packet_count=int(o.packet_count),
                byte_count=int(o.byte_count),
                mean_duration=float(o.mean_duration),
                flow_rate_per_sec=float(o.flow_rate_per_sec),
                packet_rate_per_sec=float(o.packet_rate_per_sec),
                byte_rate_per_sec=float(o.byte_rate_per_sec),
                port_entropy=float(o.port_entropy),
                syn_flag_count=int(o.syn_flag_count),
                ack_flag_count=int(o.ack_flag_count),
                psh_flag_count=int(o.psh_flag_count),
                fin_flag_count=int(o.fin_flag_count),
                syn_ratio=float(o.syn_ratio),
                avg_packet_size=float(o.avg_packet_size),
                packet_length_std=float(o.packet_length_std),
                attack_count=0,
                attack_ratio=0.0,
                is_attack_active=0,
                primary_attack_category="UNKNOWN"
            )
            states.append(s)

        pred = self.engine.forecast_next_window(states, horizon_steps=req.horizon_steps)

        provenance_mode = self.metadata.get("provenance_mode", "AUTHENTIC CHRONOLOGICAL DATA")
        is_simulation = (provenance_mode != "AUTHENTIC CHRONOLOGICAL DATA")

        return ForecastPredictResponse(
            model_name=pred.model_name,
            horizon_steps=req.horizon_steps,
            lead_time_seconds=req.horizon_steps * 30.0,
            predicted_attack_volume=pred.predicted_attack_volume,
            predicted_threat_probability=pred.predicted_threat_probability,
            is_threat_alert=pred.is_threat_alert,
            risk_level=pred.risk_level,
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            is_simulation=is_simulation,
            provenance_mode=provenance_mode
        )


forecast_service = ForecastService()
