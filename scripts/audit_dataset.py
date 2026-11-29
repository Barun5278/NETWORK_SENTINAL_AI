# -*- coding: utf-8 -*-
"""Dataset audit and verification script for SentinelAI."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import zipfile
import io
import csv
from collections import Counter

def run_audit(zip_path="MachineLearningCSV.zip"):
    p = Path(zip_path)
    if not p.exists():
        print(f"Error: {zip_path} not found in workspace.")
        sys.exit(1)

    print(f"Auditing {zip_path}...")
    z = zipfile.ZipFile(p)
    csv_names = [n for n in sorted(z.namelist()) if n.endswith(".csv")]
    
    total_flows = 0
    global_counts = Counter()
    
    for name in csv_names:
        with z.open(name) as f:
            r = csv.reader(io.TextIOWrapper(f, encoding="utf-8", errors="replace"))
            header = [c.strip() for c in next(r)]
            lbl_idx = header.index("Label") if "Label" in header else -1
            
            file_rows = 0
            file_counts = Counter()
            for row in r:
                file_rows += 1
                if lbl_idx != -1 and len(row) > lbl_idx:
                    lbl = row[lbl_idx].strip()
                    file_counts[lbl] += 1
                    global_counts[lbl] += 1
                    
            total_flows += file_rows
            fname = name.split("/")[-1]
            print(f"  {fname}: {file_rows:,} rows")
            
    print(f"\nTotal Flows across {len(csv_names)} CSVs: {total_flows:,}")
    print("Label Summary:")
    for k, v in global_counts.most_common():
        print(f"  - {k}: {v:,} ({v/total_flows*100:.2f}%)")

if __name__ == "__main__":
    run_audit()
