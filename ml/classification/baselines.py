# -*- coding: utf-8 -*-
"""Implementation and training of static ML baselines: Logistic Regression, Random Forest, XGBoost."""

import json
import logging
import time
import joblib
import numpy as np
from pathlib import Path
from typing import Dict, Any, Tuple
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

logger = logging.getLogger(__name__)


def get_baseline_models(random_state: int = 42) -> Dict[str, Any]:
    """Return dictionary of configured baseline classifiers optimized for 16 GB RAM CPU."""
    return {
        "LogisticRegression": LogisticRegression(
            max_iter=1000,
            C=1.0,
            solver="lbfgs",
            random_state=random_state,
            n_jobs=-1
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=100,
            max_depth=16,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=random_state,
            n_jobs=-1
        ),
        "XGBoost": XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=random_state,
            n_jobs=-1,
            eval_metric="logloss"
        )
    }


def train_single_model(
    name: str,
    model: Any,
    X_train: np.ndarray,
    y_train: np.ndarray,
    save_dir: Path
) -> Tuple[Any, float]:
    """Train a single model and record execution elapsed time."""
    logger.info(f"Training {name} on {len(X_train):,} samples...")
    start_time = time.time()
    model.fit(X_train, y_train)
    elapsed = time.time() - start_time
    logger.info(f"Finished {name} in {elapsed:.2f} seconds.")
    
    save_path = save_dir / f"{name.lower()}.joblib"
    joblib.dump(model, save_path)
    logger.info(f"Saved model artifact to {save_path}")
    return model, elapsed


def train_all_baselines(
    X_train: np.ndarray,
    y_train: np.ndarray,
    models_dir: str = "models/baselines",
    random_state: int = 42
) -> Dict[str, Dict[str, Any]]:
    """Train all three baseline models and persist artifacts."""
    save_dir = Path(models_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    
    models = get_baseline_models(random_state=random_state)
    trained = {}
    
    for name, model in models.items():
        trained_model, train_time = train_single_model(name, model, X_train, y_train, save_dir)
        trained[name] = {
            "model": trained_model,
            "train_time_sec": train_time,
            "artifact_path": str(save_dir / f"{name.lower()}.joblib")
        }
        
    return trained
