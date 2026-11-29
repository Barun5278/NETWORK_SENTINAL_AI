# SentinelAI Data Directory

This directory manages datasets for SentinelAI:

- data/raw/: Original, unmodified network traffic datasets (e.g., CIC-IDS2017, CSE-CIC-IDS2018, CTU-13).
  - Note: Raw files and archives are ignored by Git to avoid repository bloat.
  - If using CIC-IDS2017, extract MachineLearningCSV.zip into data/raw/CIC-IDS2017/.
- data/processed/: Standardized, sanitized, scaled, and split datasets (train/val/test splits, time-window sequences).

## Dataset Placement Instructions
1. **CIC-IDS2017**:
   Extract MachineLearningCSV.zip from the project root into:
   data/raw/CIC-IDS2017/
   This will yield 8 CSV files for Monday through Friday.
2. **Temporal Sequence Datasets**:
   Datasets with explicit timestamps (such as CIC-IDS2017 GeneratedLabelledFlows or CSE-CIC-IDS2018 / CTU-13) should be placed in:
   data/raw/<dataset_name>/

## Data Integrity Rules
- NEVER modify or overwrite raw files in data/raw/.
- NEVER commit raw CSV or PCAP files to version control.
- All transformations must be deterministic, script-driven, and reproducible via scripts in ml/preprocessing/.
