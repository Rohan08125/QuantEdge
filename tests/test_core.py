from io import StringIO
import numpy as np
import pandas as pd
import pytest
import asyncio
import httpx

from api import app
from edge.data import returns, read_prices, total_return_index
from edge.model import (METHODS, Policy, optimize, moments, metrics, contributions,
                        frontier, risk, stress, tail)
from edge.study import backtest, archive


@pytest.fixture
def x():
    return pd.DataFrame(np.tile([[.01,0],[-.01,0],[0,.02],[0,-.02]], (30,1)),
                        columns=["a","b"]) + [.001,.002]


def test_quotes():
    raw = "Date,a,b,c\n2020-01-01,1,2,3\n2020-01-02,,3,4\n2020-01-04,2,4,5\n2020-01-05,3,5,6"
    with pytest.raises(ValueError):
        read_prices(StringIO(raw))
    p = read_prices(StringIO(raw), True)
    assert p.attrs["filled"] == 1 and returns(p).a.tolist() == [0,1,.5]
    np.testing.assert_allclose(np.expm1(returns(p, True)), returns(p))
    with pytest.raises(ValueError):
        read_prices(StringIO(raw.replace("01-04","01-05")), True)
    np.testing.assert_allclose(total_return_index(*map(pd.Series, [[100,50,49],[0,0,1],[1,2,1]])),100)


@pytest.mark.parametrize("method,a", list(zip(METHODS,[.8,0,2/3,.5])))
def test_closed_forms(x,method,a):
    w = optimize(x,Policy(method))
    np.testing.assert_allclose(w,[a,1-a],atol=1e-5)
    _,s = moments(x,0)
    assert contributions(s,w).sum() == pytest.approx(np.sqrt(w@s@w))


def test_limits(x):
    p = Policy(cap=.7,turnover=.1)
    w = optimize(x,p,[.5,.5])
    assert w[0] == pytest.approx(.55,abs=1e-6)
    with pytest.raises(ValueError):
        optimize(x,Policy(cap=.49))
    assert (frontier(x,p,points=6).diff().dropna() >= -1e-6).all().all()
    with pytest.raises(ValueError):
        optimize(x-.01,Policy(METHODS[2]))
    y = x.assign(b=x.a+x.b)
    assert moments(y,.25)[1][0,1] == pytest.approx(.75*moments(y,0)[1][0,1])


def test_tail(x):
    assert tail(np.arange(10),.85) == pytest.approx((8,8+2/3))
    w = np.array([.3,.7])
    table, ci, fan = risk(x,w)
    assert (table.CVaR >= table.VaR).all()
    assert abs(table.VaR.iloc[1]-table.VaR.iloc[2]) < 2*(ci[1]-ci[0])
    assert table.CVaR.iloc[1] == pytest.approx(table.CVaR.iloc[2],rel=.06)
    assert fan.equals(risk(x,w)[2])
    assert stress(x,w,[-.1,.1])["Custom"] == pytest.approx(.04)


def test_accounting(x,tmp_path):
    b = x.a
    p = Policy(METHODS[3])
    net, table, log = backtest(x,b,p,20,2,100)
    assert net.index[0] == 21 and log.iloc[0]["Last input"] == 19
    assert net.Strategy.iloc[0] == pytest.approx(.99*(1+x.iloc[21].mean())-1)
    end = (1+x.iloc[21:23]).prod()
    assert log.iloc[1]["Gross traded"] == pytest.approx(abs(end/end.sum()-.5).sum())
    assert archive(x,b,p,20,2,100,table,tmp_path/"test.sqlite") == 1
    assert metrics(pd.Series([-.1,.05]),pd.Series([-.05,.025]))["Beta"] == pytest.approx(2)
    assert metrics(pd.Series([-.1,.05]),pd.Series([-.05,.025]))["Drawdown"] == pytest.approx(-.1)


def test_causality(x):
    y = x.copy()
    y.iloc[20:] *= 3
    logs = [backtest(z,z.a,window=20)[2] for z in [x,y]]
    pd.testing.assert_series_equal(logs[0].iloc[0],logs[1].iloc[0])


def test_api(x):
    async def check():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport,base_url="http://test") as client:
            data = dict(assets=list(x),returns=x.values.tolist())
            assert (await client.get("/health")).json() == {"status":"ok"}
            result = await client.post("/optimize",json=data)
            assert result.json()["weights"]["a"] == pytest.approx(.8,abs=1e-5)
            assert (await client.post("/risk",json=dict(data,weights=[.4,.6]))).status_code == 200
            assert (await client.post("/risk",json=dict(data,weights=[.4,.7]))).status_code == 422
            assert (await client.post("/optimize",json=dict(data,turnover=.4))).status_code == 422
    asyncio.run(check())
