# -*- coding: utf-8 -*-
"""Inference endpoints for single flows, batch arrays, and CSV file uploads."""

from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, Query
from backend.app.schemas.predict import (
    PredictionRequest,
    PredictionResult,
    BatchPredictionRequest,
    BatchPredictionResponse,
    CsvPredictionResponse
)
from backend.app.services.model_service import model_service

router = APIRouter(prefix="/predict", tags=["Inference"])

@router.post("", response_model=PredictionResult, summary="Single Flow Inference")
def predict_single(
    request: PredictionRequest,
    model_name: Optional[str] = None
):
    """Run real-time inference on a single network flow feature dictionary."""
    chosen_model = model_name or request.model_name
    return model_service.predict_single(request.features, model_name=chosen_model)

@router.post("/batch", response_model=BatchPredictionResponse, summary="Batch Flow Inference")
def predict_batch(
    request: BatchPredictionRequest,
    model_name: Optional[str] = None
):
    """Run batch inference on multiple network flows and return aggregated classification metrics."""
    chosen_model = model_name or request.model_name
    return model_service.predict_batch(request.flows, model_name=chosen_model)

@router.post("/csv", response_model=CsvPredictionResponse, summary="CSV Dataset Upload & Scoring")
def predict_csv(
    file: UploadFile = File(..., description="CSV file containing flow records"),
    model_name: Optional[str] = Form("xgboost", description="Model identifier")
):
    """Upload a raw or processed network traffic CSV, validate columns, and return predictions."""
    content = file.file.read()
    if isinstance(content, str):
        content = content.encode("utf-8")
    filename = file.filename or "uploaded_flows.csv"
    chosen_model = model_name if isinstance(model_name, str) else "xgboost"
    return model_service.predict_csv(content, filename=filename, model_name=chosen_model)
