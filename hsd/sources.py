"""Load raw ChEMBL exports into one canonical frame.

This module loads, labels and coerces types. It removes no rows: every
exclusion belongs to hsd.clean, where it is counted into the filter log.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

import pandas as pd

from hsd import config as c