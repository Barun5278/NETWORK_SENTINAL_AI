# -*- coding: utf-8 -*-
"""Heuristic and classical ML baselines for temporal attack forecasting."""

from typing import Dict, Any, Tuple, Optional
import numpy as np
from sklearn.linear_model import Ridge, LogisticRegression


class PersistenceForecaster:
    """1-Step Persistence Baseline (Lag-1 Markov Model):
    Uses only the single most recently observed network state (window t)
    to forecast future state at t + k, ignoring earlier temporal trajectory.
    """

    def __init__(self, alpha: float = 1.0):
        self.vol_model = Ridge(alpha=alpha, positive=True)
        self.threat_model = LogisticRegression(max_iter=500, class_weight="balanced")
        self.is_fitted = False

    def fit(self, X: np.ndarray, y_vol: np.ndarray, y_threat: np.ndarray):
        """Fit strictly on the last observation step X[:, -1, :]."""
        last_step = X[:, -1, :]  # Shape: (N, D)
        self.vol_model.fit(last_step, y_vol)

        unique_classes = np.unique(y_threat)
        if len(unique_classes) > 1:
            self.threat_model.fit(last_step, y_threat)
            self.has_classifier = True
        else:
            self.has_classifier = False
            self.constant_threat = unique_classes[0]

        self.is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        if not self.is_fitted:
            raise RuntimeError("Persistence forecaster is not fitted.")

        last_step = X[:, -1, :]
        pred_vol = np.maximum(0.0, self.vol_model.predict(last_step))

        if self.has_classifier:
            pred_threat = self.threat_model.predict_proba(last_step)[:, 1]
        else:
            pred_threat = np.full(len(X), float(self.constant_threat))

        return pred_vol, pred_threat


class MovingAverageForecaster:
    """Moving Average Baseline:
    Computes the uniform temporal mean over the last m observed windows:
    S_bar = (1/m) sum_{j=0}^{m-1} S_{t-j}, and forecasts t + k from S_bar.
    """

    def __init__(self, window_m: int = 3, alpha: float = 1.0):
        self.window_m = window_m
        self.vol_model = Ridge(alpha=alpha, positive=True)
        self.threat_model = LogisticRegression(max_iter=500, class_weight="balanced")
        self.is_fitted = False

    def fit(self, X: np.ndarray, y_vol: np.ndarray, y_threat: np.ndarray):
        """Fit on the rolling mean of the last m steps."""
        m_slice = X[:, -self.window_m:, :]  # Shape: (N, m, D)
        m_mean = np.mean(m_slice, axis=1)   # Shape: (N, D)

        self.vol_model.fit(m_mean, y_vol)

        unique_classes = np.unique(y_threat)
        if len(unique_classes) > 1:
            self.threat_model.fit(m_mean, y_threat)
            self.has_classifier = True
        else:
            self.has_classifier = False
            self.constant_threat = unique_classes[0]

        self.is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        if not self.is_fitted:
            raise RuntimeError("Moving average forecaster is not fitted.")

        m_slice = X[:, -self.window_m:, :]
        m_mean = np.mean(m_slice, axis=1)

        pred_vol = np.maximum(0.0, self.vol_model.predict(m_mean))

        if self.has_classifier:
            pred_threat = self.threat_model.predict_proba(m_mean)[:, 1]
        else:
            pred_threat = np.full(len(X), float(self.constant_threat))

        return pred_vol, pred_threat


class ClassicalMLTemporalForecaster:
    """Classical Tabular ML Baseline:
    Flattens the entire historical lookback sequence [S_{t-H+1}, ..., S_t]
    into a 1D vector (H * D features) and applies regularized Ridge Regression
    for volume and Logistic Regression for threat occurrence.
    """

    def __init__(self, alpha: float = 10.0):
        self.vol_model = Ridge(alpha=alpha, positive=True)
        self.threat_model = LogisticRegression(max_iter=500, class_weight="balanced")
        self.is_fitted = False

    def fit(self, X: np.ndarray, y_vol: np.ndarray, y_threat: np.ndarray):
        N, T, D = X.shape
        X_flat = X.reshape(N, T * D)

        self.vol_model.fit(X_flat, y_vol)

        unique_classes = np.unique(y_threat)
        if len(unique_classes) > 1:
            self.threat_model.fit(X_flat, y_threat)
            self.has_classifier = True
        else:
            self.has_classifier = False
            self.constant_threat = unique_classes[0]

        self.is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        if not self.is_fitted:
            raise RuntimeError("Classical ML forecaster is not fitted.")

        N, T, D = X.shape
        X_flat = X.reshape(N, T * D)

        pred_vol = np.maximum(0.0, self.vol_model.predict(X_flat))

        if self.has_classifier:
            pred_threat = self.threat_model.predict_proba(X_flat)[:, 1]
        else:
            pred_threat = np.full(N, float(self.constant_threat))

        return pred_vol, pred_threat
