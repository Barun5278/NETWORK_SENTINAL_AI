# -*- coding: utf-8 -*-
"""Model metadata and evaluation metrics endpoints."""

from fastapi import APIRouter
from backend.app.schemas.models import ModelsResponse, MetricsResponse
from backend.app.services.model_service import model_service

router = APIRouter(tags=["Models & Metrics"])

@router.get("/models", response_model=ModelsResponse, summary="List Available Models")
def list_models():
    """Return all available trained baseline models, champion selection, and metadata."""
    return model_service.get_models_info()

@router.get("/metrics", response_model=MetricsResponse, summary="Empirical Evaluation Benchmark")
def get_metrics():
    """Return full evaluation metrics, confusion matrices, and benchmark tables from real artifacts."""
    return model_service.get_metrics()
