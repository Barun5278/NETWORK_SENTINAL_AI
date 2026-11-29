# -*- coding: utf-8 -*-
"""CLI tool for running inference on raw flows or CSV input files."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import argparse
import json
import logging
import pandas as pd
from ml.inference import SentinelPredictor

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="SentinelAI Inference CLI")
    parser.add_argument("--input-csv", required=True, help="Path to input CSV containing network flows")
    parser.add_argument("--model", default="models/baselines/xgboost.joblib", help="Path to trained model artifact")
    parser.add_argument("--output-json", default=None, help="Optional output path to save JSON predictions")
    parser.add_argument("--limit", type=int, default=10, help="Number of preview records to display")
    args = parser.parse_args()

    predictor = SentinelPredictor(model_path=args.model)
    df = pd.read_csv(args.input_csv, nrows=args.limit)
    print(f"Loaded {len(df)} flows from {args.input_csv} for inference...")
    
    result = predictor.predict(df)
    
    print("\n========================================================")
    print(f"SentinelAI Inference Result (Total Flows: {result['total_flows']}):")
    print(f"  - Detected Attacks: {result['attack_count']}")
    print(f"  - Benign Flows:     {result['benign_count']}")
    print("--------------------------------------------------------")
    print("Sample Output Records:")
    for i, pred in enumerate(result["predictions"][:5]):
        print(f"  Flow {i+1}: {pred['prediction']} (Risk: {pred['risk_score']}%, Severity: {pred['severity']})")
    print("========================================================\n")

    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"Full inference output saved to {args.output_json}")

if __name__ == "__main__":
    main()
