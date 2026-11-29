# -*- coding: utf-8 -*-
"""Pydantic schemas for temporal forecasting and world model API endpoints."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ForecastHealthResponse(BaseModel):
    status: str = Field(..., description="Service status ('ready', 'degraded', 'unavailable')")
    model_version: str = Field("1.0.0", description="Temporal forecasting model version")
    champion_model: str = Field(..., description="Active champion recurrent architecture")
    available_models: List[str] = Field(..., description="List of trained temporal architectures")
    is_simulation_testbed: bool = Field(True, description="Indicates whether dataset is a verified benchmark testbed")
    provenance_mode: str = Field("RECONSTRUCTED TEMPORAL TESTBED", description="Provenance mode: 'RECONSTRUCTED TEMPORAL TESTBED'")
    dataset_name: str = Field(..., description="Source dataset provenance name")
    lookback_window_steps: int = Field(10, description="Number of historical time windows required")
    window_duration_seconds: float = Field(30.0, description="Duration of each time window in seconds")
    forecast_horizon_seconds: float = Field(30.0, description="Lead time of the prospective forecast in seconds")


class StateObservationInput(BaseModel):
    window_id: Optional[int] = None
    flow_count: float = Field(..., ge=0, description="Total flow count in window")
    packet_count: float = Field(..., ge=0, description="Total packet count in window")
    byte_count: float = Field(..., ge=0, description="Total byte volume in window")
    mean_duration: float = Field(..., ge=0, description="Mean flow duration in microseconds")
    flow_rate_per_sec: float = Field(..., ge=0, description="Flow velocity (flows/sec)")
    packet_rate_per_sec: float = Field(..., ge=0, description="Packet velocity (pkts/sec)")
    byte_rate_per_sec: float = Field(..., ge=0, description="Byte throughput (bytes/sec)")
    port_entropy: float = Field(..., ge=0, description="Shannon entropy of destination ports")
    syn_flag_count: float = Field(..., ge=0, description="SYN flag occurrences")
    ack_flag_count: float = Field(..., ge=0, description="ACK flag occurrences")
    psh_flag_count: float = Field(..., ge=0, description="PSH flag occurrences")
    fin_flag_count: float = Field(..., ge=0, description="FIN flag occurrences")
    syn_ratio: float = Field(..., ge=0, le=1.0, description="Proportion of flows with SYN flag")
    avg_packet_size: float = Field(..., ge=0, description="Average packet size in bytes")
    packet_length_std: float = Field(..., ge=0, description="Packet length standard deviation")


class ForecastPredictRequest(BaseModel):
    history: List[StateObservationInput] = Field(
        ...,
        min_length=1,
        description="Historical sequence of network states (up to lookback window length)"
    )
    horizon_steps: int = Field(1, ge=1, le=5, description="Number of steps into the future to forecast")


class ForecastPredictResponse(BaseModel):
    model_name: str = Field(..., description="Name of the forecasting model")
    horizon_steps: int = Field(1, description="Forecast horizon steps")
    lead_time_seconds: float = Field(30.0, description="Advance warning lead time in seconds")
    predicted_attack_volume: float = Field(..., description="Forecasted malicious flow volume in next window")
    predicted_threat_probability: float = Field(..., description="Probability of active threat occurrence in [0, 1]")
    is_threat_alert: bool = Field(..., description="Whether future state exceeds threat alert threshold")
    risk_level: str = Field(..., description="Operational risk tier: LOW, MEDIUM, HIGH, CRITICAL")
    timestamp: str = Field(..., description="Observation reference timestamp")
    is_simulation: bool = Field(True, description="Provenance notice: benchmark testbed execution")
    provenance_mode: str = Field("RECONSTRUCTED TEMPORAL TESTBED", description="Provenance mode: 'RECONSTRUCTED TEMPORAL TESTBED'")


class ModelBenchmarkMetric(BaseModel):
    model_name: str
    volume_mae: float
    volume_rmse: float
    threat_precision: float
    threat_recall: float
    threat_f1: float
    threat_pr_auc: float
    threat_roc_auc: float
    onset_transitions_detected: str
    lead_time_seconds: float
    mae_improvement_pct: Optional[float] = None
    confusion_matrix: List[List[int]]


class TemporalBenchmarkResponse(BaseModel):
    provenance: str = Field(..., description="Dataset provenance details")
    is_synthetic_testbed: bool = True
    provenance_mode: str = Field("RECONSTRUCTED TEMPORAL TESTBED", description="Provenance mode: 'RECONSTRUCTED TEMPORAL TESTBED'")
    total_test_windows: int = Field(..., description="Count of held-out future sequence test windows")
    window_duration_seconds: float = 30.0
    models: List[ModelBenchmarkMetric] = Field(..., description="Empirical metrics across all evaluated architectures")
    champion_architecture: str = "LSTM World Model"
    lead_time_summary: str = Field(..., description="Summary of prospective early-warning capability")
