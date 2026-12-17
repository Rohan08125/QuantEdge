import numpy as np
import pandas as pd
import pytest
from scipy.integrate import quad
from scipy.stats import norm

from edge.data import returns
from edge.model import Policy, optimize, frontier, moments, risk, metrics, tail
from edge.study import backtest


def test_centered_gram_and_ratios():
    p = pd.DataFrame({"a":[100,110,99,99],"b":[100,105,105,100]})
    x = returns(p)
    np.testing.assert_allclose(x.a,[.1,-.1,0])
    np.testing.assert_allclose(returns(p,True).sum(),np.log(p.iloc[-1]/100),atol=1e-14)
    u = x.to_numpy()-x.mean().to_numpy()
    mu,s = moments(x,0)
    np.testing.assert_allclose(s,u.T@u*126)
    np.testing.assert_allclose(x.corr(),s/np.sqrt(np.outer(s.diagonal(),s.diagonal())))
    w = np.array([.3,.7])
    assert mu@w == pytest.approx((x@w).mean()*252)
    assert w@s@w == pytest.approx((x@w).var()*252)
    m = metrics(x.a,x.b,.0252)
    assert m["CAGR"] == pytest.approx(.99**84-1)
    assert m["Drawdown"] == pytest.approx(-.1)
    assert m["Sharpe"] == pytest.approx(-.0001*np.sqrt(252)/.1)
    assert m["Sortino"] == pytest.approx(-.0001*np.sqrt(756)/np.hypot(.1001,.0001))


def test_frontier_tangency_and_parity():
    x = pd.DataFrame([[.012,.003],[-.008,.003],[.002,.023],[.002,-.017]])
    mu,s = moments(x,0)
    for method,rhs in [("Minimum variance",np.ones(2)),("Maximum Sharpe",mu-.03)]:
        z = np.linalg.solve(s,rhs)
        np.testing.assert_allclose(optimize(x,Policy(method,rf=.03)),z/z.sum(),atol=1e-5)
    np.testing.assert_allclose(optimize(x,Policy("Risk parity")),[2/3,1/3],atol=1e-7)
    for sd,m in frontier(x,Policy(cap=.9),points=7).values:
        t = (m-mu[0])/(mu[1]-mu[0])
        w = np.array([1-t,t])
        assert sd**2 == pytest.approx(w@s@w,abs=1e-8)
    w = optimize(x,Policy("Mean variance",floor=-1,cap=2,leverage=1.2,penalty=.01))
    assert abs(w).sum() == pytest.approx(1.2,abs=1e-5)


def test_tail_integral_and_projection():
    x = pd.DataFrame(np.random.default_rng(7).normal(.0002,.01,(500,3)))
    w = np.array([.2,.5,.3])
    losses = -(x@w)
    result,ci,_ = risk(x,w,shrink=0,paths=30000,horizon=2)
    q = losses.mean()+1.644853626951*losses.std()
    es = quad(lambda z:(losses.mean()+z*losses.std())*norm.pdf(z),1.644853626951,np.inf)[0]/.05
    np.testing.assert_allclose(result.loc["Gaussian"],[q,es])
    np.testing.assert_allclose(result.loc["Monte Carlo"],[q,es],atol=.00035)
    assert ci[0]<ci[1]
    assert tail([1,2,2,4],.6)==pytest.approx((2,3.25))


def test_no_stale_weight_or_cost_leak():
    rng = np.random.default_rng(17)
    x = pd.DataFrame(rng.normal(0,.01,(80,3)))
    p = Policy(turnover=.04)
    net,_,log = backtest(x,x[0],p,30,8,25)
    a = log.filter(regex="^w:").iloc[0].to_numpy()
    drift = a*(1+x.iloc[31:39]).prod().to_numpy()
    change = abs(log.filter(regex="^w:").iloc[1].to_numpy()-drift/drift.sum()).sum()
    assert change == pytest.approx(log.iloc[1]["Gross traded"])
    assert change <= .040001
    y = x.copy()
    y.iloc[39:] += .2
    net2,_,log2 = backtest(y,y[0],p,30,8,25)
    pd.testing.assert_frame_equal(log.iloc[:2],log2.iloc[:2])
    pd.testing.assert_frame_equal(net.iloc[:8],net2.iloc[:8])


def test_invalid_inputs():
    x = pd.DataFrame(np.zeros((20,2)))
    np.testing.assert_allclose(optimize(x,Policy("Equal weight")),[.5,.5])
    assert np.isnan(metrics(x[0]+.01,x[1])["Sharpe"])
    with pytest.raises(ValueError):
        optimize(x)
    x.iloc[0,0] = np.nan
    with pytest.raises(ValueError):
        moments(x,0)
    with pytest.raises(ValueError):
        backtest(x,x[1],window=5)
    with pytest.raises(ValueError):
        tail([],1)
