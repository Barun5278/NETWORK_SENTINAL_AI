# -*- coding: utf-8 -*-
"""Comprehensive evaluation suite: metrics, confusion matrices, and visualization plots."""

import json
import logging
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Dict, Any, List, Optional
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score
)

logger = logging.getLogger(__name__)


def evaluate_classifier(
    name: str,
    model: Any,
    X_test: np.ndarray,
    y_test: np.ndarray,
    class_names: Optional[List[str]] = None
) -> Dict[str, Any]:
    """Evaluate a trained model and return granular metrics dictionary."""
    logger.info(f"Evaluating {name} on {len(X_test):,} test samples...")
    y_pred = model.predict(X_test)
    
    # Calculate probabilities if supported
    y_prob = None
    if hasattr(model, "predict_proba"):
        try:
            y_prob = model.predict_proba(X_test)
        except Exception:
            pass

    acc = float(accuracy_score(y_test, y_pred))
    
    # Binary or Multiclass
    is_binary = len(np.unique(y_test)) <= 2
    
    if is_binary:
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1_bin = float(f1_score(y_test, y_pred, zero_division=0))
        f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
        f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))
        
        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()
        fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
        
        roc_auc = None
        if y_prob is not None and y_prob.shape[1] == 2:
            try:
                roc_auc = float(roc_auc_score(y_test, y_prob[:, 1]))
            except Exception:
                roc_auc = None

        report_dict = classification_report(y_test, y_pred, target_names=["BENIGN", "ATTACK"], output_dict=True, zero_division=0)
        
        metrics = {
            "model_name": name,
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1_binary": f1_bin,
            "f1_macro": f1_macro,
            "f1_weighted": f1_weighted,
            "false_positive_rate": fpr,
            "roc_auc": roc_auc,
            "confusion_matrix": cm.tolist(),
            "classification_report": report_dict,
            "sample_count": len(y_test)
        }
    else:
        f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
        f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))
        cm = confusion_matrix(y_test, y_pred)
        report_dict = classification_report(y_test, y_pred, target_names=class_names, output_dict=True, zero_division=0)
        
        metrics = {
            "model_name": name,
            "accuracy": acc,
            "f1_macro": f1_macro,
            "f1_weighted": f1_weighted,
            "confusion_matrix": cm.tolist(),
            "classification_report": report_dict,
            "sample_count": len(y_test)
        }
        
    logger.info(f"[{name}] Acc: {acc:.4f} | F1-Macro: {f1_macro:.4f} | F1-Weighted: {f1_weighted:.4f}")
    return metrics


def plot_confusion_matrices(results: Dict[str, Dict[str, Any]], plots_dir: Path):
    """Plot and save publication-quality confusion matrix heatmaps."""
    plots_dir.mkdir(parents=True, exist_ok=True)
    
    for name, res in results.items():
        cm = np.array(res["confusion_matrix"])
        fig, ax = plt.subplots(figsize=(6, 5))
        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=["BENIGN", "ATTACK"],
            yticklabels=["BENIGN", "ATTACK"],
            ax=ax
        )
        ax.set_title(f"Confusion Matrix: {name}")
        ax.set_xlabel("Predicted Label")
        ax.set_ylabel("True Label")
        plt.tight_layout()
        plot_path = plots_dir / f"confusion_matrix_{name.lower()}.png"
        fig.savefig(plot_path, dpi=200)
        plt.close(fig)
        logger.info(f"Saved confusion matrix plot: {plot_path}")


def plot_model_comparison(results: Dict[str, Dict[str, Any]], plots_dir: Path):
    """Generate comparative bar chart across models for key metrics."""
    plots_dir.mkdir(parents=True, exist_ok=True)
    
    models = list(results.keys())
    metrics_to_plot = ["accuracy", "precision", "recall", "f1_macro", "f1_weighted"]
    
    data = []
    for m in models:
        for metric in metrics_to_plot:
            if metric in results[m]:
                data.append({
                    "Model": m,
                    "Metric": metric.replace("_", " ").title(),
                    "Score": results[m][metric]
                })
                
    df_plot = pd.DataFrame(data)
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=df_plot, x="Metric", y="Score", hue="Model", palette="muted", ax=ax)
    ax.set_title("SentinelAI: Baseline Classifier Performance Comparison", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Score (0.0 - 1.0)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plot_path = plots_dir / "model_comparison.png"
    fig.savefig(plot_path, dpi=200)
    plt.close(fig)
    logger.info(f"Saved model comparison plot: {plot_path}")
