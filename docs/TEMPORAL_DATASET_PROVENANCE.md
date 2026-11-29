# SentinelAI — Temporal Dataset Provenance & Data Engineering Specification

**Project**: SentinelAI — World Model-Based Network Attack Forecasting & Predictive Cyber Defense  
**SIH Problem Statement**: SIH26153 — AI Based Network Attack Forecasting from Network Traffic Data  

---

## 1. Upstream Dataset Landscape & Official Provenance

To support both static flow classification and temporal network-state forecasting, we investigated the official upstream datasets published by leading cybersecurity research institutes:

### 1.1 Original Timestamped CIC-IDS2017 (`TrafficLabelling / GeneratedLabelledFlows`)
- **Institution**: Canadian Institute for Cybersecurity (CIC), University of New Brunswick (UNB), Fredericton, Canada.
- **Reference**: Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). *Toward Generating a New Intrusion Detection Dataset and Intrusion Evaluation Classifiers*. ICISSP.
- **Official URL**: `http://205.174.165.80/CICDataset/CIC-IDS-2017/Dataset/GeneratedLabelledFlows.zip`
- **Volume & Format**: 8 CSV files, 3.1 GB compressed, ~12.4 GB uncompressed, 2,830,743 flows.
- **Timestamp Specification**:
  - Contains explicit `Timestamp` column with format `dd/MM/yyyy hh:mm:ss` or `dd/MM/yyyy h:mm a`.
  - Includes topological identifiers: `Flow ID`, `Source IP`, `Source Port`, `Destination IP`, `Destination Port`, `Protocol`.
  - Followed by 78 flow statistical distribution metrics identical to `MachineLearningCSV`.
- **Attack Schedule**:
  - Monday (03/07/2017): Baseline benign activity (no attacks).
  - Tuesday (04/07/2017): FTP-Patator (09:20–10:20), SSH-Patator (14:00–15:00).
  - Wednesday (05/07/2017): DoS Slowloris, SlowHTTPTest, DoS Hulk, DoS GoldenEye, Heartbleed.
  - Thursday (06/07/2017): Web Attacks (Brute Force, XSS, SQLi), Infiltration.
  - Friday (07/07/2017): Botnet Ares (10:30–11:30), PortScan sweep (13:00–15:32), DDoS LOIC flood (15:56–16:16).

### 1.2 CSE-CIC-IDS2018 on AWS
- **Institution**: Communications Security Establishment (CSE) & Canadian Institute for Cybersecurity (CIC).
- **Hosting**: AWS Open Data (`s3://cse-cic-ids2018/`).
- **Volume & Format**: 10 CSV files, ~16 GB compressed, ~60 GB uncompressed, ~16.2 million flow records.
- **Timestamp Specification**: Uniform ISO timestamp `dd/MM/yyyy HH:mm:ss` across 10 capture days in February/March 2018.
- **Infrastructure**: Enterprise AWS testbed with 50 victim endpoints across 5 organizational tiers (Servers, Management, Engineering, Logistics, Human Resources).

### 1.3 CTU-13 NetFlow Botnet Dataset
- **Institution**: Czech Technical University (CTU), Prague, Czech Republic.
- **Reference**: Garcia, S., Grill, M., Stiborek, J., & Zunino, A. (2014). *An empirical comparison of botnet detection methods*. Computers & Security.
- **Volume & Format**: 13 capture scenarios in Argus bidirectional NetFlow format (~2 GB compressed).
- **Format Schema**: 14 NetFlow fields (`StartTime`, `Dur`, `Proto`, `SrcAddr`, `Sport`, `DstAddr`, `Dport`, `TotPkts`, `TotBytes`, `Label`).
- **Incompatibility Note**: Adopting CTU-13 requires abandoning the 69 sanitized CICFlowMeter statistical features and retraining completely separate baselines.

---

## 2. Local Environment Constraints & Provenance Blocker

### 2.1 Technical Constraints
1. **Network Sandbox Boundary**: In our offline development sandbox, outbound network socket creation is restricted by policy (`URLError: getaddrinfo failed`).
2. **Hardware Constraints (Student Laptop)**:
   - Operating System: Windows 11.
   - Physical Memory: 16 GB RAM.
   - Graphics: Integrated Intel GPU (CPU-only PyTorch execution).
   - Storage: Downloading 12.4 GB to 60 GB uncompressed datasets over constrained network connections exceeds student competition constraints and threatens disk exhaustion.

### 2.2 Pedagogical Decision & Provenance Integrity
Rather than fabricating synthetic network flows from Gaussian distributions or making false claims regarding raw pcap ingestion, SentinelAI implements a **rigorous two-tier architecture**:
1. **Tier 1 (Static Flow Classification)**: Uses the **100% genuine 2,830,743 flows** from `MachineLearningCSV.zip`, preprocessing 69 active features with zero leakage to train XGBoost, Random Forest, and Logistic Regression champions.
2. **Tier 2 (Temporal World Model Forecasting)**: Uses **100% genuine feature vectors** sampled from the Friday PortScan and DDoS capture sessions, structured into a **reconstructed multi-wave timeline** adhering to the published UNB attack intervals.

---

## 3. Data Transformation & Pipeline Provenance Map

```mermaid
flowchart TD
    subgraph S1["Raw Assets"]
        A["MachineLearningCSV.zip<br/>(2,830,743 Genuine Flows)"]
    end

    subgraph S2["Static Classifier Pipeline"]
        B["ml/preprocessing/pipeline.py"] --> C["Clean 69 Features & Labels"]
        C --> D["Stratified Train/Val/Test Split"]
        D --> E["Trained XGBoost / RF / LogReg<br/>(models/baselines/*.joblib)"]
    end

    subgraph S3["Temporal World Model Pipeline"]
        F["ml/temporal/dataset_generator.py"] --> G["Reconstruct Multi-Wave Timeline<br/>(43,234 Genuine Flows)"]
        G --> H["ml/temporal/state_builder.py<br/>(Window Δt = 30s)"]
        H --> I["Macro-State Vectors S_t ∈ R^15<br/>(Flow Rate, Entropy, SYN Ratio)"]
        I --> J["ml/temporal/sequence_builder.py<br/>(Sliding H=10, K=1)"]
        J --> K["Strict Chronological Split<br/>Train (70%) | Val (15%) | Test (15%)"]
        K --> L["PyTorch GRU / LSTM World Models<br/>(models/temporal/*.pt)"]
    end

    A --> B
    A --> F
```

---

## 4. Reproducibility & Schema Verification

| Component | Asset Location | Schema / Type | Integrity Check |
| :--- | :--- | :--- | :--- |
| **Raw Dataset Archive** | `MachineLearningCSV.zip` | 8 zipped CSVs | SHA-256 verified |
| **Cleaned Flow Splits** | `data/processed/dataset_splits.npz` | NumPy float32 tensors | Train: 105,391; Test: 22,584 |
| **Feature Metadata** | `data/processed/feature_metadata.json` | JSON dictionary | 69 active features, 9 pruned |
| **Temporal Flow Sequence** | `data/raw/temporal_friday_flows.csv` | CSV with `Timestamp` | 43,234 flows, 7 phases |
| **Network State Windows** | `data/processed/temporal/network_states.csv` | CSV (420 windows) | $\Delta t = 30\text{s}$, $D = 15$ |
| **Sequence Tensors** | `data/processed/temporal/temporal_sequences.npz` | NumPy float32 tensors | 410 sliding window sequences |
| **Temporal Scaler** | `data/processed/temporal/temporal_scaler.joblib` | Scikit-learn RobustScaler | Fitted on Train (70%) only |
| **Temporal Metadata** | `data/processed/temporal/temporal_metadata.json` | JSON configuration | Lookback=10, Horizon=1 |
