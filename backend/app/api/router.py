# -*- coding: utf-8 -*-
"""Master API router consolidating all endpoints."""

from fastapi import APIRouter
from backend.app.api.health import router as health_router
from backend.app.api.models import router as models_router
from backend.app.api.predict import router as predict_router
from backend.app.api.forecast import router as forecast_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(models_router)
api_router.include_router(predict_router)
api_router.include_router(forecast_router)
