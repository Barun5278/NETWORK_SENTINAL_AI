# -*- coding: utf-8 -*-
"""SentinelAI FastAPI Application Entrypoint."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.api.router import api_router
from backend.app.services.model_service import model_service
from backend.app.services.forecast_service import forecast_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("sentinel.app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle manager: loads static and temporal models on startup."""
    logger.info("Starting SentinelAI SOC Backend Engine...")
    model_service.load_all_models()
    forecast_service.initialize()
    logger.info("All static and temporal models loaded successfully. Ready to receive requests.")
    yield
    logger.info("Shutting down SentinelAI Backend Engine...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for Vite frontend and local tools
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes under /api
app.include_router(api_router, prefix=settings.API_PREFIX)


@app.get("/", tags=["Root"])
def root():
    """Welcome and API discovery endpoint."""
    return {
        "project": settings.PROJECT_NAME,
        "title": "SentinelAI Predictive Cyber Defense SOC Backend",
        "problem_statement": "SIH26153 — AI Based Network Attack Forecasting from Network Traffic Data",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": f"{settings.API_PREFIX}/health",
        "models": f"{settings.API_PREFIX}/models",
        "metrics": f"{settings.API_PREFIX}/metrics"
    }
