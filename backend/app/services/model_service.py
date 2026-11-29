# -*- coding: utf-8 -*-
"""Service managing model loading, schema alignment, and real-time CPU inference."""

import io
import json
import logging
import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union

import pandas as pd
from fastapi import HTTPException

from backend.app.core.config import settings
from backend.app.schemas.models import HealthResponse, ModelInfo, ModelsResponse, MetricsResponse
from backend.app.schemas.predict import (
    PredictionResult,
    BatchPredictionResponse,
    CsvPredictionResponse
)
from ml.inference import SentinelPredictor

logger = logging.getLogger(__name__)


class ModelService:
    """Singleton service for model caching, metadata retrieval, and inference orchestration."""

    def __init__(self):
        self.predictors: Dict[str, SentinelPredictor] = {}
        self.metadata: Dict[str, Any] = {}
        self.evaluation_results: Dict[str, Any] = {}
        self.evaluation_summary: List[Dict[str, Any]] = []
        self._is_initialized: bool = False

    def load_all_models(self) -> None:
        """Load all available baseline models into memory once at startup."""
        logger.info("Initializing ModelService and loading trained model artifacts...")
        
        # Load feature metadata
        if settings.FEATURE_METADATA_PATH.exists():
            with open(settings.FEATURE_METADATA_PATH, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)
            logger.info(f"Loaded feature metadata ({self.metadata.get('num_features', 0)} active features).")
        else:
            logger.warning(f"Feature metadata not found at {settings.FEATURE_METADATA_PATH}")

        # Load evaluation metrics if present
        if settings.EVALUATION_RESULTS_PATH.exists():
            try:
                with open(settings.EVALUATION_RESULTS_PATH, "r", encoding="utf-8") as f:
                    self.evaluation_results = json.load(f)
            except Exception as e:
                logger.error(f"Failed to parse evaluation results: {e}")

        # Load evaluation summary CSV if present
        if settings.EVALUATION_SUMMARY_PATH.exists():
            try:
                df_summary = pd.read_csv(settings.EVALUATION_SUMMARY_PATH)
                self.evaluation_summary = df_summary.to_dict(orient="records")
            except Exception as e:
                logger.error(f"Failed to parse evaluation summary: {e}")

        # Load each model predictor
        for model_id, model_path in settings.MODEL_PATHS.items():
            if Path(model_path).exists():
                try:
                    predictor = SentinelPredictor(
                        model_path=str(model_path),
                        metadata_path=str(settings.FEATURE_METADATA_PATH),
                        imputer_path=str(settings.IMPUTER_PATH),
                        scaler_path=str(settings.SCALER_PATH)
                    )
                    self.predictors[model_id.lower()] = predictor
                    logger.info(f"Successfully loaded model: {model_id} from {model_path}")
                except Exception as e:
                    logger.error(f"Error initializing predictor for {model_id}: {e}")
            else:
                logger.warning(f"Model artifact not found for {model_id} at {model_path}")

        self._is_initialized = True
        logger.info(f"ModelService ready. {len(self.predictors)} models loaded.")

    def get_predictor(self, model_name: Optional[str] = None) -> SentinelPredictor:
        """Get predictor by model name (case-insensitive) or return champion."""
        name_str = model_name.strip() if isinstance(model_name, str) and model_name.strip() else settings.CHAMPION_MODEL
        normalized = name_str.lower()
        if normalized not in self.predictors:
            valid_models = list(self.predictors.keys())
            raise HTTPException(
                status_code=400,
                detail=f"Model '{model_name}' is not loaded. Available models: {valid_models}"
            )
        return self.predictors[normalized]

    def get_health_status(self) -> HealthResponse:
        """Return system health, loaded models, and feature configuration."""
        dataset_zip = settings.BASE_DIR / "MachineLearningCSV.zip"
        dataset_exists = dataset_zip.exists() or (settings.PROCESSED_DATA_DIR / "dataset_splits.npz").exists()
        
        models_loaded_map = {
            m_id: (m_id in self.predictors)
            for m_id in settings.MODEL_PATHS.keys()
        }

        return HealthResponse(
            status="healthy" if len(self.predictors) > 0 else "degraded",
            version=settings.VERSION,
            active_champion=settings.CHAMPION_MODEL,
            models_loaded=models_loaded_map,
            features_count=self.metadata.get("num_features", 69),
            dataset_available=dataset_exists
        )

    def get_models_info(self) -> ModelsResponse:
        """Return metadata and benchmark scores for all models."""
        models_list: List[ModelInfo] = []

        descriptions = {
            "xgboost": "Gradient Boosted Decision Trees with extreme gradient optimization",
            "randomforest": "Bagged ensemble of deep decision trees with feature sub-sampling",
            "logisticregression": "Linear L2-regularized logistic regression classification baseline"
        }
        
        friendly_names = {
            "xgboost": "XGBoost Classifier",
            "randomforest": "Random Forest Classifier",
            "logisticregression": "Logistic Regression Classifier"
        }

        eval_keys = {
            "xgboost": "XGBoost",
            "randomforest": "RandomForest",
            "logisticregression": "LogisticRegression"
        }

        for model_id in settings.MODEL_PATHS.keys():
            is_loaded = model_id in self.predictors
            eval_key = eval_keys.get(model_id, "")
            eval_data = self.evaluation_results.get(eval_key, {})

            models_list.append(ModelInfo(
                id=model_id,
                name=friendly_names.get(model_id, model_id.title()),
                type=descriptions.get(model_id, "Supervised Classifier"),
                loaded=is_loaded,
                is_champion=(model_id == settings.CHAMPION_MODEL),
                features_required=self.metadata.get("num_features", 69),
                description=descriptions.get(model_id, ""),
                accuracy=round(eval_data.get("accuracy", 0.0), 4) if eval_data else None,
                f1_score=round(eval_data.get("f1_binary", 0.0), 4) if eval_data else None,
                fpr=round(eval_data.get("false_positive_rate", 0.0), 4) if eval_data else None,
                roc_auc=round(eval_data.get("roc_auc", 0.0), 4) if eval_data and eval_data.get("roc_auc") else None
            ))

        return ModelsResponse(
            models=models_list,
            champion=settings.CHAMPION_MODEL,
            total_features=self.metadata.get("num_features", 69)
        )

    def get_metrics(self) -> MetricsResponse:
        """Return comprehensive evaluation metrics read from real evaluation artifacts."""
        return MetricsResponse(
            models=self.evaluation_results,
            summary_table=self.evaluation_summary,
            features_metadata=self.metadata
        )

    def predict_single(
        self,
        features: Dict[str, Union[float, int]],
        model_name: Optional[str] = None
    ) -> PredictionResult:
        """Predict a single flow."""
        predictor = self.get_predictor(model_name)
        chosen_model = (model_name.strip() if isinstance(model_name, str) and model_name.strip() else settings.CHAMPION_MODEL).lower()

        if not features:
            raise HTTPException(status_code=422, detail="Flow feature dictionary cannot be empty.")

        try:
            df = pd.DataFrame([features])
            res = predictor.predict(df)
            pred_item = res["predictions"][0]
            
            return PredictionResult(
                prediction=pred_item["prediction"],
                is_attack=pred_item["is_attack"],
                confidence=pred_item["attack_probability"] if pred_item["is_attack"] else round(1.0 - pred_item["attack_probability"], 4),
                attack_probability=pred_item["attack_probability"],
                risk_score=pred_item["risk_score"],
                severity=pred_item["severity"],
                model_name=chosen_model,
                timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
            )
        except Exception as e:
            logger.error(f"Error during single prediction: {e}")
            raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")

    def predict_batch(
        self,
        flows: List[Dict[str, Union[float, int]]],
        model_name: Optional[str] = None
    ) -> BatchPredictionResponse:
        """Predict a list of flows."""
        predictor = self.get_predictor(model_name)
        chosen_model = (model_name.strip() if isinstance(model_name, str) and model_name.strip() else settings.CHAMPION_MODEL).lower()

        if not flows:
            raise HTTPException(status_code=422, detail="Flows list cannot be empty.")
        if len(flows) > 50000:
            raise HTTPException(status_code=413, detail="Batch size exceeds maximum limit of 50,000 flows.")

        try:
            df = pd.DataFrame(flows)
            res = predictor.predict(df)
            now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
            
            out_preds = []
            for pred_item in res["predictions"]:
                conf = pred_item["attack_probability"] if pred_item["is_attack"] else round(1.0 - pred_item["attack_probability"], 4)
                out_preds.append(PredictionResult(
                    prediction=pred_item["prediction"],
                    is_attack=pred_item["is_attack"],
                    confidence=conf,
                    attack_probability=pred_item["attack_probability"],
                    risk_score=pred_item["risk_score"],
                    severity=pred_item["severity"],
                    model_name=chosen_model,
                    timestamp=now_iso
                ))

            total = len(out_preds)
            attacks = res["attack_count"]
            benign = res["benign_count"]
            ratio = round(attacks / total, 4) if total > 0 else 0.0

            return BatchPredictionResponse(
                model_name=chosen_model,
                total_flows=total,
                attack_count=attacks,
                benign_count=benign,
                attack_ratio=ratio,
                predictions=out_preds,
                timestamp=now_iso
            )
        except Exception as e:
            logger.error(f"Error during batch prediction: {e}")
            raise HTTPException(status_code=500, detail=f"Batch inference error: {str(e)}")

    def predict_csv(
        self,
        content: bytes,
        filename: str,
        model_name: Optional[str] = None
    ) -> CsvPredictionResponse:
        """Parse uploaded CSV bytes and run prediction on all rows."""
        predictor = self.get_predictor(model_name)
        chosen_model = (model_name.strip() if isinstance(model_name, str) and model_name.strip() else settings.CHAMPION_MODEL).lower()

        try:
            df = pd.read_csv(io.BytesIO(content), low_memory=False)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid or corrupted CSV file: {str(e)}")

        if df.empty:
            raise HTTPException(status_code=422, detail="Uploaded CSV file is empty.")

        try:
            res = predictor.predict(df)
            now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
            
            severity_counts = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
            formatted_predictions = []

            for i, p in enumerate(res["predictions"]):
                severity_counts[p["severity"]] = severity_counts.get(p["severity"], 0) + 1
                
                # Capture port / duration if present in source columns
                port_val = None
                duration_val = None
                for col in df.columns:
                    col_clean = col.strip()
                    if col_clean == "Destination Port":
                        port_val = int(df[col].iloc[i]) if pd.notnull(df[col].iloc[i]) else None
                    elif col_clean == "Flow Duration":
                        duration_val = float(df[col].iloc[i]) if pd.notnull(df[col].iloc[i]) else None

                formatted_predictions.append({
                    "id": i + 1,
                    "prediction": p["prediction"],
                    "is_attack": p["is_attack"],
                    "attack_probability": p["attack_probability"],
                    "risk_score": p["risk_score"],
                    "severity": p["severity"],
                    "port": port_val,
                    "duration": duration_val
                })

            total = len(formatted_predictions)
            attacks = res["attack_count"]
            benign = res["benign_count"]

            return CsvPredictionResponse(
                filename=filename,
                model_name=chosen_model,
                total_flows=total,
                attack_count=attacks,
                benign_count=benign,
                attack_ratio=round(attacks / total, 4) if total > 0 else 0.0,
                severity_breakdown=severity_counts,
                predictions=formatted_predictions,
                timestamp=now_iso
            )
        except Exception as e:
            logger.error(f"Error during CSV prediction: {e}")
            raise HTTPException(status_code=500, detail=f"CSV inference error: {str(e)}")


model_service = ModelService()
