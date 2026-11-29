# -*- coding: utf-8 -*-
"""SentinelAI Backend Configuration."""

from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SENTINEL_", extra="ignore")

    PROJECT_NAME: str = "SentinelAI"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    DESCRIPTION: str = "AI-Based Network Attack Forecasting & Predictive Cyber Defense Backend"
    
    # Base paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent.parent
    MODELS_DIR: Path = BASE_DIR / "models"
    DATA_DIR: Path = BASE_DIR / "data"
    PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
    
    # Artifact paths
    FEATURE_METADATA_PATH: Path = PROCESSED_DATA_DIR / "feature_metadata.json"
    IMPUTER_PATH: Path = PROCESSED_DATA_DIR / "imputer.joblib"
    SCALER_PATH: Path = PROCESSED_DATA_DIR / "scaler.joblib"
    EVALUATION_RESULTS_PATH: Path = MODELS_DIR / "evaluation_results.json"
    EVALUATION_SUMMARY_PATH: Path = MODELS_DIR / "evaluation_summary.csv"
    
    # Model checkpoints
    MODEL_PATHS: dict = {
        "xgboost": MODELS_DIR / "baselines" / "xgboost.joblib",
        "randomforest": MODELS_DIR / "baselines" / "randomforest.joblib",
        "logisticregression": MODELS_DIR / "baselines" / "logisticregression.joblib"
    }
    
    CHAMPION_MODEL: str = "xgboost"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ]

settings = Settings()
