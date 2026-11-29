# -*- coding: utf-8 -*-
"""Authentic timestamped flow data loader and validator for UNB CIC-IDS2017.

Handles official UNB 'GeneratedLabelledFlows' schema (85 columns) and related
chronological flow datasets with streaming/chunked ingestion, multi-format timestamp
parsing, schema verification, and chronological continuity checks.
"""

import os
import re
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Iterator, Tuple, Union
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# Canonical expected columns in official UNB GeneratedLabelledFlows dataset
UNB_HEADER_COLUMNS = [
    "Flow ID", "Source IP", "Source Port", "Destination IP", "Destination Port",
    "Protocol", "Timestamp", "Flow Duration", "Total Fwd Packets",
    "Total Backward Packets", "Total Length of Fwd Packets", "Total Length of Bwd Packets",
    "Fwd Packet Length Max", "Fwd Packet Length Min", "Fwd Packet Length Mean",
    "Fwd Packet Length Std", "Bwd Packet Length Max", "Bwd Packet Length Min",
    "Bwd Packet Length Mean", "Bwd Packet Length Std", "Flow Bytes/s",
    "Flow Packets/s", "Flow IAT Mean", "Flow IAT Std", "Flow IAT Max",
    "Flow IAT Min", "Fwd IAT Total", "Fwd IAT Mean", "Fwd IAT Std",
    "Fwd IAT Max", "Fwd IAT Min", "Bwd IAT Total", "Bwd IAT Mean",
    "Bwd IAT Std", "Bwd IAT Max", "Bwd IAT Min", "Fwd PSH Flags",
    "Bwd PSH Flags", "Fwd URG Flags", "Bwd URG Flags", "Fwd Header Length",
    "Bwd Header Length", "Fwd Packets/s", "Bwd Packets/s", "Min Packet Length",
    "Max Packet Length", "Packet Length Mean", "Packet Length Std",
    "Packet Length Variance", "FIN Flag Count", "SYN Flag Count",
    "RST Flag Count", "PSH Flag Count", "ACK Flag Count", "URG Flag Count",
    "CWE Flag Count", "ECE Flag Count", "Down/Up Ratio", "Average Packet Size",
    "Avg Fwd Segment Size", "Avg Bwd Segment Size", "Fwd Header Length.1",
    "Fwd Avg Bytes/Bulk", "Fwd Avg Packets/Bulk", "Fwd Avg Bulk Rate",
    "Bwd Avg Bytes/Bulk", "Bwd Avg Packets/Bulk", "Bwd Avg Bulk Rate",
    "Subflow Fwd Packets", "Subflow Fwd Bytes", "Subflow Bwd Packets",
    "Subflow Bwd Bytes", "Init_Win_bytes_forward", "Init_Win_bytes_backward",
    "act_data_pkt_fwd", "min_seg_size_forward", "Active Mean", "Active Std",
    "Active Max", "Active Min", "Idle Mean", "Idle Std", "Idle Max",
    "Idle Min", "Label"
]

# Topological identifier columns that should not be used as static predictive features
TOPOLOGICAL_IDENTIFIERS = [
    "Flow ID", "Source IP", "Source Port", "Destination IP", "Protocol"
]


def parse_unb_timestamp(ts_series: pd.Series) -> pd.Series:
    """Parse timestamps from UNB CIC-IDS2017 with support for multiple conventions.
    
    Common formats observed in official UNB release:
    - 'dd/MM/yyyy hh:mm:ss' (e.g. '07/07/2017 13:00:00' or '7/7/2017 1:00:00')
    - 'dd/MM/yyyy h:mm a' (e.g. '07/07/2017 1:00:00 PM')
    - 'yyyy-MM-dd HH:mm:ss' (ISO format)
    
    Args:
        ts_series: Pandas series containing timestamp strings.
        
    Returns:
        pd.Series with parsed datetime64[ns] dtype.
    """
    if pd.api.types.is_datetime64_any_dtype(ts_series):
        return ts_series

    ts_str = ts_series.astype(str).str.strip()
    
    # Check sample pattern
    sample = ts_str.dropna().iloc[0] if len(ts_str.dropna()) > 0 else ""
    
    # Try common formats explicitly first for maximum speed & correctness
    if re.search(r"[aApP][mM]", sample):
        # 12-hour AM/PM format
        parsed = pd.to_datetime(ts_str, format="%d/%m/%Y %I:%M:%S %p", errors="coerce")
        if parsed.isnull().sum() == len(ts_str):
            parsed = pd.to_datetime(ts_str, format="%d/%m/%Y %I:%M %p", errors="coerce")
    elif "/" in sample:
        # Day-first 24-hour format
        parsed = pd.to_datetime(ts_str, format="%d/%m/%Y %H:%M:%S", errors="coerce")
        if parsed.isnull().sum() == len(ts_str):
            parsed = pd.to_datetime(ts_str, format="%d/%m/%Y %H:%M", errors="coerce")
    else:
        # Standard ISO format
        parsed = pd.to_datetime(ts_str, format="%Y-%m-%d %H:%M:%S", errors="coerce")

    # If explicit formats didn't parse all valid rows, fallback to mixed parser
    if parsed.isnull().sum() > 0:
        logger.debug("Falling back to pd.to_datetime mixed parser for remaining timestamps.")
        unparsed_mask = parsed.isnull()
        parsed.loc[unparsed_mask] = pd.to_datetime(
            ts_str.loc[unparsed_mask],
            dayfirst=True,
            errors="coerce"
        )
        
    return parsed


def validate_real_flow_schema(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """Validate whether DataFrame conforms to required temporal flow columns.
    
    Returns:
        (is_valid, missing_required_columns)
    """
    clean_cols = [c.strip().lower() for c in df.columns]
    
    required_keywords = [
        "timestamp",
        "destination port",
        "flow duration",
        "total fwd packets",
        "total backward packets",
        "label"
    ]
    
    missing = []
    for req in required_keywords:
        if not any(req in c for c in clean_cols):
            missing.append(req)
            
    return (len(missing) == 0, missing)


class UNBFlowDataLoader:
    """Ingestion engine for official UNB GeneratedLabelledFlows CSV datasets.
    
    Supports chunked loading, memory optimization, timestamp parsing,
    cleaning of infinite values, and chronological validation.
    """

    def __init__(
        self,
        chunk_size: int = 100_000,
        drop_topological_ids: bool = False,
        handle_inf_nan: bool = True
    ):
        """
        Args:
            chunk_size: Number of rows per chunk during streaming ingestion.
            drop_topological_ids: Whether to drop IP/Port/ID columns immediately.
            handle_inf_nan: Replace +/- infinity and impute or drop invalid values.
        """
        self.chunk_size = chunk_size
        self.drop_topological_ids = drop_topological_ids
        self.handle_inf_nan = handle_inf_nan

    def load_and_clean_file(
        self,
        filepath: Union[str, Path],
        max_rows: Optional[int] = None
    ) -> pd.DataFrame:
        """Load, clean, and chronologically sort a single authentic UNB flow CSV file.
        
        Args:
            filepath: Path to CSV file.
            max_rows: Optional row limit for testing or memory-constrained environments.
            
        Returns:
            pd.DataFrame sorted strictly chronologically with parsed datetime.
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Authentic dataset file not found: {filepath}")

        logger.info(f"Loading authentic flow records from {filepath.name} (max_rows={max_rows})...")

        # Read first chunk or full file if max_rows is small
        if max_rows and max_rows <= self.chunk_size:
            df = pd.read_csv(filepath, nrows=max_rows, low_memory=False)
            df = self._clean_and_sort_chunk(df)
            return df

        # Streaming chunked reader for large files
        chunks = []
        total_rows = 0
        
        for chunk in pd.read_csv(filepath, chunksize=self.chunk_size, low_memory=False):
            cleaned = self._clean_and_sort_chunk(chunk)
            chunks.append(cleaned)
            total_rows += len(cleaned)
            logger.debug(f"Loaded chunk: {len(cleaned)} rows (cumulative: {total_rows})")
            
            if max_rows and total_rows >= max_rows:
                break

        if not chunks:
            return pd.DataFrame()

        df_all = pd.concat(chunks, ignore_index=True)
        
        # Final global chronological sort
        ts_col = self._get_timestamp_column(df_all)
        if ts_col in df_all.columns:
            df_all = df_all.sort_values(by=ts_col, ascending=True).reset_index(drop=True)

        logger.info(
            f"Successfully loaded {len(df_all)} authentic flow records. "
            f"Time span: {df_all[ts_col].min()} to {df_all[ts_col].max()}."
        )
        return df_all

    def _clean_and_sort_chunk(self, chunk: pd.DataFrame) -> pd.DataFrame:
        """Clean column headers, parse timestamps, and handle numeric anomalies."""
        # Clean column names (strip whitespace)
        chunk.columns = [c.strip() for c in chunk.columns]

        # Locate timestamp column
        ts_col = self._get_timestamp_column(chunk)
        if ts_col is None:
            raise KeyError(f"Timestamp column missing. Found: {list(chunk.columns[:10])}")

        # Parse timestamps
        chunk[ts_col] = parse_unb_timestamp(chunk[ts_col])
        null_ts = chunk[ts_col].isnull().sum()
        if null_ts > 0:
            logger.warning(f"Dropping {null_ts} rows with invalid/corrupted timestamps.")
            chunk = chunk.dropna(subset=[ts_col]).copy()

        # Handle infinite and NaN values in numeric columns
        if self.handle_inf_nan:
            numeric_cols = chunk.select_dtypes(include=[np.number]).columns
            chunk[numeric_cols] = chunk[numeric_cols].replace([np.inf, -np.inf], np.nan)
            chunk[numeric_cols] = chunk[numeric_cols].fillna(0.0)

        # Drop topological IDs if requested (preserving Destination Port for entropy calculation)
        if self.drop_topological_ids:
            drop_candidates = [c for c in TOPOLOGICAL_IDENTIFIERS if c in chunk.columns]
            chunk = chunk.drop(columns=drop_candidates)

        # Normalize attack labels
        label_col = next((c for c in chunk.columns if c.strip().lower() == "label"), None)
        if label_col:
            chunk[label_col] = chunk[label_col].astype(str).str.strip()
            # Clean non-breaking whitespace and encoding artifacts (e.g. \ufffd)
            chunk[label_col] = chunk[label_col].str.replace("\ufffd", "-")

        # Sort chunk chronologically
        chunk = chunk.sort_values(by=ts_col, ascending=True).reset_index(drop=True)
        return chunk

    def _get_timestamp_column(self, df: pd.DataFrame) -> Optional[str]:
        """Find the timestamp column case-insensitively."""
        for col in df.columns:
            if col.strip().lower() == "timestamp":
                return col
        return None

    def compute_diagnostics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compute comprehensive dataset health and continuity metrics."""
        ts_col = self._get_timestamp_column(df)
        if ts_col is None or df.empty:
            return {"error": "DataFrame is empty or missing timestamp."}

        timestamps = parse_unb_timestamp(df[ts_col]).dropna()
        if timestamps.empty:
            return {"error": "No valid timestamps found in DataFrame."}

        time_diffs = timestamps.diff().dropna()
        
        # Label distribution
        label_col = next((c for c in df.columns if c.strip().lower() == "label"), None)
        labels = df[label_col].value_counts().to_dict() if label_col else {}
        total_flows = len(df)
        benign_cnt = labels.get("BENIGN", 0)
        attack_cnt = total_flows - benign_cnt

        return {
            "total_flow_count": total_flows,
            "benign_count": int(benign_cnt),
            "attack_count": int(attack_cnt),
            "attack_ratio": float(attack_cnt / max(1, total_flows)),
            "start_timestamp": str(timestamps.min()),
            "end_timestamp": str(timestamps.max()),
            "total_duration_seconds": float((timestamps.max() - timestamps.min()).total_seconds()),
            "mean_inter_arrival_sec": float(time_diffs.mean().total_seconds()) if len(time_diffs) > 0 else 0.0,
            "max_inter_arrival_gap_sec": float(time_diffs.max().total_seconds()) if len(time_diffs) > 0 else 0.0,
            "label_distribution": labels,
            "columns_present": len(df.columns),
            "is_strictly_chronological": bool(timestamps.is_monotonic_increasing)
        }
