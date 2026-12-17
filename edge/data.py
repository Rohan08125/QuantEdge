import csv
from io import StringIO

import numpy as np
import pandas as pd


def read_prices(file, fill=False):
    raw = file.read()
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8-sig")
    reader = csv.reader(StringIO(raw))
    names = next(reader, [])
    if (not 4 <= len(names) <= 32 or names[0] != "Date"
            or len(set(names)) != len(names) or any(not n.strip() for n in names)):
        raise ValueError("Expected Date and 3–31 unique price columns including a benchmark.")
    if any(len(row) != len(names) for row in reader if row):
        raise ValueError("Ragged CSV. Check row lengths.")
    frame = pd.read_csv(StringIO(raw), index_col=False, on_bad_lines="error")
    if len(frame) > 30000 or len(frame) < 4:
        raise ValueError("Supply 4–30,000 sessions.")
    dates = pd.to_datetime(frame.pop("Date").astype(str), format="%Y-%m-%d")
    if dates.isna().any() or dates.duplicated().any():
        raise ValueError("Missing or duplicate dates.")
    p = frame.set_index(dates).sort_index().apply(pd.to_numeric).astype(float)
    count = int(p.isna().sum().sum())
    if fill:
        p = p.ffill(limit=1)
    if not np.isfinite(p.values).all() or (p <= 0).any().any():
        raise ValueError("Prices must be positive and finite. Check missing quotes.")
    p.attrs["filled"] = count
    return p


def total_return_index(close, dividend, split):
    """Aligned raw closes, cash per old share and new shares per old share."""
    if not close.index.equals(dividend.index) or not close.index.equals(split.index):
        raise ValueError("Align corporate actions to sessions.")
    if not close.index.is_monotonic_increasing or close.index.has_duplicates:
        raise ValueError("Use ordered, unique sessions.")
    if not np.isfinite(np.c_[close, dividend, split]).all() or (close <= 0).any() or (split <= 0).any():
        raise ValueError("Invalid corporate action data.")
    gross = (close * split + dividend) / close.shift()
    gross.iloc[0] = 1
    if (gross <= 0).any():
        raise ValueError("Nonpositive gross return.")
    return 100 * gross.cumprod()


def returns(p, log=False):
    gross = p / p.shift()
    return (np.log(gross) if log else gross - 1).iloc[1:]
