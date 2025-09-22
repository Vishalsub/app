"""
config.py

Provides configuration constants and utility functions for the SO‑101
control suite.  Centralising settings here makes it easier to adjust
paths and behaviour without touching the rest of the code.
"""

import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = ROOT_DIR / "assets"
DATA_DIR = ROOT_DIR / "data"

# Example: default dataset directory.  The dataset service will
# record to this path unless overridden via the command payload.
DEFAULT_DATASET_DIR = DATA_DIR / "runs" / "datasets"

# Make sure directories exist at import time
os.makedirs(DEFAULT_DATASET_DIR, exist_ok=True)