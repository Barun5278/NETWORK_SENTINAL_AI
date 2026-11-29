# -*- coding: utf-8 -*-
"""Data preparation CLI: clean, stratified sample, leak-free split, scale, and save."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import argparse
import logging
from ml.preprocessing.pipeline import DatasetPreparationPipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="SentinelAI Data Preparation Pipeline")
    parser.add_argument("--zip-path", default="MachineLearningCSV.zip", help="Path to raw zip file")
    parser.add_argument("--output-dir", default="data/processed", help="Directory to save preprocessed splits")
    parser.add_argument("--sample-size", type=int, default=150000, help="Target sample size (preserves all rare attacks)")
    parser.add_argument("--full", action="store_true", help="Process complete 2.8M dataset")
    parser.add_argument("--scaler", choices=["robust", "standard"], default="robust", help="Feature scaler type")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    args = parser.parse_args()

    pipeline = DatasetPreparationPipeline(
        zip_path=args.zip_path,
        output_dir=args.output_dir,
        random_seed=args.seed,
        scaler_type=args.scaler
    )

    df = pipeline.load_and_sample(
        sample_size=args.sample_size,
        full_dataset=args.full
    )

    result = pipeline.process_and_split(df)
    print("\nData Preparation Complete!")
    print(f"Features: {len(result['feature_cols'])}")
    print(f"Train split: {len(result['X_train']):,} rows")
    print(f"Validation split: {len(result['X_val']):,} rows")
    print(f"Test split: {len(result['X_test']):,} rows")

if __name__ == "__main__":
    main()
