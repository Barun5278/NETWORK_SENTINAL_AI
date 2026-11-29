# -*- coding: utf-8 -*-
"""Model evaluation CLI: compute comprehensive metrics on test set and generate plots."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import argparse
import json
import logging
import joblib
import numpy as np
import pandas as pd
from ml.evaluation.evaluator import evaluate_classifier, plot_confusion_matrices, plot_model_comparison

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="SentinelAI Baseline Evaluation")
    parser.add_argument("--data-file", default="data/processed/dataset_splits.npz", help="Path to preprocessed splits")
    parser.add_argument("--models-dir", default="models/baselines", help="Directory of trained model artifacts")
    parser.add_argument("--output-dir", default="models", help="Directory to save evaluation reports and plots")
    args = parser.parse_args()

    data_path = Path(args.data_file)
    if not data_path.exists():
        logger.error(f"Data file not found at {data_path}")
        return

    data = np.load(data_path)
    X_test = data["X_test"]
    y_test = data["y_bin_test"]

    models_dir = Path(args.models_dir)
    output_dir = Path(args.output_dir)
    plots_dir = output_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    model_files = {
        "LogisticRegression": models_dir / "logisticregression.joblib",
        "RandomForest": models_dir / "randomforest.joblib",
        "XGBoost": models_dir / "xgboost.joblib"
    }

    all_results = {}
    summary_rows = []

    for name, model_path in model_files.items():
        if not model_path.exists():
            logger.warning(f"Model artifact {model_path} not found. Skipping {name}.")
            continue
        model = joblib.load(model_path)
        res = evaluate_classifier(name, model, X_test, y_test)
        all_results[name] = res
        summary_rows.append({
            "Model": name,
            "Accuracy": round(res["accuracy"], 4),
            "Precision": round(res["precision"], 4),
            "Recall": round(res["recall"], 4),
            "F1-Score": round(res["f1_binary"], 4),
            "F1-Macro": round(res["f1_macro"], 4),
            "F1-Weighted": round(res["f1_weighted"], 4),
            "FPR": round(res["false_positive_rate"], 4),
            "ROC-AUC": round(res["roc_auc"], 4) if res["roc_auc"] else "N/A"
        })

    # Save JSON report
    report_path = output_dir / "evaluation_results.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    logger.info(f"Saved full evaluation metrics to {report_path}")

    # Save CSV summary
    summary_df = pd.DataFrame(summary_rows)
    csv_path = output_dir / "evaluation_summary.csv"
    summary_df.to_csv(csv_path, index=False)
    logger.info(f"Saved summary metrics table to {csv_path}")

    # Generate plots
    plot_confusion_matrices(all_results, plots_dir)
    plot_model_comparison(all_results, plots_dir)

    print("\n==========================================================================================")
    print("SentinelAI: Baseline Evaluation Summary (Held-Out Test Set):")
    print(summary_df.to_string(index=False))
    print("==========================================================================================\n")

if __name__ == "__main__":
    main()
