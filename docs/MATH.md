# QuantEdge mathematical specification

## Sampling and estimation

Each row is a shared close. For positive adjusted levels, $r_t=P_t/P_{t-1}-1$ and $\ell_t=\log(1+r_t)$. Logs telescope over time. Simple returns aggregate across assets since wealth after one period is $\sum_i w_i(1+r_i)=1+w^\top r$. Corporate action preprocessing uses gross return $(s_t C_t+D_t)/C_{t-1}$ with split multiplier $s$ and cash per old share $D$. This assumes reinvestment at that close.

For $T$ observations of $n$ assets let $X$ be the column-centered simple return matrix. Annual arithmetic drift is $\mu=252\bar r$, sample covariance $S=252 X^\top X/(T-1)$, and correlation $S_{ij}/\sqrt{S_{ii}S_{jj}}$. Annualization ignores serial cross-covariances. Use the same complete rows for all pairs so the Gram matrix is positive semidefinite.

We use fixed diagonal shrinkage $\Sigma=(1-\lambda)S+\lambda\operatorname{diag}(S)$ where diag retains the diagonal as a matrix. Variances stay fixed, correlations scale by $1-\lambda$. For positive marginal variances and $\lambda>0$, the quadratic form is strictly positive for nonzero vectors. This reduces sensitivity to small sample eigenvalues at the cost of correlation bias. In particular positive comovement can be understated. The dashboard compares condition numbers and volatility holding weights fixed. The report separately reoptimizes each strategy. No shrinkage parameter was fitted to test returns.

## Allocation

All optimizations enforce

$$
\mathbf{1}^\top w=1,\qquad l\le w_i\le u,\qquad \|w\|_1\le L,\qquad \|w-w^-\|_1\le B.
$$

The last bound applies only on subsequent trades when enabled. $w^-$ denotes drifted holdings. With net exposure one, short exposure cannot exceed $(L-1)/2$. To permit shorts set a negative floor and $L>1$. Bounds apply on execution dates only. Equal-weight strategy selection enforces feasibility, while the comparison portfolio always rebalances to $1/n$ independently of mandates.

- Variance follows from expanding $E[(w^\top(r-E r))^2]$. Minimize $w^\top\Sigma w$. With just the budget constraint, stationarity $2\Sigma w=\nu\mathbf{1}$ yields $w=\Sigma^{-1}\mathbf{1}/(\mathbf{1}^\top\Sigma^{-1}\mathbf{1})$.
- Mean variance maximizes $\mu^\top w-\gamma w^\top\Sigma w/2$. The marginal reward equals $\gamma\Sigma w$ plus constraint prices at the optimum. Larger positive $\gamma$ penalizes variance more.
- For each target $q$ from the minimum-variance mean to the feasible return ceiling (a linear program), minimize variance subject to $\mu^\top w\ge q$. A tiny inward tolerance avoids rounding at the endpoint. This traces the upper efficient boundary.
- Maximum Sharpe uses $a=\mu-r_f\mathbf{1}$. For $a^\top w>0$, set $t=1/(a^\top w)$, $y=tw$. Now $a^\top y=1$, and $y^\top\Sigma y$ is reciprocal squared Sharpe. Minimize it with $\mathbf{1}^\top y=t$, bounds scaled by $t$, gross limit $Lt$, and $\|y-tw^-\|_1\le Bt$. Recover $w=y/t$. The leverage constraint excludes $t=0$. If no positive excess return is feasible the experiment stops explicitly. A negative optimum is outside this transformation.

CVXPY translates absolute values into linear inequalities with auxiliary variables. Clarabel uses a primal-dual interior-point method, solving Newton systems along a barrier path and testing feasibility and duality gap. The allocation routine checks positive definiteness, optimal status and constraint residuals. It does not silently substitute a different portfolio. Near-singular inputs and unstable rolling means remain important even with a numerically accurate solution.

For $\sigma=\sqrt{w^\top\Sigma w}$, differentiation gives $\nabla\sigma=\Sigma w/\sigma$. Multiplying each component by its weight gives signed contributions summing to $\sigma$. Diversifying positions can contribute negatively.

For numerical scaling the implementation first solves a linear program for maximum feasible excess return $h$. It uses $a/h$ in the transformation, which preserves the maximizing weights and scales the objective by a constant. If $h$ is at most $10^{-8}$ annually the strict routine raises an error. An optional rolling policy explicitly records minimum variance instead at these dates. Infeasible mandates and solver errors still stop the run.

## Execution and attribution

For return indexed $i$, estimate on exactly $W$ returns ending at $i-2$, trade at close $i-1$, earn $r_i$. Repeat every $K$ rows. This one-session delay avoids assuming fills use the same closing price that generated a signal. The simulation observes drifted holdings for trade sizing at execution. Exact closing weights are an idealization.

$$
U_t=\|w_t-w_t^-\|_1,\quad V_t=V_{t-1}(1-cU_t)(1+w_t^\top r_t),\quad
w_{i,t+1}^-=\frac{w_{i,t}(1+r_{i,t})}{1+w_t^\top r_t}.
$$

Initial holdings are zero, $c$ is basis points divided by 10,000. Fees use pre-fee target differences, an approximation ignoring fee-induced resizing. No final liquidation. Between trades set $w_t=w_t^-$. The benchmark incurs no fees. The independent equal-weight control has identical timing and unit costs. No borrow fees, financing spreads, taxes, market impact, lot sizes, margin calls or capacity limits are modeled.

Annual growth is $(V_T/V_0)^{252/T}-1$. Drawdown is $V_t/\max_{0\le j\le t}V_j-1$ including starting capital. For net daily returns $R$, let $e=R-r_f/252$. Sharpe is $\sqrt{252}\bar e/s_R$, Sortino replaces $s_R$ by $\sqrt{\operatorname{mean}(\min(e,0)^2)}$. Undefined ratios are missing. OLS with intercept on aligned benchmark returns gives $\beta=\operatorname{Cov}(R,b)/\operatorname{Var}(b)$ by the normal equations. Beta measures linear sensitivity only.

## Tail and path experiments

At fixed weights let loss $D=-w^\top r$. VaR is the lower $\alpha$ quantile $q$. Expected shortfall (CVaR) equals $q+E[(D-q)_+]/(1-\alpha)$, allocating fractional probability at ties. Historical estimates use the empirical CDF. A negative loss denotes a gain.

Under Gaussian returns with daily portfolio mean $m=w^\top\mu/252$ and standard deviation $s=\sigma/\sqrt{252}$, write $z=\Phi^{-1}(\alpha)$. Then

$$
q=-m+sz,\qquad ES=-m+s\phi(z)/(1-\alpha).
$$

This follows by integrating $u\phi(u)=-\phi'(u)$ from $z$ to infinity. The projected multivariate Gaussian is exactly univariate, so simulate that scalar directly. The first session supplies Monte Carlo losses. For $N$ independent draws the empirical CDF variance at $q$ is $\alpha(1-\alpha)/N$. Linearizing the inverse CDF yields standard error $s\sqrt{\alpha(1-\alpha)/N}/\phi(z)$. The displayed 95% interval is the simulated quantile plus or minus 1.96 standard errors. It excludes estimation error and model uncertainty.

Longer paths compound independent simple returns with daily constant weights and no trading costs. Pointwise percentiles are neither simultaneous confidence bands nor guaranteed outcomes. Gaussian returns can breach −100%, in which case the simulation aborts. Volatility clustering, tail dependence and structural breaks can invalidate these assumptions. Historical tails also have few effective observations. Custom shocks are simultaneous simple returns with first-order portfolio effect $w^\top h$. The worst historical shock replays that window with today's weights, separate from realized strategy losses.
