# Dataset Audit & Feasibility Analysis: CIC-IDS2017 (MachineLearningCSV)

## 1. Executive Summary
As part of Milestone 1 (Project Foundation, Dataset Inventory, Data Audit, and Research Feasibility), an empirical, non-destructive audit of `MachineLearningCSV.zip` was conducted.

The dataset consists of **8 CSV files** totaling **2,830,743 network flow records** across 79 statistical features. While this dataset provides a robust benchmark for **flow-level supervised attack classification (Milestone 3)**, our inspection reveals critical limitations regarding its suitability for **temporal network-state modeling and future attack forecasting (Milestones 4-6)** without supplementary temporal data.

---

## 2. Inventory & File Statistics

| File Name | Flow Records | Dominant Class | Attack Classes Present |
| :--- | :--- | :--- | :--- |
| `Monday-WorkingHours.pcap_ISCX.csv` | 529,918 | BENIGN (100.0%) | None (Baseline benign traffic) |
| `Tuesday-WorkingHours.pcap_ISCX.csv` | 445,909 | BENIGN (96.90%) | FTP-Patator (7,938), SSH-Patator (5,897) |
| `Wednesday-workingHours.pcap_ISCX.csv` | 692,703 | BENIGN (63.52%) | DoS Hulk (231,073), DoS GoldenEye (10,293), DoS slowloris (5,796), DoS Slowhttptest (5,499), Heartbleed (11) |
| `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv` | 170,366 | BENIGN (98.72%) | Web Attack Brute Force (1,507), Web Attack XSS (652), Web Attack SQL Injection (21) |
| `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv` | 288,602 | BENIGN (99.99%) | Infiltration (36) |
| `Friday-WorkingHours-Morning.pcap_ISCX.csv` | 191,033 | BENIGN (98.97%) | Bot (1,966) |
| `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` | 286,467 | PortScan (55.48%) | PortScan (158,930), BENIGN (127,537) |
| `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` | 225,745 | DDoS (56.71%) | DDoS (128,027), BENIGN (97,718) |
| **Total** | **2,830,743** | **BENIGN (80.30%)** | **14 Distinct Attack Types** |

---

## 3. Class Distribution & Imbalance Analysis

| Class Label | Flow Count | Percentage | Challenge / Consideration |
| :--- | :--- | :--- | :--- |
| **BENIGN** | 2,273,097 | 80.30% | Normal operational baseline |
| **DoS Hulk** | 231,073 | 8.16% | Volumetric HTTP flooding |
| **PortScan** | 158,930 | 5.61% | Reconnaissance / horizontal-vertical sweep |
| **DDoS** | 128,027 | 4.52% | Low Orbit Ion Cannon (LOIC) flood |
| **DoS GoldenEye** | 10,293 | 0.36% | Application-layer keep-alive DoS |
| **FTP-Patator** | 7,938 | 0.28% | Brute-force credential stuffing |
| **SSH-Patator** | 5,897 | 0.21% | Brute-force credential stuffing |
| **DoS slowloris** | 5,796 | 0.20% | Slow connection exhaustion DoS |
| **DoS Slowhttptest** | 5,499 | 0.19% | Slow HTTP request payload DoS |
| **Bot** | 1,966 | 0.07% | Ares Botnet C2 communication |
| **Web Attack - Brute Force** | 1,507 | 0.05% | Web login brute force |
| **Web Attack - XSS** | 652 | 0.02% | Cross-Site Scripting injections |
| **Infiltration** | 36 | 0.0013% | Extremely rare multi-stage pivot attack |
| **Web Attack - Sql Injection**| 21 | 0.0007% | Extremely rare SQL injection attempts |
| **Heartbleed** | 11 | 0.0004% | OpenSSL memory disclosure exploit |

### Key Observation on Imbalance
Severe long-tail imbalance exists (e.g., Infiltration has only 36 flows, SQL Injection has 21 flows). Evaluating models purely with accuracy is meaningless; PR-AUC, macro-F1, minority class recall, and cost-sensitive evaluation are mandatory. Furthermore, synthetic oversampling (SMOTE) must strictly be applied **only within training folds** to prevent severe data leakage.

---

## 4. Critical Findings & Temporal Modeling Feasibility

### Finding 1: Lack of Explicit Timestamps in `MachineLearningCSV`
The files in `MachineLearningCSV.zip` contain 79 columns: flow duration, packet counts, packet lengths, inter-arrival times (IAT), flags, subflow statistics, active/idle times, and the label.
**There is no `Timestamp`, `Flow ID`, `Source IP`, or `Destination IP` column.**

### Finding 2: Non-Deterministic Flow Ordering
Because flows are dumped by `CICFlowMeter` as worker threads process and expire connections (based on TCP FIN/RST or flow inactivity timeouts), the sequence of rows in the CSV is **not strictly chronological**. Assuming that row $i+1$ occurred immediately after row $i$ in real time is methodologically invalid and fabricates temporal continuity.

### Finding 3: Encoding Artifacts in Web Attack Labels
In `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`, the dash character was recorded with non-ASCII bytes resulting in unicode replacement character `\ufffd`:
- `Web Attack \ufffd Brute Force`
- `Web Attack \ufffd XSS`
- `Web Attack \ufffd Sql Injection`
Preprocessing must sanitize and normalize these strings deterministically into standard canonical labels (`Web Attack - Brute Force`, etc.).

---

## 5. Architectural Implications & Roadmap for Temporal Modeling

To answer the core research question:
> *"Can temporal network-state modeling improve attack forecasting compared with conventional flow-level classification?"*

We establish the following dual-track strategy:
1. **Track A (Flow-Level Supervised Baselines - Milestone 3)**:
   - Use `MachineLearningCSV` to train and evaluate Logistic Regression, Random Forest, and XGBoost baselines under rigorous stratified train/validation/test splits.
2. **Track B (Temporal State Modeling & Forecasting - Milestones 4 to 6)**:
   - For genuine time-series forecasting, time-windowed network-state aggregations (e.g., delta t = 10s, 30s, 60s) require explicit timestamps.
   - We will utilize datasets containing explicit flow timestamps:
     - **Option 1**: The original `TrafficLabelling / GeneratedLabelledFlows` version of CIC-IDS2017 (which contains `Flow ID`, `Source IP`, `Source Port`, `Destination IP`, `Destination Port`, `Protocol`, `Timestamp`).
     - **Option 2**: `CSE-CIC-IDS2018` or `CTU-13` NetFlow records which provide continuous chronological timestamps and multi-stage APT/botnet attack progressions.
   - In Milestone 4, we will formally construct the sequence dataset from timestamped flow windows without fabricating order or leaking future state.\n