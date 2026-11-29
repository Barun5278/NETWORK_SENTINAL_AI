# -*- coding: utf-8 -*-
"""Model training CLI: train Logistic Regression, Random Forest, XGBoost baselines."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import argparse
import logging
import numpy as np
from ml.classification.baselines import train_all_baselines

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="SentinelAI Baseline Model Training")
    parser.add_argument("--data-file", default="data/processed/dataset_splits.npz", help="Path to preprocessed splits")
    parser.add_argument("--models-dir", default="models/baselines", help="Directory to save trained model artifacts")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    data_path = Path(args.data_file)
    if not data_path.exists():
        logger.error(f"Processed dataset not found at {data_path}. Run python scripts/prepare_data.py first.")
        return

    logger.info(f"Loading preprocessed splits from {data_path}...")
    data = np.load(data_path)
    X_train = data["X_train"]
    y_train = data["y_bin_train"]

    logger.info(f"Training baselines on {len(X_train):,} samples with {X_train.shape[1]} features...")
    trained = train_all_baselines(
        X_train=X_train,
        y_train=y_train,
        models_dir=args.models_dir,
        random_state=args.seed
    )

    print("\n==========================================")
    print("Baseline Training Summary:")
    for name, info in trained.items():
        print(f"  - {name}: trained in {info['train_time_sec']:.2f}s | Saved: {info['artifact_path']}")
    print("==========================================\n")

if __name__ == "__main__":
    main()
