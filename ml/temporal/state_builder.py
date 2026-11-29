# -*- coding: utf-8 -*-
"""Constructs macro-level network states from raw timestamped network flow records."""

import math
import logging
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd

from ml.preprocessing.cleaner import clean_column_names
from ml.temporal.schema import NetworkState

logger = logging.getLogger(__name__)


def calculate_entropy(values: pd.Series) -> float:
    """Compute Shannon entropy H(X) = -sum(p * log2(p)) for categorical/discrete series."""
    if len(values) == 0:
        return 0.0
    counts = values.value_counts()
    probs = counts / len(values)
    entropy = -sum(p * math.log2(p) for p in probs if p > 0)
    return float(entropy)


class NetworkStateBuilder:
    """Aggregates chronological network flows into discrete, macro-level network states."""

    def __init__(self, window_size: str = "30s", min_flows_per_window: int = 1):
        """
        Args:
            window_size: Pandas frequency string (e.g. '10s', '30s', '60s', '5min').
            min_flows_per_window: Minimum flows required to consider a window valid.
        """
        self.window_size = window_size
        self.min_flows_per_window = min_flows_per_window
        self.window_delta_sec = pd.to_timedelta(window_size).total_seconds()

    def process_flows(self, df_raw: pd.DataFrame, timestamp_col: str = "Timestamp") -> List[NetworkState]:
        """Convert a DataFrame of timestamped flow records into a chronological sequence of NetworkStates."""
        df = clean_column_names(df_raw.copy())

        # Resolve timestamp column name case-insensitively
        actual_ts_col = None
        for col in df.columns:
            if col.strip().lower() == timestamp_col.strip().lower():
                actual_ts_col = col
                break
        
        if actual_ts_col is None:
            raise KeyError(f"Timestamp column '{timestamp_col}' not found. Available columns: {list(df.columns[:10])}")

        # Parse timestamps into datetime and sort chronologically
        df["_parsed_datetime"] = pd.to_datetime(df[actual_ts_col], errors="coerce")
        null_ts = df["_parsed_datetime"].isnull().sum()
        if null_ts > 0:
            logger.warning(f"Dropping {null_ts} flows with unparseable timestamps.")
            df = df.dropna(subset=["_parsed_datetime"]).copy()

        # Strict chronological sort
        df = df.sort_values(by="_parsed_datetime", ascending=True).reset_index(drop=True)
        
        if df.empty:
            logger.warning("No flows remaining after timestamp parsing.")
            return []

        # Find key columns
        port_col = next((c for c in df.columns if "destination port" in c.lower()), None)
        duration_col = next((c for c in df.columns if "flow duration" in c.lower()), None)
        fwd_pkts_col = next((c for c in df.columns if "total fwd packets" in c.lower()), None)
        bwd_pkts_col = next((c for c in df.columns if "total backward packets" in c.lower()), None)
        fwd_bytes_col = next((c for c in df.columns if "total length of fwd packets" in c.lower()), None)
        bwd_bytes_col = next((c for c in df.columns if "total length of bwd packets" in c.lower()), None)
        syn_col = next((c for c in df.columns if "syn flag count" in c.lower()), None)
        ack_col = next((c for c in df.columns if "ack flag count" in c.lower()), None)
        psh_col = next((c for c in df.columns if "psh flag count" in c.lower()), None)
        fin_col = next((c for c in df.columns if "fin flag count" in c.lower()), None)
        avg_pkt_col = next((c for c in df.columns if "average packet size" in c.lower()), None)
        pkt_std_col = next((c for c in df.columns if "packet length std" in c.lower()), None)
        label_col = next((c for c in df.columns if "label" in c.lower()), None)

        # Set datetime index for resampling
        df.set_index("_parsed_datetime", inplace=True)
        
        # Group into fixed time windows
        window_groups = df.resample(self.window_size)
        states: List[NetworkState] = []
        window_id = 0

        for window_start, group in window_groups:
            if len(group) < self.min_flows_per_window:
                continue

            flow_cnt = len(group)
            
            # Volumetric calculations
            fwd_p = group[fwd_pkts_col].sum() if fwd_pkts_col else 0
            bwd_p = group[bwd_pkts_col].sum() if bwd_pkts_col else 0
            total_pkts = int(fwd_p + bwd_p)

            fwd_b = group[fwd_bytes_col].sum() if fwd_bytes_col else 0
            bwd_b = group[bwd_bytes_col].sum() if bwd_bytes_col else 0
            total_bytes = int(fwd_b + bwd_b)

            mean_dur = float(group[duration_col].mean()) if duration_col else 0.0

            dur_sec = max(self.window_delta_sec, 0.001)
            flow_rate = float(flow_cnt / dur_sec)
            pkt_rate = float(total_pkts / dur_sec)
            byte_rate = float(total_bytes / dur_sec)

            # Protocol dynamics & entropy
            port_entropy = calculate_entropy(group[port_col]) if port_col else 0.0

            syn_cnt = int(group[syn_col].sum()) if syn_col else 0
            ack_cnt = int(group[ack_col].sum()) if ack_col else 0
            psh_cnt = int(group[psh_col].sum()) if psh_col else 0
            fin_cnt = int(group[fin_col].sum()) if fin_col else 0
            syn_rat = float(syn_cnt / max(1, flow_cnt))

            avg_pkt = float(group[avg_pkt_col].mean()) if avg_pkt_col else 0.0
            pkt_std = float(group[pkt_std_col].mean()) if pkt_std_col else 0.0

            # Attack labeling
            if label_col:
                is_attack_series = group[label_col].astype(str).str.upper() != "BENIGN"
                att_cnt = int(is_attack_series.sum())
                att_ratio = float(att_cnt / max(1, flow_cnt))
                is_active = 1 if att_cnt > 0 else 0
                
                if att_cnt > 0:
                    attack_flows = group[is_attack_series]
                    primary_att = str(attack_flows[label_col].mode().iloc[0])
                else:
                    primary_att = "BENIGN"
            else:
                att_cnt = 0
                att_ratio = 0.0
                is_active = 0
                primary_att = "BENIGN"

            window_end = window_start + pd.to_timedelta(self.window_size)

            state = NetworkState(
                window_id=window_id,
                start_time=window_start.isoformat(),
                end_time=window_end.isoformat(),
                duration_sec=dur_sec,
                flow_count=flow_cnt,
                packet_count=total_pkts,
                byte_count=total_bytes,
                mean_duration=mean_dur,
                flow_rate_per_sec=flow_rate,
                packet_rate_per_sec=pkt_rate,
                byte_rate_per_sec=byte_rate,
                port_entropy=port_entropy,
                syn_flag_count=syn_cnt,
                ack_flag_count=ack_cnt,
                psh_flag_count=psh_cnt,
                fin_flag_count=fin_cnt,
                syn_ratio=syn_rat,
                avg_packet_size=avg_pkt,
                packet_length_std=pkt_std,
                attack_count=att_cnt,
                attack_ratio=att_ratio,
                is_attack_active=is_active,
                primary_attack_category=primary_att
            )
            states.append(state)
            window_id += 1

        logger.info(f"Built {len(states)} macro network-state windows from {len(df)} flows (window_size={self.window_size}).")
        return states

    def to_dataframe(self, states: List[NetworkState]) -> pd.DataFrame:
        """Convert a list of NetworkState objects into a tabular DataFrame."""
        records = []
        for s in states:
            d = {
                "window_id": s.window_id,
                "start_time": s.start_time,
                "end_time": s.end_time,
                "duration_sec": s.duration_sec,
                "flow_count": s.flow_count,
                "packet_count": s.packet_count,
                "byte_count": s.byte_count,
                "mean_duration": s.mean_duration,
                "flow_rate_per_sec": s.flow_rate_per_sec,
                "packet_rate_per_sec": s.packet_rate_per_sec,
                "byte_rate_per_sec": s.byte_rate_per_sec,
                "port_entropy": s.port_entropy,
                "syn_flag_count": s.syn_flag_count,
                "ack_flag_count": s.ack_flag_count,
                "psh_flag_count": s.psh_flag_count,
                "fin_flag_count": s.fin_flag_count,
                "syn_ratio": s.syn_ratio,
                "avg_packet_size": s.avg_packet_size,
                "packet_length_std": s.packet_length_std,
                "attack_count": s.attack_count,
                "attack_ratio": s.attack_ratio,
                "is_attack_active": s.is_attack_active,
                "primary_attack_category": s.primary_attack_category
            }
            records.append(d)
        return pd.DataFrame(records)
