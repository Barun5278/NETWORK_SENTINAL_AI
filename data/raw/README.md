# SentinelAI — Raw Dataset Provenance

Due to GitHub's 100 MB file size limit, raw capture archives (`authentic_flows.csv`, 198 MB, and `MachineLearningCSV.zip`, 235 MB) are excluded from direct version control.

### Dataset Provenance & Cryptographic Verification

* **Official Source**: Canadian Institute for Cybersecurity / University of New Brunswick (UNB) CIC-IDS2017 `GeneratedLabelledFlows`
* **Raw Integrated File**: `data/raw/authentic_flows.csv` (PortScan & DDoS captures from Friday, July 7, 2017)
* **File Size**: `197,974,404 bytes` (188.80 MB)
* **SHA-256 Checksum**: `86f2e83d6ea2e44912c6f1b58e99883ce77b9f4acb5b2941b89d8f568a2edff1`
* **Flow Count**: 512,212 authentic flow records with 85 canonical columns including original un-shuffled timestamps.
* **Academic Classification**: **Category A: Authentic Chronological Traffic**.

### Pre-trained Artifacts Included

All pre-trained machine learning checkpoints (`models/baselines/xgboost.joblib`, `models/temporal/lstm_world_model.pt`, `models/temporal/gru_world_model.pt`), preprocessing scalers (`data/processed/scaler.joblib`), evaluation metrics, and test fixtures are fully tracked and committed in this repository.
