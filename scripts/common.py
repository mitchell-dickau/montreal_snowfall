"""Shared helpers: repo paths and config loading."""

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
FIG_DIR = ROOT / "figures"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def load_config(name: str):
    """Import configs/<name>.py and return the module."""
    return importlib.import_module(f"configs.{name}")


def day_range(cfg):
    """(start, end) as "MM-DD" strings if the config uses a day window, else None."""
    return getattr(cfg, "DAY_RANGE", None)


def months_needed(cfg):
    """Calendar months to download, or None for all months."""
    window = day_range(cfg)
    if window:
        m0, m1 = int(window[0][:2]), int(window[1][:2])
        if m0 <= m1:
            return list(range(m0, m1 + 1))
        return list(range(m0, 13)) + list(range(1, m1 + 1))  # window wraps past Dec 31
    return None if cfg.MONTH is None else [cfg.MONTH]


def raw_path(cfg) -> Path:
    """Raw daily file, keyed by stations and months so configs can share downloads."""
    months = months_needed(cfg)
    tag = "all" if months is None else "m" + "-".join(f"{m:02d}" for m in months)
    return RAW_DIR / f"eccc_daily_{'_'.join(cfg.STATIONS)}_{tag}.csv"
