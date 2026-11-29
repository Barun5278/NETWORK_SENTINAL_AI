# SentinelAI: Project Plan & Milestone Roadmap

## Problem Statement
**SIH26153**: AI Based Network Attack Forecasting from Network Traffic Data.

## Core Research Question
> *"Can temporal network-state modeling improve attack forecasting compared with conventional flow-level classification?"*

---

## Milestone Breakdown & Execution Roadmap

### Milestone 1: Project Foundation, Dataset Inventory, Data Audit, Research Feasibility [IN PROGRESS]
- **Objectives**: Initialize modular project skeleton, inventory dataset assets, analyze feasibility of temporal vs. static modeling, create source-of-truth documentation (`PROJECT_CONTEXT.md`, `README.md`, `ARCHITECTURE.md`, `DATASET_AUDIT.md`).
- **Deliverables**:
  - Validated folder hierarchy supporting ML, backend, and frontend.
  - Complete data audit of `MachineLearningCSV.zip` (2.83M rows, 79 features, 15 classes).
  - Explicit documentation of timestamp limitations and mitigation strategy.
- **Verification**: Clean imports, environment requirements verified, audit report published.

### Milestone 2: Data Preprocessing, Feature Engineering & Dataset Preparation
- **Objectives**: Build robust, leak-free preprocessing pipelines.
- **Deliverables**:
  - Column cleaning (whitespace trimming, non-ASCII label normalization).
  - Handling infinities, NaNs, duplicate flows.
  - Feature selection / correlation filtering to reduce collinearity.
  - Stratified, leak-free train/val/test split generator (fixed seeds).
  - Scaler serialization (`StandardScaler` / `RobustScaler` fit ONLY on training sets).
- **Verification**: Zero data leakage, deterministic split reproducibility tests.

### Milestone 3: Static ML Baseline Experiments
- **Objectives**: Train and evaluate flow-level classifiers as empirical baselines.
- **Deliverables**:
  - Baseline 1: Logistic Regression (linear baseline).
  - Baseline 2: Random Forest (ensemble baseline).
  - Baseline 3: XGBoost (gradient boosted tree state-of-the-art).
  - Multi-class and binary classification metrics: Precision, Recall, Macro-F1, PR-AUC, Confusion Matrix.
- **Verification**: Cross-validated benchmark table saved to `models/baselines/benchmark_results.json`.

### Milestone 4: Time-Window Network-State Construction & Sequence Dataset
- **Objectives**: Define mathematical formulation for network-state representation $S_t$.
- **Deliverables**:
  - Time-window aggregation module ($S_t = [f_{\text{vol}}, f_{\text{proto}}, f_{\text{err}}, f_{\text{flow_stats}}]$ over window $\Delta t$).
  - Chronological sliding-window sequence generator ($X = [S_{t-W+1}, \dots, S_t]$).
  - Label assignment for lookahead horizon $K$ ($Y = S_{t+K}$ or attack occurrence in $[t+1, t+K]$).
  - Strict temporal train/test splitting (train on past, test on future; no future-to-past leakage).
- **Verification**: Sequence shape validation, timestamp monotonicity checks.

### Milestone 5: Temporal Sequence Modeling (LSTM / GRU)
- **Objectives**: Train recurrent temporal models to capture state transitions.
- **Deliverables**:
  - PyTorch LSTM/GRU sequence model architecture.
  - Efficient sequence dataloaders for 16 GB RAM laptop constraint.
  - Early stopping, gradient clipping, learning rate scheduling.
- **Verification**: Convergence on loss, training/validation loss curves logged.

### Milestone 6: Future-State Prediction & K-Step Inference
- **Objectives**: Forecast network-state vectors and threat categories $K$ steps ahead.
- **Deliverables**:
  - Multi-step forecasting engine ($K=1, 3, 5$ time windows ahead).
  - State error estimation (MAE / MSE between predicted state and actual network state).
  - Comparative benchmark: Temporal Model vs. Static Flow-level Classifiers.
- **Verification**: Head-to-head empirical validation proving or disproving research question.

### Milestone 7: Threat Probability, Infiltration Estimation & MITRE ATT&CK Mapping
- **Objectives**: Convert raw predictions into actionable cybersecurity intelligence.
- **Deliverables**:
  - Infiltration probability estimator using sequential transition likelihood.
  - Attack stage mapping to MITRE ATT&CK tactics (Reconnaissance -> Initial Access -> Lateral Movement -> Exfiltration).
  - Composite cyber risk score ($0 - 100$) combining predicted severity and asset sensitivity.
- **Verification**: Validated rule/probabilistic mapping against domain cybersecurity standards.

### Milestone 8: Explainability & Interpretability
- **Objectives**: Provide transparent rationale for SOC analysts.
- **Deliverables**:
  - Tree-based SHAP / Feature Attribution for static baselines.
  - Temporal feature saliency / attention weights for sequence predictions.
  - Top contributing features per alert rendered into structured JSON payloads.
- **Verification**: Explanations match expected feature behavior on attack signatures.

### Milestone 9: FastAPI Backend Engine
- **Objectives**: High-performance, lightweight local API serving models and inference streams.
- **Deliverables**:
  - Endpoints for traffic ingestion, batch scoring, real-time prediction, forecasting, and telemetry.
  - Pydantic schemas validating input flow vectors and sequence states.
  - Background simulation runner to playback test sequences for realistic SOC demonstration.
- **Verification**: Complete API test suite using `pytest` and `httpx`.

### Milestone 10: React SOC Web Dashboard
- **Objectives**: Intuitive, responsive, analyst-ready user interface.
- **Deliverables**:
  - Real-time network telemetry feed and alert queue.
  - Temporal attack forecast horizon visualizer ($K$-step outlook).
  - MITRE ATT&CK kill-chain stage progression radar.
  - SHAP explainability waterfall/bar charts.
  - Risk thermometer and incident response recommendations.
- **Verification**: Vite build cleanly succeeds, UI runs smoothly offline.

### Milestone 11: Testing, Performance & Edge-Device Optimization
- **Objectives**: End-to-end integration, performance benchmarking, memory profiling.
- **Deliverables**:
  - Total latency profile (< 50ms per state inference).
  - Memory consumption verification (< 4 GB RAM footprint).
  - Automated integration test suite covering ingestion to dashboard API.
- **Verification**: All integration tests passing locally on Windows laptop.

### Milestone 12: Academic Report, Viva Prep & Final Packaging
- **Objectives**: Scholarly documentation and live demonstration readiness.
- **Deliverables**:
  - Comprehensive academic project report with IEEE-style formatting.
  - Architecture and viva defence slide deck outline.
  - One-click launch scripts (`run_backend.bat`, `run_frontend.bat`).
- **Verification**: Reproducible execution from a fresh environment clone.\n