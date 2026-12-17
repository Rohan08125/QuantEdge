import numpy as np
import pandas as pd

from audit import reference
from edge.model import Policy, METHODS
from edge.study import backtest
from edge.data import returns, read_prices


def test_independent_replication():
    with open("synthetic.csv") as source:
        r = returns(read_prices(source))
    daily, weights = reference()
    net, _, log = backtest(r.iloc[:,:-1],r.Market,Policy(cap=.45))
    actual = log[log.Portfolio=="Strategy"].filter(regex="^w:").to_numpy()
    np.testing.assert_allclose(actual,weights,atol=2e-4)
    np.testing.assert_allclose(net.Strategy,daily,atol=6e-6)


def test_sharpe_fallback():
    rng = np.random.default_rng(9)
    x = pd.DataFrame(rng.uniform(-.02,-.001,(60,3)))
    p = Policy(method=METHODS[2],fallback=True)
    _,_,log = backtest(x,x[0],p,window=30)
    assert log[log.Portfolio=="Strategy"].Objective.str.contains("fallback").all()


def test_sharpe_sample_windows():
    with open("synthetic.csv") as source:
        r = returns(read_prices(source))
    p = Policy(method=METHODS[2],cap=.45,fallback=True)
    _,_,log = backtest(r.iloc[:,:-1],r.Market,p)
    assert log.Objective.str.contains("fallback").sum() == 2
