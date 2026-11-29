# SentinelAI: World Model-Based Network Attack Forecasting & Predictive Cyber Defense

[![Python: 3.12](https://img.shields.io/badge/Python-3.12-green.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-teal.svg)](https://fastapi.tiangolo.com/)
[![React: 18](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TypeScript-blue.svg)](https://react.dev/)
[![PyTorch: 2.10](https://img.shields.io/badge/Deep%20Learning-PyTorch%20CPU-orange.svg)](https://pytorch.org/)
[![Vite: 5.4](https://img.shields.io/badge/Bundler-Vite%205.4-purple.svg)](https://vitejs.dev/)
[![TailwindCSS: 3.4](https://img.shields.io/badge/Styling-TailwindCSS%203.4-38B2AC.svg)](https://tailwindcss.com/)
[![Tests: 30 Passed](https://img.shields.io/badge/Test%20Suite-30%2F30%20Passing-brightgreen.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **SIH Problem Statement SIH26153**: AI-Based Network Attack Forecasting from Network Traffic Data.  
> **Author**: **Barun Chauhan** (Registration No.: 12404021)  
> **Department**: Department of Computer Science & Engineering, Lovely Professional University, Phagwara, Punjab, India  
> **Course**: INT395 Capstone Project

---

## 1. Project Overview

Modern enterprise Security Operations Centers (SOCs) are predominantly governed by reactive Network Intrusion Detection Systems (NIDS). These systems classify malicious activity only after a connection terminates, leaving critical infrastructure vulnerable to high-rate volumetric floods, lateral movement, and data exfiltration.

**SentinelAI** is an enterprise-grade, offline-capable predictive cybersecurity intelligence platform. By combining sub-millisecond static flow classification with **Recurrent Neural World Models** that learn network state transition dynamics, SentinelAI forecasts upcoming attack volume and threat probabilities **30 seconds into the future**, giving defenders actionable lead time to throttle ingress bandwidth and deploy firewall access control lists (ACLs) before edge socket exhaustion occurs.

---

## 2. Project Objectives

1. **Shift from Reactive to Prospective Cyber Defense**: Predict future network state transitions before malicious attack waves penetrate edge infrastructure.
2. **Sub-Millisecond Point-in-Time Flow Triage**: Deliver 99.80% accurate static flow classification with near-zero false positive rates (0.15% FPR) to eliminate SOC alert fatigue.
3. **Macro-State Physical Telemetry Modeling**: Track physical precursor metrics—such as **Shannon Destination Port Entropy** ($\mathcal{H}_t^{\text{port}}$) and TCP SYN-to-ACK ratios ($\rho_t^{\text{SYN}}$)—across 30-second discrete windows.
4. **Authentic Chronological Validation**: Evaluate performance on 512,212 genuine continuous flow records from UNB CIC-IDS2017 with un-shuffled timestamps (**Category A: Authentic Chronological Traffic**).
5. **Production-Ready Enterprise SOC Experience**: Provide an 8-console Obsidian Dark command center interface (`#0A0D14` canvas, `#111625` card surfaces) built in React 18, TypeScript, and Vite.

---

## 3. Key Features

- **Dual-Tier Predictive Intelligence Engine**:
  - **Tier 1 (Point-in-Time Classifier)**: Regularized XGBoost tree ensemble evaluating 69 sanitized features in **0.08 ms per flow**.
  - **Tier 2 (Temporal World Model)**: PyTorch LSTM and GRU networks processing 15-dimensional macro-state vectors with lookback $H=10$ (300 seconds) for **+30s prospective forecasting**.
- **Shannon Port Entropy & Kinematic Velocity**: Mathematical formulation capturing port scanning dispersion ($\mathcal{H} > 2.0$) before volumetric floods materialize.
- **Obsidian SOC Command Center (8 Purpose-Built Modules)**:
  1. *Executive Overview*: Real-time network health posture, 6-stage telemetry stepper, and volumetric activity charts.
  2. *Network Monitor*: Live 5-tuple socket monitoring (IP/Port/Protocol), byte velocities, and deep flow inspection drawer.
  3. *Threat Triage*: Incident feed with confidence scores, MITRE ATT&CK mappings, and single-click host quarantine controls.
  4. *Attack Analysis & Taxonomy*: Distribution breakdowns, signature behaviors, and automated response playbooks.
  5. *Temporal Forecast Center*: Signature World Model projection chart with `T=NOW` horizon marker and interactive attack simulators.
  6. *Alert Management Center*: Dual-stream triage separating point-in-time detections from +30s prospective warnings.
  7. *Model Performance Lab*: Side-by-side benchmark comparisons, confusion matrices, and metrics glossary.
  8. *Predictive Inference Lab*: Multipart CSV batch scoring dropzone and single-flow parameter tester.
- **Zero-Leakage Temporal Validation**: Strictly chronological train/val/test partitions (trained on PortScan reconnaissance $\to$ tested on unseen subsequent DDoS assault).
- **100% Automated Test Coverage**: 30 passing unit and integration tests verifying API contracts, preprocessing invariants, schema validations, and PyTorch training loops.

---

## 4. Technologies & Tools Used

| Layer | Technologies |
| :--- | :--- |
| **Backend & REST API** | Python 3.12, FastAPI 0.115+, Uvicorn, Pydantic v2, Joblib |
| **Deep Learning & ML** | PyTorch 2.10 (CPU Optimized), Scikit-Learn 1.5, XGBoost 3.4, NumPy 2.3, Pandas 2.2 |
| **Frontend Command Center** | React 18, TypeScript 5.3, Vite 5.4, Tailwind CSS 3.4, Recharts, Lucide React |
| **Testing & Quality** | Pytest 9.1, AnyIO, TypeScript Strict Mode (`tsc --noEmit`), PostCSS |
| **Document Generation** | Python-PPTX, ReportLab 5.1, Python-Docx |

---

## 5. System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│              PRESENTATION TIER: REACT 18 + TYPESCRIPT SOC               │
│  Overview  │  Network Monitor  │  Threat Triage  │  Attack Analysis     │
│  Forecast Center  │  Alert Management  │  Model Lab  │  Prediction Lab  │
│      Obsidian Dark Theme (#0A0D14)  │  Recharts  │  Lucide Icons       │
└────────────────────────────────────▲────────────────────────────────────┘
                                     │ HTTP REST JSON / WebSocket (Port 8000)
┌────────────────────────────────────▼────────────────────────────────────┐
│                    APPLICATION TIER: FASTAPI REST SERVICE               │
│  Routers: /api/health  │  /api/models  │  /api/predict  │  /api/forecast│
│  Lifespan Model Loading  │  Pydantic v2 Validation  │  CORS Allowlist   │
└──────────────────┬───────────────────────────────────────┬──────────────┘
                   │                                       │
┌──────────────────▼──────────────────┐ ┌──────────────────▼──────────────┐
│  TIER 1: STATIC FLOW CLASSIFIER     │ │ TIER 2: TEMPORAL WORLD MODEL    │
│  • 69 Sanitized Features            │ │ • 15-Dim Macro-State Vectors    │
│  • Leak-Free Robust Scaler          │ │ • Lookback H=10 (300s History)  │
│  • XGBoost Champion (99.80% Acc)    │ │ • PyTorch LSTM / GRU Networks   │
│  • Latency: 0.08 ms per flow        │ │ • Lead Time: +30s Prospective   │
└─────────────────────────────────────┘ └─────────────────────────────────┘
```

---

## 6. Empirical Benchmark Results

### Tier 1: Static Flow Classification Benchmark (22,584 Held-Out Flows)

| Model Architecture | Accuracy | Precision | Recall | F1-Score | False Alarm Rate (FPR) | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 75.45% | 43.15% | 52.75% | 0.4747 | 18.50% | 0.7426 |
| Random Forest | 99.67% | 99.58% | 98.84% | 0.9921 | 0.11% | 0.9998 |
| **XGBoost (Champion)** | **99.80%** | **99.45%** | **99.60%** | **0.9953** | **0.15%** | **0.9999** |

*Confusion Matrix (N = 22,584)*: True Negatives: **17,809**, False Positives: **26** (0.15% FPR), False Negatives: **19**, True Positives: **4,730**.

### Tier 2: Temporal Forecasting Benchmark (70 Authentic Held-Out Windows)

| Model Architecture | Lead Time | Volume MAE | Volume RMSE | Threat Precision | Threat Recall | Threat F1 | PR-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Persistence Baseline** | 30s | 895.64 | 1578.81 | 0.8000 | 0.9524 | 0.8696 | 0.9653 |
| **Moving Average ($m=3$)** | 30s | 1381.19 | 2128.80 | 0.5882 | 0.4762 | 0.5263 | 0.5755 |
| **Classical ML (Ridge+LogReg)** | 30s | 18535.07 | 32054.79 | 0.4545 | 0.2381 | 0.3125 | 0.4341 |
| **GRU World Model** | 30s | 1829.66 | 3430.88 | — | — | — | **0.8850** |
| **LSTM World Model** | 30s | 1829.82 | 3431.07 | — | — | — | **0.8863** |

---

## 7. Forensic Dataset Provenance (Category A)

- **Official Source**: Canadian Institute for Cybersecurity / University of New Brunswick (UNB) CIC-IDS2017 `GeneratedLabelledFlows`
- **File**: `data/raw/authentic_flows.csv`
- **SHA-256**: `86f2e83d6ea2e44912c6f1b58e99883ce77b9f4acb5b2941b89d8f568a2edff1`
- **Total Record Count**: **512,212 authentic flows** (225,255 Benign, 158,930 PortScan, 128,027 DDoS)
- **Time Span**: Friday, July 7, 2017, 13:00:00 UTC to 17:02:00 UTC (continuous 4-hour chronological progression).

---

## 8. Installation & Setup Instructions

### Prerequisites
- Python 3.12+
- Node.js 18+ and npm
- Git

### 1. Clone Repository & Environment Setup
```bash
git clone https://github.com/Barun5278/NETWORK_SENTINAL_AI.git
cd NETWORK_SENTINAL_AI

# Python Virtual Environment
python -m venv .venv

# On Windows PowerShell:
.venv\Scripts\Activate.ps1
# On Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

### 3. Run Automated Tests
```bash
pytest tests/ -v
```
*(All 30 unit tests pass deterministically in under 10 seconds)*.

### 4. Build Frontend Production Bundle
```bash
cd frontend
npm run build
cd ..
```

---

## 9. Execution Commands

### Start the FastAPI Backend Service
```powershell
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- Interactive Swagger API Documentation: `http://127.0.0.1:8000/docs`
- Health Endpoint: `http://127.0.0.1:8000/api/health`
- Forecast Benchmark API: `http://127.0.0.1:8000/api/forecast/benchmark`

### Start the React SOC Command Center
```powershell
cd frontend
npm run dev
```
- Open browser at `http://localhost:5173`

---

## 10. Model Evaluation Plots & Visualizations

| Plot Asset | Description |
| :--- | :--- |
| ![Model Comparison](models/plots/model_comparison.png) | Comparative ROC-AUC, Accuracy, Precision, Recall, and F1 across Static Classifiers |
| ![XGBoost Confusion Matrix](models/plots/confusion_matrix_xgboost.png) | XGBoost Production Champion Confusion Matrix (0.15% False Positive Rate) |
| ![Random Forest Confusion Matrix](models/plots/confusion_matrix_randomforest.png) | Random Forest Confusion Matrix Benchmark |
| ![Logistic Regression Confusion Matrix](models/plots/confusion_matrix_logisticregression.png) | Linear Baseline Confusion Matrix |

---

## 11. Deliverables Included in Repository

- **Master Presentation Deck**: [`SentinelAI_Presentation_INT395.pptx`](SentinelAI_Presentation_INT395.pptx) (12 widescreen 16:9 slides).
- **Publication-Grade IEEE Project Report**: [`SentinelAI_Project_Report_INT395.pdf`](SentinelAI_Project_Report_INT395.pdf) (5-page two-column formatted report).
- **Editable Project Report Document**: [`SentinelAI_Project_Report_INT395.docx`](SentinelAI_Project_Report_INT395.docx) (Editable Word document with custom tables and headers).
- **IEEE Research Paper Markdown**: [`docs/SENTINELAI_IEEE_RESEARCH_PAPER.md`](docs/SENTINELAI_IEEE_RESEARCH_PAPER.md).

---

## 12. Future Improvements

1. **Wire-Speed eBPF / XDP Ingestion**: Integrate Linux kernel eBPF bytecode to parse raw packet streams at 10 Gbps line rates.
2. **Multi-Horizon Autoregressive Rollouts**: Extend recurrent early warning horizons from 30 seconds to 5 minutes ($K \in \{2, 4, 8, 10\}$).
3. **Automated SOAR Orchestration**: Implement push-button firewall ACL pushing via Palo Alto, Fortinet, and Cisco ASA API webhooks.
4. **Hardware Acceleration**: Compile recurrent PyTorch sequence models to TensorRT and ONNX runtimes for edge deployment.

---

## 13. Author & Academic Information

- **Author**: **Barun Chauhan**
- **Registration Number**: `12404021`
- **Department**: Department of Computer Science and Engineering
- **Institution**: Lovely Professional University, Phagwara, Punjab, India
- **Course**: INT395 Capstone Project
- **SIH Problem Statement**: `SIH26153` (AI-Based Network Attack Forecasting from Network Traffic Data)
