"""Fixed chronological experiment. No hyperparameter search or network requests."""
from dataclasses import replace
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

from edge.data import read_prices, returns
from edge.model import Policy, metrics, tail
from edge.study import backtest

SOURCES = {"historical":"data/ecb_inr.csv","synthetic":"synthetic.csv","private":"private/india.csv"}
BASE = {"Sample":Policy(shrink=0),"Shrink":Policy(),
        "SharpeMix":Policy(method="Maximum Sharpe",fallback=True),
        "Parity":Policy(method="Risk parity")}


def evaluate(r):
    x,b = r.iloc[:,:-1],r.iloc[:,-1]
    if len(x)<757 or x.shape[1]<3:
        raise ValueError("Need at least three assets and 758 price rows.")
    sessions = x.index[253:]
    n = len(sessions)
    segments = {"All":sessions,"Explore":sessions[:n//2],
                "Validation":sessions[n//2:3*n//4],"Final":sessions[3*n//4:]}
    # Previsible rolling benchmark states. No full-history percentile thresholds.
    vol = b.shift(2).rolling(21).std()
    turbulent = (vol > b.shift(2).rolling(252).std()).loc[sessions]
    rows, regimes, daily, ledgers = [], [], {}, []

    def record(name,case,y,log):
        if case=="Base":
            daily[name] = y
            if log is not None:
                ledgers.append(log.assign(Strategy=name))
        volume = pd.Series(0.,index=sessions)
        fallback = volume.copy()
        if log is not None:
            volume.loc[log.index] = log["Gross traded"]
            fallback.loc[log.index] = log.Objective.str.contains("fallback").astype(float)
        for segment,dates in segments.items():
            z = y.loc[dates]
            q,es = tail(-z,.95)
            rows.append(dict(Strategy=name,Case=case,Segment=segment,Start=dates[0],End=dates[-1],
                             N=len(z),Traded=volume.loc[dates].sum(),Fallback=int(fallback.loc[dates].sum()),
                             VaR=q,CVaR=es,**metrics(z,b.loc[dates])))
        if case=="Base":
            for state,mask in [("Elevated",turbulent),("Normal",~turbulent)]:
                z = y[mask]
                if len(z)<2:
                    continue
                regimes.append(dict(Strategy=name,State=state,N=len(z),Mean=z.mean()*252,
                                    Volatility=z.std()*np.sqrt(252),CVaR=tail(-z,.95)[1]))

    def run(name,case,p,window=252,every=21,bps=10):
        start = 252-window
        net,_,log = backtest(x.iloc[start:],b.iloc[start:],p,window,every,bps)
        assert net.index.equals(sessions)
        for label in ["Strategy","Equal weight"]:
            if label=="Equal weight" and name!="Shrink":
                continue
            trades = log[log.Portfolio==label].copy()
            trades.index = sessions[::every]
            trades.index.name = "First earned"
            record(name if label=="Strategy" else "Equal",case,net[label],trades)

    record("USD" if b.name=="USD" else "Benchmark","Base",b.loc[sessions],None)
    for name,p in BASE.items():
        run(name,"Base",p)
        for case,kwargs in [("Window126",dict(window=126)),("Every63",dict(every=63)),
                            ("Free",dict(bps=0)),("Cost50",dict(bps=50))]:
            run(name,case,p,**kwargs)
        if name!="Parity":
            run(name,"Cap45",replace(p,cap=.45))
    run("SharpeMix","MeanPull50",replace(BASE["SharpeMix"],mean_pull=.5))
    run("Shrink","Diagonal",Policy(shrink=1))
    return pd.DataFrame(rows),pd.DataFrame(regimes),pd.DataFrame(daily),pd.concat(ledgers)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("study",choices=SOURCES)
    name = parser.parse_args().study
    with open(SOURCES[name],encoding="utf-8-sig") as f:
        r = returns(read_prices(f))
    if name=="private" and list(r)!=["Large","Bank","Gold","Debt","Market"]:
        raise ValueError("Expected Large,Bank,Gold,Debt,Market in that order.")
    out = Path("private/results" if name=="private" else "results/"+name)
    out.mkdir(exist_ok=True,parents=True)
    summary,states,daily,ledger = evaluate(r)
    for file,frame,index in [("metrics",summary,False),("states",states,False),
                              ("daily",daily,True),("ledger",ledger,True)]:
        frame.to_csv(out/(file+".csv"),index=index,float_format="%.10g",lineterminator="\n")
    print(summary.query("Case=='Base' and Segment in ['All','Final']").to_string(index=False,float_format="%.5f"))
