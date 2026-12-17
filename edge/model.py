from dataclasses import dataclass

import cvxpy as cp
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm

YEAR = 252
METHODS = ("Minimum variance", "Mean variance", "Maximum Sharpe", "Equal weight")


@dataclass(frozen=True)
class Policy:
    method: str = METHODS[0]
    floor: float = 0
    cap: float = 1
    leverage: float = 1
    turnover: float | None = None
    shrink: float = .25
    rf: float = 0
    penalty: float = 4
    fallback: bool = False
    mean_pull: float = 0


class NoPositiveExcess(ValueError):
    """No feasible positive-excess portfolio for the Sharpe transform."""


def moments(x, shrink):
    if len(x) < 2 or not x.shape[1] or not np.isfinite(x.to_numpy()).all():
        raise ValueError("Require at least two complete return vectors.")
    if not 0 <= shrink <= 1:
        raise ValueError("Invalid shrinkage.")
    s = x.cov().to_numpy() * YEAR
    return x.mean().to_numpy() * YEAR, (1-shrink)*s + shrink*np.diag(s.diagonal())


def ceiling(mu, p, previous):
    w = cp.Variable(len(mu))
    cons = [cp.sum(w) == 1, w >= p.floor, w <= p.cap, cp.norm1(w) <= p.leverage]
    if previous is not None and p.turnover is not None:
        cons.append(cp.norm1(w-np.asarray(previous)) <= p.turnover)
    lp = cp.Problem(cp.Maximize(mu @ w), cons)
    try:
        high = lp.solve(solver="CLARABEL")
    except cp.error.SolverError as exc:
        raise ValueError("Could not verify the feasible return range.") from exc
    if lp.status != cp.OPTIMAL:
        raise ValueError("No verified feasible allocation under these limits.")
    return high


def parity(s):
    """Equal risk budgets via positive coordinate roots, scaled to unit sum."""
    s = s / np.diag(s).mean()
    a = 1 / np.sqrt(np.diag(s))
    for _ in range(2000):
        for j,d in enumerate(s.diagonal()):
            b = s[j]@a-d*a[j]
            root = np.hypot(b,2*np.sqrt(d))
            a[j] = 2/(root+b) if b >= 0 else (root-b)/(2*d)
        if np.max(np.abs(a*(s@a)-1)) < 1e-9:
            return a/a.sum()
    raise ValueError("Risk budget iteration did not converge.")


def optimize(x, policy=Policy(), previous=None, target=None):
    p = policy
    mu, s = moments(x, p.shrink)
    n = len(mu)
    if not 0 <= p.mean_pull <= 1:
        raise ValueError("Mean pull must be in [0,1].")
    mu = (1-p.mean_pull)*mu+p.mean_pull*mu.mean()
    if (p.method not in (*METHODS,"Risk parity") or p.penalty <= 0 or p.leverage < 1
            or (p.turnover is not None and p.turnover < 0)
            or n*p.floor > 1+1e-10 or n*p.cap < 1-1e-10):
        raise ValueError("Check method, bounds, leverage and risk aversion.")
    def checked(w):
        if (not np.isfinite(w).all() or abs(w.sum()-1)>1e-6 or w.min()<p.floor-1e-6
                or w.max()>p.cap+1e-6 or abs(w).sum()>p.leverage+1e-6
                or (target is not None and mu@w < target-1e-6)
                or (previous is not None and p.turnover is not None
                    and abs(w-previous).sum()>p.turnover+1e-6)):
            raise ValueError("Weights violate allocation constraints.")
        return w
    if p.method == METHODS[3]:
        return checked(np.full(n,1/n))
    if np.linalg.eigvalsh(s).min() <= 1e-12:
        raise ValueError("Singular covariance. Remove constant assets or increase shrinkage.")
    if p.method == "Risk parity":
        return checked(parity(s))
    y = cp.Variable(n)
    sharp = p.method == METHODS[2]
    t = cp.Variable(nonneg=True) if sharp else 1.
    constraints = [cp.sum(y) == t, y >= p.floor*t, y <= p.cap*t,
                   cp.norm1(y) <= p.leverage*t]
    if previous is not None and p.turnover is not None:
        constraints.append(cp.norm1(y - np.asarray(previous)*t) <= p.turnover*t)
    if target is not None:
        constraints.append(mu @ y >= target*t)
    cost = cp.quad_form(y, cp.psd_wrap(s))
    if sharp:
        scale = ceiling(mu, p, previous) - p.rf
        if scale <= 1e-8:
            raise NoPositiveExcess("No feasible positive excess return. Check the mandate and rate.")
        constraints.append(((mu-p.rf)/scale) @ y == 1)
    elif p.method == METHODS[1]:
        cost = p.penalty/2 * cost - mu @ y
    problem = cp.Problem(cp.Minimize(cost), constraints)
    try:
        problem.solve(solver="CLARABEL", tol_gap_abs=1e-10, tol_feas=1e-10)
    except cp.error.SolverError as exc:
        raise ValueError("Solver failed. Inspect estimates and constraints.") from exc
    if problem.status != cp.OPTIMAL or max(np.max(c.violation()) for c in constraints) > 1e-6:
        raise ValueError("No verified solution. Relax constraints or check for positive excess return.")
    return checked(y.value / y.value.sum())


def frontier(x, p, previous=None, points=21):
    from dataclasses import replace
    base = replace(p, method=METHODS[0])
    mu, s = moments(x, p.shrink)
    mu = (1-p.mean_pull)*mu+p.mean_pull*mu.mean()
    start = mu @ optimize(x, base, previous)
    # Find the return ceiling under the same linear constraints.
    high = ceiling(mu, p, previous)
    rows = []
    for goal in np.linspace(start, max(start, high-1e-7), points):
        a = optimize(x, base, previous, goal-1e-9)
        rows.append((np.sqrt(a@s@a), mu@a))
    return pd.DataFrame(rows, columns=["Volatility", "Mean"])


def contributions(s, w):
    return w*(s@w)/np.sqrt(w@s@w)


def metrics(r, b, rf=0):
    if len(r)<2 or not r.index.equals(b.index) or not np.isfinite(np.c_[r,b]).all():
        raise ValueError("Metrics require complete aligned returns.")
    wealth = (1+r).cumprod()
    excess = r-rf/YEAR
    vol = r.std()*np.sqrt(YEAR)
    downside = np.sqrt(np.mean(np.minimum(excess, 0)**2)*YEAR)
    beta = sm.OLS(r, sm.add_constant(b)).fit().params.iloc[1] if b.std() > 1e-14 else np.nan
    return {"CAGR": wealth.iloc[-1]**(YEAR/len(r))-1, "Mean": r.mean()*YEAR,
            "Volatility": vol, "Sharpe": excess.mean()*YEAR/vol if vol > 1e-14 else np.nan,
            "Sortino": excess.mean()*YEAR/downside if downside else np.nan,
            "Drawdown": (wealth/wealth.cummax().clip(lower=1)-1).min(), "Beta": beta}


def tail(loss, alpha):
    loss = np.asarray(loss, dtype=float)
    if not 0 < alpha < 1 or not loss.size or not np.isfinite(loss).all():
        raise ValueError("Invalid loss sample or quantile.")
    # Average exactly the worst (1-alpha) mass, including fractional ties.
    q = np.quantile(loss, alpha, method="inverted_cdf")
    return q, q + np.maximum(loss-q, 0).mean()/(1-alpha)


def risk(x, w, alpha=.95, seed=42, paths=10000, horizon=63, shrink=.25):
    if not .9 <= alpha <= .99 or not 1 <= horizon <= 252 or not 1000 <= paths <= 30000:
        raise ValueError("Invalid confidence, horizon or path count.")
    mu, s = moments(x, shrink)
    m, sd = mu@w/YEAR, np.sqrt(max(0, w@s@w)/YEAR)
    rng = np.random.default_rng(seed)
    draws = rng.normal(m, sd, (horizon, paths))
    z = norm.ppf(alpha)
    estimates = {"Historical": tail(-x.to_numpy()@w, alpha),
                 "Gaussian": (sd*z-m, sd*norm.pdf(z)/(1-alpha)-m),
                 "Monte Carlo": tail(-draws[0], alpha)}
    se = sd*np.sqrt(alpha*(1-alpha)/paths)/norm.pdf(z)
    q = estimates["Monte Carlo"][0]
    if (draws <= -1).any():
        raise ValueError("Gaussian path reached insolvency. Inspect extreme returns.")
    np.cumprod(1+draws, axis=0, out=draws)
    fan = np.quantile(draws, [.05,.5,.95], axis=1).T
    return (pd.DataFrame.from_dict(estimates, orient="index", columns=["VaR", "CVaR"]),
            [q-1.96*se, q+1.96*se], pd.DataFrame(np.vstack([np.ones(3), fan]),
                                                  columns=["P05", "Median", "P95"]))


def stress(x, w, shocks):
    return {"Custom": float(np.asarray(shocks)@w), "All assets −10%": float(-.1*w.sum()),
            "Worst observed session": float((x@w).min())}
