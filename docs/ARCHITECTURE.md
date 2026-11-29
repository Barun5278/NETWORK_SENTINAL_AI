# SentinelAI: System Architecture & Technical Design

## 1. Architectural Philosophy
SentinelAI is designed as an **offline-first, lightweight, modular cybersecurity intelligence platform** capable of running on standard academic hardware (16 GB RAM, integrated graphics).

Unlike static Network Intrusion Detection Systems (NIDS) that inspect isolated network flows in isolation, SentinelAI models the **temporal state transition dynamics** of a network, enabling predictive forecasting of multi-stage cyber attacks before compromise occurs.

```
+-------------------------------------------------------------------------------+
|                             DATA INGESTION LAYER                              |
|   PCAP / Flow CSVs  -->  Sanitization & Cleaning  -->  Feature Extraction     |
+---------------------------------------+---------------------------------------+
                                        |
                    +-------------------+-------------------+
                    |                                       |
                    v                                       v
+---------------------------------------+   +-----------------------------------+
|       FLOW-LEVEL STATIC ML            |   |     TEMPORAL NETWORK-STATE        |
|  (Logistic Regression, RF, XGBoost)   |   |   (Sliding Window Aggregator)     |
|   - Point-in-time classification      |   |   - State Vector S_t at window t  |
|   - Fast, individual flow triage      |   +-----------------+-----------------+
+-------------------+-------------------+                     |
                    |                                         v
                    |                       +-----------------------------------+
                    |                       |      TEMPORAL SEQUENCE MODEL      |
                    |                       |             (LSTM / GRU)          |
                    |                       |   - Learns S_{t-W} ... S_t        |
                    |                       |   - Forecasts S_{t+K}             |
                    |                       +-----------------+-----------------+
                    |                                         |
                    +-------------------+---------------------+
                                        |
                                        v
+-------------------------------------------------------------------------------+
|                       DECISION & INTELLIGENCE ENGINE                          |
|   - Infiltration Probability Calculator                                       |
|   - Attack Stage Mapping (MITRE ATT&CK Matrix)                                 |
|   - Feature Attribution / Explainability (SHAP & Temporal Saliency)           |
|   - Composite Cyber Risk Scoring (0-100)                                      |
+---------------------------------------+---------------------------------------+
                                        |
                                        v
+-------------------------------------------------------------------------------+
|                             FASTAPI BACKEND SERVICE                           |
|   REST APIs / Telemetry Streaming / Simulation Replay Engine                  |
+---------------------------------------+---------------------------------------+
                                        |
                                        v
+-------------------------------------------------------------------------------+
|                       REACT SOC ANALYST DASHBOARD                             |
|   Real-time Telemetry / K-Step Forecast Horizon / Explainability Visualizer   |
+-------------------------------------------------------------------------------+
```

---

## 2. Network-State Formalism (World Model)
A traditional NIDS receives a flow $x_i \in \mathbb{R}^D$ and outputs label $y_i$. This discards temporal context, sequence burstiness, and reconnaissance-to-exploit progression.

In SentinelAI:
1. **Time-Window Observation ($S_t$)**:
   Given a time window $[t - \Delta t, t)$, we aggregate flows into a state vector $S_t$:
   $$S_t = [\Phi_{\text{volume}}, \Phi_{\text{protocol}}, \Phi_{\text{entropy}}, \Phi_{\text{behavioral}}]$$
   - $\Phi_{\text{volume}}$: Flow rate, byte rate, packet rate, forward/backward ratio.
   - $\Phi_{\text{protocol}}$: Distribution of destination ports (HTTP, SSH, DNS, uncommon ports).
   - $\Phi_{\text{entropy}}$: IP/port distribution entropy (signals horizontal/vertical scanning).
   - $\Phi_{\text{behavioral}}$: Mean flow duration, TCP flag distribution (SYN/ACK/FIN ratios), packet size variance.

2. **Temporal Window ($X_t$)**:
   A historical trajectory of $W$ time windows forms the sequence:
   $$X_t = (S_{t - W + 1}, S_{t - W + 2}, \dots, S_t) \in \mathbb{R}^{W \times D_s}$$

3. **Future State Forecasting**:
   The temporal model $f_\theta$ forecasts the network state $K$ steps into the future:
   $$\hat{S}_{t+K} = f_\theta(X_t)$$
   Simultaneously, the threat classification head predicts the probability distribution over threat stages:
   $$P(\text{Threat}_{t+K} = c \mid X_t) = \text{softmax}(g_\phi(h_t))$$

---

## 3. Directory Layout & Module Responsibilities

```
SentinelAI/
├── PROJECT_CONTEXT.md          # Single source of truth for all project context
├── README.md                   # Repository overview, setup, and run instructions
├── .gitignore                  # Git ignore rules for ML, Python, Node, data
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development, testing, and linting dependencies
├── docs/
│   ├── PROJECT_PLAN.md         # Comprehensive 12-milestone execution plan
│   ├── ARCHITECTURE.md         # Detailed architectural specification
│   └── DATASET_AUDIT.md        # Empirical data audit of CIC-IDS2017 & temporal feasibility
├── data/
│   ├── raw/                    # Read-only raw datasets (e.g., CIC-IDS2017)
│   ├── processed/              # Normalized, leak-free train/val/test splits & sequences
│   └── README.md               # Data setup and placement guidelines
├── ml/
│   ├── preprocessing/          # Data sanitization, NaN/Inf handling, encoding normalization
│   ├── features/               # Feature selection, scaling, state aggregation functions
│   ├── classification/         # Static ML baseline models (LogReg, RF, XGBoost)
│   ├── temporal/               # PyTorch LSTM/GRU sequence architectures & training
│   ├── forecasting/            # K-step inference engine & trajectory projection
│   ├── explainability/         # SHAP feature importance & temporal attribution
│   └── evaluation/             # Metrics, confusion matrices, comparative benchmarks
├── backend/
│   └── app/
│       ├── api/                # FastAPI router endpoints (telemetry, forecast, alerts)
│       ├── schemas/            # Pydantic request/response models
│       ├── services/           # Model loading, inference runner, simulation playback
│       └── core/               # Configuration, security, logging
└── frontend/                   # React + TypeScript + Vite + Tailwind SOC Dashboard
```

---

## 4. Hardware & Resource Budget
- **Memory (RAM)**: Capped at $\le 4\text{ GB}$ resident during inference. Chunked processing during training to operate cleanly on a standard 16 GB laptop.
- **Compute**: PyTorch CPU-optimized tensor operations (optional CUDA acceleration if available, but fully operational on CPU).
- **Storage**: Processed cache files stored in compact Parquet/Numpy binary formats.
- **Zero Cloud Footprint**: 100% offline-executable without external API calls or telemetry leaks.\n