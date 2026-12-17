import hashlib
import json
import os
import sqlite3
from dataclasses import asdict, replace

import numpy as np
import pandas as pd

from .model import METHODS, NoPositiveExcess, Policy, metrics, optimize


def backtest(x, b, policy=Policy(), window=252, every=21, bps=10):
    if not np.isfinite(np.c_[x,b]).all() or (x <= -1).any().any() or (b <= -1).any():
        raise ValueError("Require complete simple returns above -100%.")
    if not x.index.equals(b.index) or not x.index.is_monotonic_increasing or x.index.has_duplicates:
        raise ValueError("Expected identical ordered sessions.")
    if not 3 <= window <= len(x)-3 or every < 1 or not 0 <= bps <= 500:
        raise ValueError("Check window, frequency or costs. Need window + 3 returns.")
    index = x.index[window+1:]
    net = pd.DataFrame(index=index)
    summary, trades = {}, []
    for label in ["Strategy", "Equal weight"]:
        w = None
        daily = []
        volume = 0.
        for i, date in enumerate(index, window+1):
            traded = 0.
            if (i-window-1) % every == 0:
                train = x.iloc[i-window-1:i-1]
                objective = policy.method if label == "Strategy" else METHODS[3]
                try:
                    target = (optimize(train, policy, w) if label == "Strategy"
                              else np.full(x.shape[1], 1/x.shape[1]))
                except NoPositiveExcess:
                    if not policy.fallback:
                        raise
                    objective = "Minimum variance (fallback)"
                    target = optimize(train, replace(policy, method=METHODS[0]), w)
                traded = np.abs(target if w is None else target-w).sum()
                volume += traded
                trades.append({"Portfolio": label, "Objective": objective, "Execution": x.index[i-1],
                               "Last input": train.index[-1], "Gross traded": traded,
                               "Fee fraction": traded*bps/10000,
                               **{f"w:{k}": v for k,v in zip(x.columns, target)}})
                w = target
            holdings = w*(1+x.iloc[i].to_numpy())
            gross = holdings.sum()
            if gross <= 0:
                raise ValueError("Portfolio insolvent.")
            if traded*bps/10000 >= 1:
                raise ValueError("Fees exhausted portfolio capital.")
            daily.append((1-traded*bps/10000)*gross-1)
            w = holdings/gross
        net[label] = daily
        summary[label] = {"Traded": volume}
    net["Benchmark"] = b.loc[index]
    summary["Benchmark"] = {"Traded": 0.}
    for name in net:
        summary[name].update(metrics(net[name], net.Benchmark, policy.rf))
    return net, pd.DataFrame(summary).T, pd.DataFrame(trades)


def archive(x, b, policy, window, every, bps, summary, path=None):
    from contextlib import closing
    path = path or os.environ.get("QUANTEDGE_DB", "research.sqlite")
    digest = hashlib.sha256(pd.concat([x,b], axis=1).to_csv().encode()).hexdigest()
    config = json.dumps(dict(policy=asdict(policy), window=window, every=every, bps=bps,
                             assets=list(x), benchmark=b.name))
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS studies(
            id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
            data_hash TEXT, config TEXT, results TEXT)""")
        return db.execute("INSERT INTO studies(data_hash,config,results) VALUES (?,?,?)",
                          (digest, config, summary.to_json(orient="index"))).lastrowid
