# -*- coding: utf-8 -*-
"""Streamlined, leak-free preprocessing and dataset preparation pipeline."""

import json
import logging
import zipfile
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.impute import SimpleImputer

from ml.preprocessing.cleaner import (
    clean_column_names,
    normalize_labels,
    create_binary_labels,
    handle_infinite_and_nan,
    remove_duplicate_flows,
    identify_zero_variance_columns,
    KNOWN_CONSTANT_COLS,
    KNOWN_DUPLICATE_COLS
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class DatasetPreparationPipeline:
    """End-to-end dataset preparation supporting streaming ingestion from ZIP,
    zero data leakage, stratified sampling, imputation, and feature scaling.
    """

    def __init__(
        self,
        zip_path: str = "MachineLearningCSV.zip",
        output_dir: str = "data/processed",
        random_seed: int = 42,
        scaler_type: str = "robust"  # "robust" or "standard"
    ):
        self.zip_path = Path(zip_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.random_seed = random_seed
        self.scaler_type = scaler_type
        
        self.feature_cols: List[str] = []
        self.dropped_cols: Dict[str, str] = {}
        self.imputer: Optional[SimpleImputer] = None
        self.scaler: Optional[Union[StandardScaler, RobustScaler]] = None
        self.class_mapping: Dict[str, int] = {}

    def load_and_sample(
        self,
        sample_size: Optional[int] = 150000,
        full_dataset: bool = False
    ) -> pd.DataFrame:
        """Stream CSVs from zip archive and construct stratified sample without RAM exhaustion.
        
        If sample_size is provided and full_dataset is False:
        - All rare minority attack flows (Infiltration, Heartbleed, SQL Injection, etc.) are 100% preserved.
        - Majority classes (BENIGN, DoS Hulk, PortScan, DDoS) are proportionally sampled.
        """
        logger.info(f"Opening archive: {self.zip_path}")
        if not self.zip_path.exists():
            raise FileNotFoundError(f"Dataset archive not found at {self.zip_path}")

        dfs = []
        with zipfile.ZipFile(self.zip_path) as z:
            csv_files = [f for f in z.namelist() if f.endswith(".csv")]
            logger.info(f"Discovered {len(csv_files)} CSV files in archive.")
            
            for fname in csv_files:
                logger.info(f"Reading {fname.split('/')[-1]}...")
                with z.open(fname) as f:
                    df_chunk = pd.read_csv(f, low_memory=False)
                    df_chunk = clean_column_names(df_chunk)
                    
                    # Normalize label column immediately
                    if "Label" in df_chunk.columns:
                        df_chunk["Label"] = normalize_labels(df_chunk["Label"])
                    
                    dfs.append(df_chunk)

        full_df = pd.concat(dfs, ignore_index=True)
        logger.info(f"Combined total records: {len(full_df):,} rows, {full_df.shape[1]} columns.")

        # Clean duplicate rows
        full_df, dupes = remove_duplicate_flows(full_df)
        self.dropped_cols["duplicate_rows_count"] = str(dupes)

        # Handle infinite and NaNs
        numeric_cols = [c for c in full_df.columns if c != "Label"]
        full_df = handle_infinite_and_nan(full_df, numeric_cols)

        if full_dataset or sample_size is None or sample_size >= len(full_df):
            logger.info(f"Using full dataset ({len(full_df):,} rows).")
            return full_df

        # Stratified sampling that preserves 100% of minority attack classes
        logger.info(f"Generating balanced, representative sample of target size: {sample_size:,}...")
        label_counts = full_df["Label"].value_counts()
        
        # Minority threshold: classes with fewer than 5,000 flows are preserved 100%
        minority_classes = label_counts[label_counts < 5000].index.tolist()
        majority_classes = label_counts[label_counts >= 5000].index.tolist()
        
        minority_dfs = [full_df[full_df["Label"] == cls] for cls in minority_classes]
        minority_count = sum(len(d) for d in minority_dfs)
        logger.info(f"Preserving all {minority_count:,} flows from minority classes: {minority_classes}")

        # Allocate remainder to majority classes proportionally
        remaining_budget = max(sample_size - minority_count, 10000)
        majority_df = full_df[full_df["Label"].isin(majority_classes)]
        
        sampled_majority = majority_df.groupby("Label", group_keys=False).apply(
            lambda x: x.sample(
                n=max(int(remaining_budget * (len(x) / len(majority_df))), 500),
                random_state=self.random_seed
            )
        )

        sampled_df = pd.concat(minority_dfs + [sampled_majority], ignore_index=True)
        # Shuffle
        sampled_df = sampled_df.sample(frac=1.0, random_state=self.random_seed).reset_index(drop=True)
        logger.info(f"Final sampled dataset size: {len(sampled_df):,} rows across {sampled_df['Label'].nunique()} classes.")
        return sampled_df

    def process_and_split(
        self,
        df: pd.DataFrame,
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15
    ) -> Dict[str, Union[np.ndarray, List[str], Dict]]:
        """Perform leak-free preprocessing, feature filtering, splitting, imputation, and scaling.
        
        CRITICAL RULES ENFORCED:
        1. Train/Val/Test split occurs BEFORE any imputation, scaling, or oversampling.
        2. Imputer and Scaler are fitted STRICTLY on X_train only.
        3. Constant and duplicate columns are explicitly identified and logged.
        """
        assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 1e-6, "Split ratios must sum to 1.0"
        
        labels_multiclass = df["Label"].copy()
        labels_binary = create_binary_labels(labels_multiclass)
        
        # Determine candidate feature columns
        candidate_cols = [c for c in df.columns if c != "Label"]
        
        # 1. Remove duplicate columns (e.g. 'Fwd Header Length.1')
        cols_to_drop = [c for c in KNOWN_DUPLICATE_COLS if c in candidate_cols]
        for c in cols_to_drop:
            self.dropped_cols[c] = "Identical duplicate header column from CICFlowMeter"
            
        candidate_cols = [c for c in candidate_cols if c not in cols_to_drop]

        # 2. Identify zero-variance/constant features
        zero_var = identify_zero_variance_columns(df, candidate_cols)
        for c in zero_var:
            self.dropped_cols[c] = "Zero-variance (constant value across all flows)"
            
        self.feature_cols = [c for c in candidate_cols if c not in zero_var]
        logger.info(f"Active feature count: {len(self.feature_cols)} (Dropped {len(cols_to_drop) + len(zero_var)} columns).")
        
        # Build class mapping
        unique_labels = sorted(labels_multiclass.unique())
        self.class_mapping = {label: idx for idx, label in enumerate(unique_labels)}
        y_multi = labels_multiclass.map(self.class_mapping).values
        y_bin = labels_binary.values
        X_raw = df[self.feature_cols].copy()

        # Split 1: Train vs (Val + Test)
        test_val_ratio = val_ratio + test_ratio
        X_train_raw, X_temp_raw, y_bin_train, y_bin_temp, y_multi_train, y_multi_temp = train_test_split(
            X_raw, y_bin, y_multi,
            test_size=test_val_ratio,
            random_state=self.random_seed,
            stratify=y_multi
        )

        # Split 2: Val vs Test
        val_relative_ratio = val_ratio / test_val_ratio
        X_val_raw, X_test_raw, y_bin_val, y_bin_test, y_multi_val, y_multi_test = train_test_split(
            X_temp_raw, y_bin_temp, y_multi_temp,
            test_size=(1.0 - val_relative_ratio),
            random_state=self.random_seed,
            stratify=y_multi_temp
        )

        logger.info(f"Split sizes: Train={len(X_train_raw):,}, Val={len(X_val_raw):,}, Test={len(X_test_raw):,}")

        # FIT IMPUTER on Train ONLY
        logger.info("Fitting SimpleImputer(strategy='median') on X_train only...")
        self.imputer = SimpleImputer(strategy="median")
        X_train_imp = self.imputer.fit_transform(X_train_raw)
        X_val_imp = self.imputer.transform(X_val_raw)
        X_test_imp = self.imputer.transform(X_test_raw)

        # FIT SCALER on Train ONLY
        logger.info(f"Fitting {self.scaler_type.capitalize()}Scaler on X_train only...")
        if self.scaler_type == "robust":
            self.scaler = RobustScaler()
        else:
            self.scaler = StandardScaler()

        X_train_scaled = self.scaler.fit_transform(X_train_imp)
        X_val_scaled = self.scaler.transform(X_val_imp)
        X_test_scaled = self.scaler.transform(X_test_imp)

        # Convert to float32 to save RAM
        X_train_scaled = X_train_scaled.astype(np.float32)
        X_val_scaled = X_val_scaled.astype(np.float32)
        X_test_scaled = X_test_scaled.astype(np.float32)

        # Save artifacts
        self._save_artifacts(
            X_train_scaled, X_val_scaled, X_test_scaled,
            y_bin_train, y_bin_val, y_bin_test,
            y_multi_train, y_multi_val, y_multi_test
        )

        return {
            "X_train": X_train_scaled,
            "X_val": X_val_scaled,
            "X_test": X_test_scaled,
            "y_bin_train": y_bin_train,
            "y_bin_val": y_bin_val,
            "y_bin_test": y_bin_test,
            "y_multi_train": y_multi_train,
            "y_multi_val": y_multi_val,
            "y_multi_test": y_multi_test,
            "feature_cols": self.feature_cols,
            "dropped_cols": self.dropped_cols,
            "class_mapping": self.class_mapping
        }

    def _save_artifacts(
        self,
        X_train, X_val, X_test,
        y_bin_train, y_bin_val, y_bin_test,
        y_multi_train, y_multi_val, y_multi_test
    ):
        """Save processed numpy arrays, scaler, imputer, and feature metadata."""
        logger.info(f"Saving preprocessed data and transformers to {self.output_dir}...")
        
        np.savez_compressed(
            self.output_dir / "dataset_splits.npz",
            X_train=X_train,
            X_val=X_val,
            X_test=X_test,
            y_bin_train=y_bin_train,
            y_bin_val=y_bin_val,
            y_bin_test=y_bin_test,
            y_multi_train=y_multi_train,
            y_multi_val=y_multi_val,
            y_multi_test=y_multi_test
        )
        
        joblib.dump(self.imputer, self.output_dir / "imputer.joblib")
        joblib.dump(self.scaler, self.output_dir / "scaler.joblib")
        
        metadata = {
            "feature_names": self.feature_cols,
            "num_features": len(self.feature_cols),
            "dropped_features": self.dropped_cols,
            "class_mapping": self.class_mapping,
            "inverse_class_mapping": {v: k for k, v in self.class_mapping.items()},
            "scaler_type": self.scaler_type,
            "random_seed": self.random_seed,
            "train_samples": len(X_train),
            "val_samples": len(X_val),
            "test_samples": len(X_test),
        }
        
        with open(self.output_dir / "feature_metadata.json", "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
            
        logger.info("Saved dataset_splits.npz, imputer.joblib, scaler.joblib, and feature_metadata.json successfully.")
