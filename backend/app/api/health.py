# -*- coding: utf-8 -*-
"""Health check endpoint."""

from fastapi import APIRouter
from backend.app.schemas.models import HealthResponse
from backend.app.services.model_service import model_service

router = APIRouter(tags=["Health"])

@router.get("/health", response_model=HealthResponse, summary="System Health & Model Status")
def get_health():
    """Return backend operational status, model availability, and active champion model."""
    return model_service.get_health_status()
