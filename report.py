from dataclasses import replace

from edge.data import read_prices, returns
from edge.model import Policy, risk, optimize
from edge.study import backtest, archive

if __name__ == "__main__":
    with open("synthetic.csv") as source:
        r = returns(read_prices(source))
    x, b = r.iloc[:,:-1], r.Market
    for shrink in [.25, 0]:
        p = replace(Policy(), cap=.45, shrink=shrink)
        net, table, trades = backtest(x,b,p)
        print(shrink, net.index[[0,-1]], len(net), len(trades)//2)
        print(table.to_string())
        archive(x,b,p,252,21,10,table)
        w = optimize(x.tail(252), p)
        print(w, risk(x.tail(252), w, shrink=shrink)[:2])
