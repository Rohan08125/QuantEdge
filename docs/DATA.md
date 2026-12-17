# Synthetic data and general upload contract

The dashboard default is **synthetic**. The separate [ECB study](HISTORICAL.md) uses transformed historical quotes. Run `python generate.py` to regenerate only synthetic.csv. Seed 410 drives independent normal innovations. Six artificial assets combine exposure to a common factor with asset-specific noise and drift. The seventh column of levels tracks the common factor. A fixed high-volatility interval and a negative factor shock test drawdowns. Names are illustrative. Monday through Friday dates include real exchange holidays.

For historical research obtain permission from a vendor or use your own licensed export. Keep source, instrument identifiers, currency, extraction timestamp, adjustment method, time zone, calendar, constituent history and redistribution rights with the study. Do not commit restricted files. No external feed is contacted.

Upload UTF-8 CSV with one ISO date and daily positive adjusted levels in a common currency. Include a comparable total-return benchmark. Example with artificial values (extend to at least window + 4 price rows for the dashboard).

```csv
Date,Equity,Debt,Index
2024-01-02,100,100,100
2024-01-03,101,100.2,100.7
```

Choose the benchmark in the sidebar. The loader orders dates, rejects duplicate dates and names, non-finite values, nonpositive prices and incomplete panels by default. Optional forward filling uses at most one consecutive supplied session per series, never backfills. Blank cells are missing. Entirely absent dates cannot be inferred. Align exchange holidays and close times upstream to prevent stale quotes and information leakage. The 252-session annualization assumes daily data.

For raw closes with known actions, preprocess each series in Python with `edge.data.total_return_index(close, dividend, split)`. Supply aligned Series, zero cash and multiplier one on ordinary days. Convert per-new-share payments to old-share units first. Never apply actions twice. The CSV reader cannot infer adjustment quality, delistings, currency changes or splits. Inspect extreme and zero returns in Data audit.

A fixed set of surviving names can inflate measured performance. Include failed and delisted securities and their terminal payouts when designing a point-in-time universe. This complete-panel implementation cannot directly represent changing membership or zero recoveries. Restrict claims accordingly. A retrospective list or screen based on future availability can leak information even when the rolling estimator is causal.
