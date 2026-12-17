"""Independent small-universe check for the exact default study, using only NumPy and pandas."""
from itertools import product

import numpy as np
import pandas as pd


def solve_face(sigma, cap=.45):
    # Each coordinate is free, fixed at zero, or fixed at the cap.
    best, value = None, np.inf
    for face in product([-1,0,1], repeat=len(sigma)):
        free = np.array(face) == -1
        a = cap*(np.array(face) == 1)
        budget = 1-a.sum()
        if budget < 0 or budget > free.sum()*cap or not free.any():
            continue
        # Solve marginal variance = common multiplier on free coordinates.
        block = sigma[free][:,free]
        ones = np.ones(free.sum())
        u = np.linalg.solve(block,ones)
        v = np.linalg.solve(block,(sigma@a)[free])
        a[free] = (budget+v.sum())/u.sum()*u-v
        if a.min() >= -1e-10 and a.max() <= cap+1e-10 and a@sigma@a < value:
            best, value = a, a@sigma@a
    if best is None:
        raise ValueError("No feasible face.")
    return best


def reference(shrink=.25):
    levels = pd.read_csv("synthetic.csv", index_col=0).to_numpy()
    r = levels[1:]/levels[:-1]-1
    x = r[:,:-1]
    holdings = np.zeros(x.shape[1])
    out, weights = [], []
    for t in range(253,len(x),21):
        s = np.cov(x[t-253:t-1].T)
        a = solve_face((1-shrink)*s + shrink*np.diag(s.diagonal()))
        weights.append(a)
        cost = .001*np.abs(a-holdings).sum()
        # Buy and hold each sleeve through this entire block.
        sleeves = np.cumprod(1+x[t:t+21],axis=0)*a
        block = (1-cost)*sleeves.sum(axis=1)
        out.extend(block/np.r_[1.,block[:-1]]-1)
        holdings = sleeves[-1]/sleeves[-1].sum()
    return np.array(out), np.array(weights)


if __name__ == "__main__":
    for shrink in [.25,0]:
        daily, allocations = reference(shrink)
        wealth = np.r_[1., (1+daily).cumprod()]
        print(shrink, len(daily), len(allocations), wealth[-1]**(252/len(daily))-1,
              daily.std(ddof=1)*np.sqrt(252), (wealth/np.maximum.accumulate(wealth)-1).min())
