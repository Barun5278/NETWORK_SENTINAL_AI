# -*- coding: utf-8 -*-
"""Data schemas and representations for temporal network-state modeling."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import numpy as np


@dataclass
class NetworkState:
    """Represents the macro-level state of network traffic within a discrete time window."""
    window_id: int
    start_time: str
    end_time: str
    duration_sec: float
    
    # Traffic volumetric & velocity features
    flow_count: int
    packet_count: int
    byte_count: int
    mean_duration: float
    flow_rate_per_sec: float
    packet_rate_per_sec: float
    byte_rate_per_sec: float
    
    # Protocol & structural dynamics
    port_entropy: float
    syn_flag_count: int
    ack_flag_count: int
    psh_flag_count: int
    fin_flag_count: int
    syn_ratio: float
    
    # Statistical packet moments
    avg_packet_size: float
    packet_length_std: float
    
    # Attack metrics (ground truth)
    attack_count: int
    attack_ratio: float
    is_attack_active: int
    primary_attack_category: str
    
    def to_feature_vector(self) -> np.ndarray:
        """Convert state into a numeric feature vector for model input (excluding labels)."""
        return np.array([
            self.flow_count,
            self.packet_count,
            self.byte_count,
            self.mean_duration,
            self.flow_rate_per_sec,
            self.packet_rate_per_sec,
            self.byte_rate_per_sec,
            self.port_entropy,
            self.syn_flag_count,
            self.ack_flag_count,
            self.psh_flag_count,
            self.fin_flag_count,
            self.syn_ratio,
            self.avg_packet_size,
            self.packet_length_std
        ], dtype=np.float32)

    @classmethod
    def feature_names(cls) -> List[str]:
        return [
            "flow_count",
            "packet_count",
            "byte_count",
            "mean_duration",
            "flow_rate_per_sec",
            "packet_rate_per_sec",
            "byte_rate_per_sec",
            "port_entropy",
            "syn_flag_count",
            "ack_flag_count",
            "psh_flag_count",
            "fin_flag_count",
            "syn_ratio",
            "avg_packet_size",
            "packet_length_std"
        ]


@dataclass
class TemporalSequenceDataset:
    """Container for time-windowed sequence tensors and corresponding forward targets."""
    X: np.ndarray  # Shape: (N, lookback_steps, num_features)
    y_volume: np.ndarray  # Shape: (N,) future attack flow count
    y_threat: np.ndarray  # Shape: (N,) future binary attack active (0 or 1)
    timestamps: List[str]  # Horizon timestamp for each sample
    feature_names: List[str]
    lookback_steps: int
    forecast_horizon: int


@dataclass
class ForecastPrediction:
    """Prediction result for a future time window."""
    timestamp: str
    horizon_steps: int
    predicted_attack_volume: float
    predicted_threat_probability: float
    is_threat_alert: bool
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    model_name: str
