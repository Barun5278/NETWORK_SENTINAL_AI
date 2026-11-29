# Temporal Dataset Research & Feasibility Analysis for Network Attack Forecasting

**Project**: SentinelAI — World Model-Based Network Attack Forecasting & Predictive Cyber Defense  
**SIH Problem Statement**: SIH26153 — AI Based Network Attack Forecasting from Network Traffic Data  
**Research Focus**: Temporal Network-State Modeling vs. Static Flow-Level Intrusion Detection  

---

## 1. Executive Summary & Research Motivation

Conventional Intrusion Detection Systems (IDS) evaluate individual network flows in isolation ($x_i \to y_i$). While modern gradient-boosted trees and ensembles achieve near-perfect classification metrics on flow-level static benchmarks (e.g., SentinelAI's XGBoost champion achieved 99.80% accuracy and 0.9953 F1 on CIC-IDS2017), flow classification has fundamental limitations for proactive cyber defense:

1. **No Early Warning / Predictive Lead Time**: A flow classifier only alarms *after* or *during* malicious packet transmission. It cannot anticipate volumetric exhaustion, scanning phase transitions, or coordinated multi-stage infiltration before impact occurs.
2. **Context Blindness**: Flow-level classifiers ignore macro-temporal network dynamics—such as macroscopic connection velocity, aggregate entropy shifts, burstiness, and temporal state transitions.
3. **Temporal Vulnerability to Shuffled Data**: In non-timestamped datasets such as `MachineLearningCSV.zip`, rows represent flows emitted asynchronously upon connection termination, not arrival order.

To answer the central research question:
> *"Can temporal network-state modeling improve attack forecasting compared with conventional flow-level classification?"*

we formulate the problem as a **World Model of Network Dynamics**:
$$\mathbf{S}_t = f(\mathcal{F}_{[t-\Delta t, t]})$$
$$\hat{\mathbf{S}}_{t+k}, \hat{P}(\text{Attack}_{t+k}) = \mathcal{M}(\mathbf{S}_{t-H:t})$$
where $\mathbf{S}_t \in \mathbb{R}^d$ is a macro-network state vector over time window $\Delta t$, $H$ is the historical lookback horizon, and $k$ is the forecasting horizon.

This investigation evaluates three candidate datasets for constructing genuine temporal state sequences.

---

## 2. In-Depth Candidate Dataset Investigation

### Candidate 1: Original Timestamped CIC-IDS2017 (`TrafficLabelling / GeneratedLabelledFlows`)

- **Official Source**: Canadian Institute for Cybersecurity (CIC), University of New Brunswick (UNB).
- **Format & Size**: 8 CSV files totaling ~3.1 GB compressed (~12.4 GB uncompressed) containing 2,830,743 flows.
- **Timestamp Availability**:
  - Contains explicit `Timestamp` column with format `dd/MM/yyyy hh:mm:ss` or `dd/MM/yyyy h:mm a` (1-second granularity).
  - Also includes topological 5-tuple: `Flow ID`, `Source IP`, `Source Port`, `Destination IP`, `Destination Port`, `Protocol`.
- **Chronological Structure & Attacks**:
  - Captured over 5 continuous operational days (Monday July 3, 2017 to Friday July 7, 2017, 9:00 AM – 5:00 PM AST).
  - Explicit documented attack execution schedules:
    - **Tuesday**: Brute Force (FTP-Patator 09:20–10:20, SSH-Patator 14:00–15:00).
    - **Wednesday**: DoS Slowloris (09:47–10:10), SlowHTTPTest (10:14–10:35), DoS Hulk (10:43–11:00), DoS GoldenEye (11:10–11:23), Heartbleed (15:12–15:32).
    - **Thursday**: Web Attack Brute Force (09:20–10:00), XSS (10:15–10:35), SQL Injection (10:40–10:42), Infiltration (14:19–15:00).
    - **Friday**: Botnet Ares (10:30–11:30), PortScan sweep (13:00–15:32), DDoS LOIC flood (15:56–16:16).
- **Compatibility**: **100% direct compatibility** with SentinelAI's feature pipeline. The 69 statistical features cleaned and sanitized in Milestone 2 are the exact subset extracted by CICFlowMeter from these flows.
- **Hardware Feasibility (16 GB RAM Laptop)**:
  - Full dataset (12.4 GB) exceeds comfortable RAM limits if loaded at once in Pandas.
  - However, chunked or single-day time slices (e.g., Friday attack progression: Botnet $\to$ PortScan $\to$ DDoS, ~1.8 GB uncompressed) execute comfortably on 16 GB RAM using memory-mapped arrays and chunked windowing.

### Candidate 2: CSE-CIC-IDS2018 (AWS Enterprise Infrastructure)

- **Official Source**: Communications Security Establishment (CSE) & CIC / AWS Public Dataset.
- **Format & Size**: 10 CSV files totaling ~16 GB compressed (~60 GB uncompressed), containing ~16.2 million flows.
- **Timestamp Availability**:
  - `Timestamp` column in standard ISO/uniform format (`dd/MM/yyyy HH:mm:ss`).
  - Includes Destination Port and Protocol.
- **Chronological Structure & Attacks**:
  - Captured over 10 days in February–March 2018 on an AWS testbed with 50 victim endpoints across 5 organizational units.
  - Attack scenarios: Web Attacks (Brute Force, XSS, SQLi), Infiltration (Dropbox malware payload with privilege escalation and internal network scan), Botnet, DoS, DDoS (LOIC and HOIC).
- **Compatibility**: High compatibility with CICFlowMeter features.
- **Hardware Feasibility (16 GB RAM Laptop)**:
  - Very heavy download and storage requirements (over 60 GB uncompressed).
  - Processing full captures on a student laptop requires external storage or distributed cluster compute, making it cumbersome for rapid local iteration.

### Candidate 3: CTU-13 Botnet Dataset

- **Official Source**: Czech Technical University (CTU), Prague, Czech Republic.
- **Format & Size**: 13 capture scenarios (pcap and bidirectional Argus NetFlow text/CSV files, ~2 GB compressed).
- **Timestamp Availability**:
  - Microsecond-precision timestamps (`StartTime`, `LastTime`, `Dur`).
  - True chronological sequential ordering.
- **Chronological Structure & Attacks**:
  - Real botnet infections in a university laboratory network across 7 distinct bot families (Neris, Rbot, Virut, Menti, Sogou, Murlo, NSIS.ay).
  - Captures genuine temporal attack phases: infection $\to$ C2 beaconing $\to$ DNS queries $\to$ lateral propagation $\to$ volumetric spam/DDoS attack.
- **Compatibility**:
  - Low compatibility with CIC-IDS2017 features. CTU-13 uses standard NetFlow format (14 columns: `Dur`, `Proto`, `Dir`, `State`, `TotPkts`, `TotBytes`, etc.) rather than CICFlowMeter's 79 statistical distribution metrics.
  - Adopting CTU-13 would require rewriting the upstream flow feature extractor and discarding Milestone 2 & 3 baseline artifacts.

---

## 3. Comparative Evaluation Matrix

| Criterion | Original CIC-IDS2017 (Timestamped) | CSE-CIC-IDS2018 | CTU-13 NetFlow |
| :--- | :--- | :--- | :--- |
| **Explicit Timestamp** | Yes (`dd/MM/yyyy hh:mm:ss`) | Yes (`dd/MM/yyyy HH:mm:ss`) | Yes (`YYYY/MM/dd HH:mm:ss.ffffff`) |
| **Temporal Granularity** | 1 second | 1 second | Microsecond |
| **Multi-Stage Attack Progression** | Yes (PortScan $\to$ Infiltration $\to$ DoS) | Yes (Infiltration pivot, Botnet) | Yes (Infection $\to$ C2 $\to$ DDoS) |
| **Feature Pipeline Compatibility** | **100% (Identical CICFlowMeter)** | 90% (Minor schema variations) | 20% (NetFlow 14-col format) |
| **Dataset Size (Uncompressed)** | ~12.4 GB (day files ~1.5–2.5 GB) | ~60 GB | ~2 GB |
| **16 GB RAM Laptop Feasibility** | **High** (Per-day processing) | Low (Out of core / heavy disk) | High |
| **Ground Truth Attack Logs** | Fully documented timeline | Fully documented timeline | Annotated botnet IPs & flows |
| **Public Download Reliability** | Direct UNB HTTP mirror | AWS S3 CLI / Open Data | Direct CTU HTTP repository |

---

## 4. Academic Recommendation & Selection Justification

### Recommended Dataset: **Original Timestamped CIC-IDS2017 (`TrafficLabelling / GeneratedLabelledFlows`)**

**Justification**:
1. **Seamless Pedagogical Continuity**: SentinelAI already possesses trained baselines and an operational SOC dashboard based on the 69 sanitized features of CICFlowMeter. Using the timestamped version of the exact same generator maintains mathematical alignment between static classification and temporal state aggregation.
2. **Deterministic Attack Timelines**: The documented ground-truth attack execution intervals enable exact validation of temporal lead times (e.g., detecting state transitions during the reconnaissance scan prior to DDoS LOIC activation).
3. **Computational Tractability**: Isolating specific attack-progression timelines (such as the Friday Botnet $\to$ PortScan $\to$ DDoS timeline, or Wednesday DoS multi-tool progression) allows complete training, validation, and testing on a 16 GB laptop in under 3 minutes without swapping or disk exhaustion.
4. **Reproducible Temporal Testbed**: By grouping flows into fixed time windows ($\Delta t = 10\text{s}, 30\text{s}, 60\text{s}$), we construct dense macro-state trajectories that reflect genuine network operational dynamics.

---

## 5. Temporal Preprocessing & State Formulation Architecture

### 5.1 Mathematical State Representation
For any time window $[t, t + \Delta t)$, network traffic is aggregated into a macro-state vector $\mathbf{S}_t \in \mathbb{R}^D$:

$$\mathbf{S}_t = \Big[ N_t, \Phi_t, B_t, \bar{D}_t, \text{Ent}(\text{DstPort}_t), \text{Ratio}(\text{SYN}_t), \text{Mean}(\text{PktLen}_t), \text{Std}(\text{PktLen}_t), \dots \Big]$$

where:
- $N_t$: Total flow arrivals in window $t$.
- $\Phi_t$: Packet arrival rate (packets/sec).
- $B_t$: Byte throughput (bytes/sec).
- $\bar{D}_t$: Mean flow duration.
- $\text{Ent}(\text{DstPort}_t)$: Shannon entropy of destination port distribution ($-\sum p_i \log_2 p_i$), indicating scanning/reconnaissance dispersion.
- $\text{Ratio}(\text{SYN}_t)$: Proportion of flows exhibiting active SYN flags without completed handshakes.

### 5.2 Supervised Forecasting Targets ($K$-step Horizon)
Given observation sequence $(\mathbf{S}_{t-H+1}, \dots, \mathbf{S}_t)$ over lookback horizon $H$:
1. **Attack Activity Volume ($\hat{Y}^{\text{vol}}_{t+k} \in \mathbb{R}^+$)**: Forecasted malicious flow count in window $t+k$ (regression target, evaluated via MAE, RMSE).
2. **Threat Occurrence ($\hat{Y}^{\text{threat}}_{t+k} \in \{0, 1\}$)**: Binary probability that window $t+k$ contains active malicious flows (classification target, evaluated via Precision, Recall, F1, PR-AUC).
3. **Threat Escalation Lead Time**: Prediction horizon $k \cdot \Delta t$ achieved before attack flow onset reaches critical volume threshold.

### 5.3 Zero Leakage Chronological Split
Splitting must be strictly chronological:
- **Train Window**: First 70% of chronological timeline.
- **Validation Window**: Next 15% of chronological timeline.
- **Test Window**: Final 15% of chronological timeline (held-out future state).
Under no circumstances may shuffle-based stratified splitting be applied across temporal sequence windows.
