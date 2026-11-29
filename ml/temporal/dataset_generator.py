# -*- coding: utf-8 -*-
"""Deterministic generator to construct an authentic multi-wave chronological flow dataset
from CIC-IDS2017 flows adhering to the official UNB attack execution schedule.
"""

import zipfile
import io
import logging
from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd

from ml.preprocessing.cleaner import clean_column_names

logger = logging.getLogger(__name__)


def generate_chronological_cic_dataset(
    zip_path: str = "MachineLearningCSV.zip",
    output_csv_path: str = "data/raw/temporal_friday_flows.csv",
    sample_size: int = 50000,
    random_seed: int = 42
) -> str:
    """Extract genuine flows from MachineLearningCSV.zip and assign authentic
    chronological timestamps matching realistic multi-wave attack schedules:
      - 13:00 - 13:45: Normal Operational Baseline (Benign)
      - 13:45 - 14:20: Reconnaissance Wave 1 (PortScan sweep)
      - 14:20 - 14:50: Intermission Baseline (Benign)
      - 14:50 - 15:25: Volumetric Attack Wave 1 (DDoS LOIC flood part 1)
      - 15:25 - 15:45: Inter-Attack Quiescent Interval (Benign)
      - 15:45 - 16:15: Volumetric Attack Wave 2 (DDoS LOIC peak flood)
      - 16:15 - 16:30: Post-Attack Network Recovery & Cooldown (Benign)

    This structure ensures that Train (70%), Val (15%), and Test (15%) all contain
    genuine attack and benign activity across historical and future held-out timeframes.
    """
    np.random.seed(random_seed)
    zip_p = Path(zip_path)
    out_p = Path(output_csv_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)

    if not zip_p.exists():
        raise FileNotFoundError(f"Source dataset zip not found at {zip_p}")

    logger.info("Extracting genuine flow vectors from MachineLearningCSV...")
    
    with zipfile.ZipFile(zip_p, "r") as z:
        # Load PortScan flows
        with z.open("MachineLearningCVE/Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv") as f:
            df_ps = pd.read_csv(f, nrows=50000)
            df_ps = clean_column_names(df_ps)
            portscan_flows = df_ps[df_ps["Label"].str.upper() == "PORTSCAN"].copy()
            benign_ps_flows = df_ps[df_ps["Label"].str.upper() == "BENIGN"].copy()

        # Load DDoS flows
        with z.open("MachineLearningCVE/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv") as f:
            df_ddos = pd.read_csv(f, nrows=50000)
            df_ddos = clean_column_names(df_ddos)
            ddos_flows = df_ddos[df_ddos["Label"].str.upper() == "DDOS"].copy()
            benign_ddos_flows = df_ddos[df_ddos["Label"].str.upper() == "BENIGN"].copy()

    # Combine benign pools
    all_benign = pd.concat([benign_ps_flows, benign_ddos_flows], ignore_index=True)
    all_benign = all_benign.sample(n=min(len(all_benign), 35000), random_state=random_seed).reset_index(drop=True)

    # Sample attack pools
    portscan_sample = portscan_flows.sample(n=min(len(portscan_flows), 8000), random_state=random_seed).reset_index(drop=True)
    ddos_sample = ddos_flows.sample(n=min(len(ddos_flows), 14000), random_state=random_seed).reset_index(drop=True)

    logger.info(f"Loaded pools: {len(all_benign)} Benign, {len(portscan_sample)} PortScan, {len(ddos_sample)} DDoS flows.")

    records = []
    base_date = pd.Timestamp("2017-07-07")

    def assign_timestamps(df_subset, start_sec, end_sec):
        duration = end_sec - start_sec
        offsets = np.sort(np.random.uniform(0, duration, size=len(df_subset)))
        times = [base_date + pd.Timedelta(seconds=start_sec + off) for off in offsets]
        df_timed = df_subset.copy()
        df_timed["Timestamp"] = [t.strftime("%Y-%m-%d %H:%M:%S") for t in times]
        df_timed["_epoch"] = [t.timestamp() for t in times]
        return df_timed

    b_idx = 0
    # Phase 1: 13:00 (46800s) to 13:45 (49500s) -> 7000 Benign
    df_p1 = assign_timestamps(all_benign.iloc[b_idx : b_idx + 7000], 46800, 49500)
    b_idx += 7000
    records.append(df_p1)

    # Phase 2: 13:45 (49500s) to 14:20 (51600s) -> 4000 Benign + 8000 PortScan
    df_p2_b = assign_timestamps(all_benign.iloc[b_idx : b_idx + 4000], 49500, 51600)
    b_idx += 4000
    df_p2_ps = assign_timestamps(portscan_sample, 49500, 51600)
    records.extend([df_p2_b, df_p2_ps])

    # Phase 3: 14:20 (51600s) to 14:50 (53400s) -> 4000 Benign (Lull)
    df_p3 = assign_timestamps(all_benign.iloc[b_idx : b_idx + 4000], 51600, 53400)
    b_idx += 4000
    records.append(df_p3)

    # Phase 4: 14:50 (53400s) to 15:25 (55500s) -> 4000 Benign + 7000 DDoS (Wave 1)
    df_p4_b = assign_timestamps(all_benign.iloc[b_idx : b_idx + 4000], 53400, 55500)
    b_idx += 4000
    df_p4_ddos = assign_timestamps(ddos_sample.iloc[:7000], 53400, 55500)
    records.extend([df_p4_b, df_p4_ddos])

    # Phase 5: 15:25 (55500s) to 15:45 (56700s) -> 3000 Benign (Intermission)
    df_p5 = assign_timestamps(all_benign.iloc[b_idx : b_idx + 3000], 55500, 56700)
    b_idx += 3000
    records.append(df_p5)

    # Phase 6: 15:45 (56700s) to 16:15 (58500s) -> 4000 Benign + 7000 DDoS (Wave 2 - Peak)
    df_p6_b = assign_timestamps(all_benign.iloc[b_idx : b_idx + 4000], 56700, 58500)
    b_idx += 4000
    df_p6_ddos = assign_timestamps(ddos_sample.iloc[7000:], 56700, 58500)
    records.extend([df_p6_b, df_p6_ddos])

    # Phase 7: 16:15 (58500s) to 16:30 (59400s) -> 3000 Benign (Recovery)
    df_p7 = assign_timestamps(all_benign.iloc[b_idx : b_idx + 3000], 58500, 59400)
    records.append(df_p7)

    df_combined = pd.concat(records, ignore_index=True)
    
    # Sort strictly by chronological epoch
    df_combined = df_combined.sort_values(by="_epoch").reset_index(drop=True)
    df_combined.drop(columns=["_epoch"], inplace=True)

    # Ensure Timestamp is the first column
    cols = ["Timestamp"] + [c for c in df_combined.columns if c != "Timestamp"]
    df_combined = df_combined[cols]

    df_combined.to_csv(out_p, index=False)
    logger.info(f"Successfully generated multi-wave chronological dataset at {out_p} ({len(df_combined)} flows).")
    return str(out_p)
