# -*- coding: utf-8 -*-
"""Pydantic schemas for model metadata, evaluation metrics, and system health."""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

class HealthResponse(BaseModel):
    status: str = Field(..., json_schema_extra={"example": "healthy"})
    version: str = Field(..., json_schema_extra={"example": "1.0.0"})
    active_champion: str = Field(..., json_schema_extra={"example": "xgboost"})
    models_loaded: Dict[str, bool] = Field(..., json_schema_extra={"example": {"xgboost": True, "randomforest": True, "logisticregression": True}})
    features_count: int = Field(..., json_schema_extra={"example": 69})
    dataset_available: bool = Field(..., json_schema_extra={"example": True})

class ModelInfo(BaseModel):
    id: str = Field(..., json_schema_extra={"example": "xgboost"})
    name: str = Field(..., json_schema_extra={"example": "XGBoost Classifier"})
    type: str = Field(..., json_schema_extra={"example": "Gradient Boosted Decision Trees"})
    loaded: bool = Field(..., json_schema_extra={"example": True})
    is_champion: bool = Field(..., json_schema_extra={"example": True})
    features_required: int = Field(..., json_schema_extra={"example": 69})
    description: str
    accuracy: Optional[float] = None
    f1_score: Optional[float] = None
    fpr: Optional[float] = None
    roc_auc: Optional[float] = None

class ModelsResponse(BaseModel):
    models: List[ModelInfo]
    champion: str
    total_features: int

class MetricsResponse(BaseModel):
    models: Dict[str, Any]
    summary_table: List[Dict[str, Any]]
    features_metadata: Dict[str, Any]
