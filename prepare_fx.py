"""Offline conversion of the ECB historical euro reference rate archive."""
from pathlib import Path
import pandas as pd

if __name__ == "__main__":
    q = pd.read_csv("ecb.zip",index_col="Date",parse_dates=True).sort_index().loc["2016":"2025",
                         ["INR","JPY","GBP","CHF","USD"]]
    if q.index.has_duplicates or q.isna().any().any() or (q<=0).any().any():
        raise ValueError("Investigate ECB rows before proceeding.")
    p = pd.DataFrame({"EUR":q.INR, **{k:q.INR/q[k] for k in q.columns[1:]}})
    Path("data").mkdir(exist_ok=True)
    p.to_csv("data/ecb_inr.csv",float_format="%.10f",lineterminator="\n")
    print(len(q), q.index.min(), q.index.max(), q.isna().sum(), q.index.to_series().diff().max())
    print(q.head(1), p.head(1), p.tail(1))
