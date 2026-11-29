# -*- coding: utf-8 -*-
"""API endpoints for temporal network-state attack forecasting and world model benchmarks."""

from fastapi import APIRouter
from backend.app.schemas.forecast import (
    ForecastHealthResponse,
    ForecastPredictRequest,
    ForecastPredictResponse,
    TemporalBenchmarkResponse
)
from backend.app.services.forecast_service import forecast_service

router = APIRouter(prefix="/forecast", tags=["Temporal Forecasting"])


@router.get("/health", response_model=ForecastHealthResponse, summary="Temporal Engine Health & Provenance")
def get_forecast_health():
    """Return forecasting engine readiness, active champion recurrent model, and dataset provenance."""
    return forecast_service.get_health()


@router.get("/benchmark", response_model=TemporalBenchmarkResponse, summary="Empirical Benchmark Comparison")
def get_forecast_benchmark():
    """Return held-out test evaluation comparing Persistence, Moving Average, Classical ML, and Neural World Models."""
    return forecast_service.get_benchmark()


@router.post("/predict", response_model=ForecastPredictResponse, summary="Prospective State Prediction")
def predict_future_threat(request: ForecastPredictRequest):
    """Given a sequence of historical network-state observations, forecast future attack volume and threat likelihood."""
    return forecast_service.predict_forecast(request)
