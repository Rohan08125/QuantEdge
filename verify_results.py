"""Reconstruct every base path from frozen levels and ledger, without importing edge."""
from pathlib import Path
import numpy as np
import pandas as pd


def verify(folder, panel):
    root = Path("results")/folder
    p = pd.read_csv(panel,index_col=0)
    daily = pd.read_csv(root/"daily.csv",index_col=0)
    trades = pd.read_csv(root/"ledger.csv",index_col=0)
    report = pd.read_csv(root/"metrics.csv")
    assert daily.index.equals(p.index[254:])
    base = report.query("Case=='Base' and Segment=='All'").set_index("Strategy")
    np.testing.assert_allclose(p.iloc[254:,-1].to_numpy()/p.iloc[253:-1,-1].to_numpy()-1,
                               daily.iloc[:,0],atol=1e-10)
    for name in daily:
        r = daily[name].to_numpy()
        wealth = np.cumprod(np.r_[1,1+r])
        loss = np.sort(-r)[::-1]
        k = len(r)*.05
        es = (loss[:int(k)].sum()+(k-int(k))*loss[int(k)])/k
        stats = [wealth[-1]**(252/len(r))-1,r.std(ddof=1)*np.sqrt(252),
                 r.mean()*np.sqrt(252)/r.std(ddof=1),
                 r.mean()*np.sqrt(252/np.mean(np.minimum(0,r)**2)),
                 min(wealth/np.maximum.accumulate(wealth))-1,loss[int(k)],es]
        np.testing.assert_allclose(stats,base.loc[name,["CAGR","Volatility","Sharpe","Sortino",
                                   "Drawdown","VaR","CVaR"]].astype(float),atol=1e-8)
        if name==daily.columns[0]:
            continue
        group = trades[trades.Strategy==name]
        assert group.index.equals(daily.index[::21])
        pre = np.zeros(p.shape[1]-1)
        blocks = []
        for j,(_,row) in enumerate(group.iterrows()):
            i = 254+j*21
            assert (row.Execution,row["Last input"])==(p.index[i-1],p.index[i-2])
            a = row[["w:"+c for c in p.columns[:-1]]].to_numpy(dtype=float)
            assert abs(a.sum()-1)<1e-6 and a.min()>-1e-6
            volume = abs(a-pre).sum()
            assert abs(volume-row["Gross traded"])<1e-8
            sleeves = p.iloc[i:i+21,:-1].to_numpy()/p.iloc[i-1,:-1].to_numpy()*a
            pre = sleeves[-1]/sleeves[-1].sum()
            total = (1-.001*volume)*sleeves.sum(axis=1)
            blocks.extend(total/np.r_[1,total[:-1]]-1)
        np.testing.assert_allclose(blocks,r,atol=1e-8)
    print(folder,len(daily),"sessions verified",len(trades),"portfolio decisions")


if __name__=="__main__":
    verify("historical","data/ecb_inr.csv")
    verify("synthetic","synthetic.csv")
