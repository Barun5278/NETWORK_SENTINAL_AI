# SentinelAI: Project Context & Source of Truth

*Last Updated: Working ML Pipeline Implementation (Milestones 1, 2, 3 Completed)*

## 1. Project Overview
- **Project Name**: SentinelAI
- **Project Title**: World Model-Based Network Attack Forecasting and Predictive Cyber Defense
- **Problem Statement**: SIH26153 — AI Based Network Attack Forecasting from Network Traffic Data
- **Central Research Question**:
  > *"Can temporal network-state modeling improve attack forecasting compared with conventional flow-level classification?"*

SentinelAI is an offline-capable, open-source AI platform designed to detect network intrusions and forecast future malicious activity. It models network-state transition dynamics, provides attack-stage mapping, and delivers decision support via an offline SOC dashboard.

---

## 2. Technology Stack (Verified & Operational)
- **Machine Learning**: Python 3.12, NumPy 2.3.5, Pandas 2.2.2, Scikit-learn 1.9.0, XGBoost 3.4.1, PyTorch 2.10.0, Matplotlib 3.10.8, Seaborn 0.13.2.
- **Backend**: FastAPI, Pydantic, Uvicorn (REST API, offline simulation engine).
- **Frontend**: React 18+, TypeScript, Vite, Tailwind CSS, Recharts (SOC Dashboard).
- **Target Environment**: Windows-compatible, local-first, zero cloud dependencies, runs comfortably on a 16 GB RAM laptop with integrated GPU/CPU.

---

## 3. Dataset Information & Audit Summary
- **Current Data Asset**: `MachineLearningCSV.zip` (CIC-IDS2017) located in root workspace.
  - Total records: **2,830,743 flows** across 8 CSV files.
  - Feature count: 79 raw columns (69 active features after eliminating 9 zero-variance/duplicate columns).
  - Classes: 15 (BENIGN at 80.30%, DoS Hulk at 8.16%, PortScan at 5.61%, DDoS at 4.52%, down to rare classes like Infiltration with 36 flows).
- **Data Engineering Decisions Applied**:
  - Removed **308,381 duplicate flows** (10.89%) to eliminate memorization and cross-split contamination.
  - Normalized all corrupted string labels (`Web Attack � ...` -> `Web Attack - ...`).
  - Implemented stratified sampling preserving **100% of minority attack classes** (`SSH-Patator`, `Bot`, `Web Attack - Brute Force`, `Web Attack - XSS`, `Infiltration`, `Web Attack - SQL Injection`, `Heartbleed`).
  - Strict **zero data leakage**: `SimpleImputer` and `RobustScaler` fitted **strictly on X_train only**.

---

## 4. Development Milestones & Status
- **Milestone 1: Project foundation, dataset inventory, data audit, research feasibility** -> **COMPLETED**
- **Milestone 2: Data preprocessing, feature engineering, dataset preparation** -> **COMPLETED**
  - Implemented `ml/preprocessing/cleaner.py` and `ml/preprocessing/pipeline.py`.
  - Implemented `scripts/prepare_data.py`.
  - Created unit tests in `tests/test_preprocessing.py` (6/6 passing).
- **Milestone 3: Static ML baseline experiments (LogReg, Random Forest, XGBoost)** -> **COMPLETED**
  - Implemented `ml/classification/baselines.py`.
  - Implemented `ml/evaluation/evaluator.py`.
  - Implemented `ml/inference.py`.
  - Implemented CLI scripts: `scripts/train_models.py`, `scripts/evaluate_models.py`, `scripts/predict.py`.
  - Trained all 3 models on 105,391 training flows.
  - Evaluated on 22,584 held-out test flows:
    - **XGBoost**: 99.80% Acc, 99.45% Prec, 99.60% Rec, 0.9953 F1, 0.15% FPR, 0.9999 ROC-AUC.
    - **Random Forest**: 99.67% Acc, 99.58% Prec, 98.84% Rec, 0.9921 F1, 0.11% FPR, 0.9998 ROC-AUC.
    - **Logistic Regression**: 75.45% Acc, 43.15% Prec, 52.75% Rec, 0.4747 F1, 18.50% FPR, 0.7426 ROC-AUC.
  - Generated and saved confusion matrices and comparison charts in `models/plots/`.
- **Milestone 4: Time-window network-state construction and sequence dataset creation** -> *NEXT TASK*
- **Milestone 5: Temporal model (LSTM sequence modeling)** -> *PENDING*
- **Milestone 6: Future-state forecasting and K-step inference** -> *PENDING*
- **Milestone 7: Threat probability, risk scoring, attack-stage interpretation, MITRE mapping** -> *PENDING*
- **Milestone 8: Explainability (SHAP & temporal feature attribution)** -> *PENDING*
- **Milestone 9: FastAPI backend** -> *PENDING*
- **Milestone 10: React SOC dashboard** -> *PENDING*
- **Milestone 11: Testing, integration, performance, and reliability** -> *PENDING*
- **Milestone 12: Academic report, architecture documentation, demo, and viva preparation** -> *PENDING*

---

## 5. Architectural Decisions & Rules
- **ADR-001**: Strict separation of static flow classification and temporal state forecasting.
- **ADR-002**: Zero data leakage. Scalers, imputers, and transformers are fitted strictly on `X_train`.
- **ADR-003**: Preservation of rare minority classes. Stratified downsampling preserves 100% of attack classes with < 5,000 instances.
- **ADR-004**: Fully offline operation with local model checkpoints (`models/baselines/*.joblib`) and JSON metadata.
- **ADR-005**: Strict Windows and low-RAM compatibility (total pipeline executes in under 2 minutes and uses < 1 GB resident RAM).

---

## 6. Current Progress & Next Task
- **Current Progress**:
  - Full working ML pipeline implemented, trained, evaluated, and verified.
  - All unit tests passing.
  - Reusable prediction engine and CLI inference tested on both benign and attack traffic.
- **Next Task**:
  - Proceed to **Milestone 4: Time-Window Network-State Construction and Sequence Dataset Creation** (mathematical formulation of time-windowed state vectors $S_t$ and construction of sequence training datasets for LSTM temporal modeling).\n