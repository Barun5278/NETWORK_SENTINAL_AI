# -*- coding: utf-8 -*-
"""Pydantic schemas for flow inference and predictions."""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, ConfigDict

class SingleFlowInput(BaseModel):
    model_config = ConfigDict(extra="allow")
    features: Optional[Dict[str, Union[float, int]]] = None

class PredictionRequest(BaseModel):
    model_name: Optional[str] = Field("xgboost", description="Model identifier: xgboost, randomforest, logisticregression")
    features: Dict[str, Any] = Field(..., description="Key-value map of network flow features")

class PredictionResult(BaseModel):
    prediction: str = Field(..., json_schema_extra={"example": "ATTACK"})
    is_attack: bool = Field(..., json_schema_extra={"example": True})
    confidence: float = Field(..., json_schema_extra={"example": 0.9995})
    attack_probability: float = Field(..., json_schema_extra={"example": 0.9995})
    risk_score: float = Field(..., json_schema_extra={"example": 99.9})
    severity: str = Field(..., json_schema_extra={"example": "CRITICAL"})
    model_name: str = Field(..., json_schema_extra={"example": "xgboost"})
    timestamp: str

class BatchPredictionRequest(BaseModel):
    model_name: Optional[str] = Field("xgboost", description="Model identifier")
    flows: List[Dict[str, Any]] = Field(..., description="List of flow feature dictionaries")

class BatchPredictionResponse(BaseModel):
    model_name: str
    total_flows: int
    attack_count: int
    benign_count: int
    attack_ratio: float
    predictions: List[PredictionResult]
    timestamp: str

class CsvPredictionResponse(BaseModel):
    filename: str
    model_name: str
    total_flows: int
    attack_count: int
    benign_count: int
    attack_ratio: float
    severity_breakdown: Dict[str, int]
    predictions: List[Dict[str, Any]]
    timestamp: str
