# -*- coding: utf-8 -*-
"""Unit tests for preprocessing and data cleaning functions."""

import numpy as np
import pandas as pd
import pytest

from ml.preprocessing.cleaner import (
    clean_column_names,
    normalize_labels,
    create_binary_labels,
    handle_infinite_and_nan,
    remove_duplicate_flows,
    identify_zero_variance_columns
)

def test_clean_column_names():
    df = pd.DataFrame({" Destination Port ": [80], " Flow Duration": [1000]})
    df_cleaned = clean_column_names(df)
    assert list(df_cleaned.columns) == ["Destination Port", "Flow Duration"]

def test_normalize_labels_replacement_char():
    series = pd.Series([
        "BENIGN",
        "Web Attack \ufffd Brute Force",
        "Web Attack \ufffd XSS",
        "Web Attack \ufffd Sql Injection",
        "DDoS"
    ])
    normalized = normalize_labels(series)
    assert normalized[0] == "BENIGN"
    assert normalized[1] == "Web Attack - Brute Force"
    assert normalized[2] == "Web Attack - XSS"
    assert normalized[3] == "Web Attack - SQL Injection"
    assert normalized[4] == "DDoS"

def test_create_binary_labels():
    labels = pd.Series(["BENIGN", "DDoS", "PortScan", "BENIGN", "Bot"])
    binary = create_binary_labels(labels)
    assert list(binary) == [0, 1, 1, 0, 1]

def test_handle_infinite_and_nan():
    df = pd.DataFrame({
        "feat1": [1.0, np.inf, -np.inf, 4.0],
        "feat2": [np.nan, 2.0, 3.0, 4.0]
    })
    cleaned = handle_infinite_and_nan(df, ["feat1", "feat2"])
    assert np.isnan(cleaned["feat1"].iloc[1])
    assert np.isnan(cleaned["feat1"].iloc[2])

def test_remove_duplicate_flows():
    df = pd.DataFrame({
        "port": [80, 80, 443, 80],
        "duration": [10, 10, 20, 10]
    })
    df_dedup, count = remove_duplicate_flows(df)
    assert len(df_dedup) == 2
    assert count == 2

def test_identify_zero_variance():
    df = pd.DataFrame({
        "constant_col": [0.0, 0.0, 0.0, 0.0],
        "variable_col": [1.0, 2.0, 3.0, 4.0]
    })
    zero_var = identify_zero_variance_columns(df, ["constant_col", "variable_col"])
    assert zero_var == ["constant_col"]
