# QuantEdge from first principles

Read alongside the numbered notebooks. Paths are relative to the repository root. Start each problem with units, dates and the information set. All small examples here are illustrative.

## 1 · Random variables and payoffs

A random variable maps an uncertain outcome to money or a fractional return. For discrete states $s$ with probabilities $p_s$, $E[X]=\sum p_s X_s$. This is the weighted average obtained by grouping identical outcomes in many repetitions. If ₹100 grows to ₹110 with probability 0.6 or ₹95 otherwise, expected wealth is ₹104 and expected return 4%. You rarely earn exactly the expectation. Historical frequencies approximate probabilities only under a representativeness assumption. Alternative approaches include subjective scenario weights and block resampling.

Code in generate.py constructs shocks. edge/model.py risk samples a specified law. **Interview** — How can a positive mean coexist with a high probability of loss? Try a rare large upside.

## 2 · Returns and compounding

Profit divided by starting capital gives $r=P_1/P_0-1$. Gross returns multiply, so log returns add. For 100 → 120 → 100 the simple returns are 20% and −16.67%. Their mean is positive but growth is zero. We assume comparable positive levels with cash reinvested. For a 2-for-1 split from 100 to 50 the economic return is zero. A raw price calculation gives −50%. For external cash flows use unitization or money-weighted returns.

Code in edge/data.py returns, total_return_index and read_prices. Notebook 01. **Interview** — Why are log returns convenient over time but awkward for portfolio weights?

## 3 · Moments and dependence

Mean is a one-period forecast under a stable law. Variance $E[(X-\mu)^2]=E[X^2]-\mu^2$ penalizes both upside and downside. Covariance is the mean product of centered outcomes and correlation divides by both standard deviations. With two equally likely returns −1% and +1%, population variance is 0.0001. Treat the two observations as a sample with estimated mean and sample variance becomes 0.0002. Centering imposes one linear restriction, leaving $T-1$ degrees of freedom under IID sampling. Zero correlation need not imply independence. A symmetric variable and its square illustrate this. Consider rank correlation for nonlinear monotone relationships.

Code in edge/model.py moments and dashboard.py Data audit. Notebook 02. **Interview** — Why is correlation undefined for a constant asset?

## 4 · Portfolio theory and PSD

The fraction $w_i$ invested in each asset earns $w_i r_i$ per unit capital. Summing and using linearity yields mean $w^\top\mu$. Center and square the sum to get variance $w^\top S w$. With equally weighted uncorrelated 10% and 20% assets the volatility is $\sqrt{.0125}=11.18\%$. Dependence can erase diversification. We assume synchronous returns in one currency.

Write $S=X^\top X/(T-1)$ for centered rows. For any vector $a$, $a^\top S a=\|Xa\|^2/(T-1)\ge0$. That is positive semidefiniteness. Duplicate assets give zero variance along $(1,-1)$, so the matrix is singular. Pairwise deletion can break the common Gram representation. Prefer aligned rows, factor models or regularization. Code in edge/model.py moments, optimize. **Interview** — Why can a sample covariance be singular with more assets than observations?

## 5 · Quadratic optimization and multipliers

To minimize variance with a unit budget, use $L=\tfrac12w^\top S w-\nu(1^\top w-1)$. Symmetry gives gradient $Sw-\nu1$. Solve $Sz=1$ and normalize $w=z/(1^\top z)$. Positive definiteness yields uniqueness because every nonzero feasible perturbation has positive curvature. For diagonal variances 1 and 4 the weights are 0.8 and 0.2. The multiplier measures the marginal objective change when relaxing the equality's right-hand side. Very small eigenvalues amplify estimation errors. Solve systems instead of forming inverses.

Code in edge/model.py optimize and audit.py solve_face. Notebook 03. **Interview** — Derive why a budget-neutral perturbation has zero first-order variance change at this solution.

## 6 · KKT and efficient portfolios

The Karush–Kuhn–Tucker conditions add multipliers $\eta\ge0$ for inequalities $g(w)\le0$. At a regular convex optimum require feasibility, stationarity $\nabla f+A^\top\nu+J_g^\top\eta=0$ and complementary slackness $\eta_i g_i=0$. For a variance ratio of 1 to 4, minimize $f(a)=(a^2+4(1-a)^2)/2$ under $a\le.6$. At .6 the derivative is −1 so the cap multiplier is 1. An inactive upper bound has zero multiplier. A tight constraint can also have zero price. Norm constraints use subgradients or auxiliary linear inequalities.

Adding $\mu^\top w\ge q$ and raising $q$ gives nested feasible sets. The minimum risk cannot fall. A high required return may be impossible. Use a linear program to find the ceiling. Clarabel uses a primal-dual interior-point method for the convex programs. Independently check status, weights and residuals. For small cases enumerate active faces. Code in edge/model.py ceiling, optimize, frontier. Notebook 04. **Interview** — What is the difference between primal feasibility and optimality?

## 7 · Markowitz utility and Sharpe

Maximize $\mu^\top w-\gamma w^\top S w/2$ for positive risk aversion. An interior budget solution satisfies $\mu-\gamma Sw=\nu1$. At return 8%, variance .04 and $\gamma=3$, utility is .02. This is a modeling preference, not a guaranteed return. Quadratic utility or Gaussian assumptions can miss asymmetric outcomes. Consider downside or expected-shortfall objectives.

Sharpe instead divides excess mean by volatility. With 8% return, 3% hurdle and 10% volatility the ratio is .5. For positive excess $a^\top w$ set $y=w/(a^\top w)$. Minimizing $y^\top S y$ under $a^\top y=1$ minimizes reciprocal squared Sharpe. Homogenize every bound. If the maximum feasible excess is nonpositive the transformation fails. A recorded fallback changes the policy. Code in edge/model.py optimize and edge/study.py backtest. **Interview** — Why can optimizing noisy means make performance worse?

## 8 · Shrinkage

Shrink toward diagonal $D$ via $(1-\lambda)S+\lambda D$. This keeps marginal variances but reduces off-diagonal noise. With .8 sample correlation and 25% shrinkage the estimate is .6. If all variances are positive, adding a positive fraction of $D$ bounds the smallest eigenvalue away from zero. This assumes noisy correlations warrant bias toward zero. True common risk may be understated. Compare estimated shrinkage intensity, factor targets and exponentially weighted estimates. Code in edge/model.py moments and compare.py evaluate. Notebook 05. **Interview** — Can better conditioning increase realized risk?

## 9 · Equal risk budgets

Euler decomposition of volatility gives $RC_i=w_i(Sw)_i/\sqrt{w^\top S w}$. Sum the numerator to recover variance, so contributions add to volatility. Equal budgets solve $a_i(Sa)_i=1$ before normalization. These are stationarity equations for $\tfrac12a^\top S a-\sum_i\log a_i$ on positive coordinates. Each coordinate solves $S_{ii}a_i^2+b_i a_i-1=0$ with cross term $b_i=\sum_{j\ne i}S_{ij}a_j$. Use the positive root and check residuals. A common rescaling preserves proportional contributions. For independent assets with volatilities 10% and 20%, weights 2/3 and 1/3 give equal risk. With general correlation inverse volatility is insufficient. Positivity and positive definiteness matter. Caps may preclude exact budgets. Reject infeasible weights or explicitly minimize budget deviations instead.

Code in edge/model.py parity, contributions, optimize. Notebook 09. **Interview** — Why can risk parity load heavily on a low-volatility asset?

## 10 · Time series and benchmarking

Stationarity requires stable distributional features. Autocovariance $\gamma_k=\operatorname{Cov}(r_t,r_{t-k})$ changes scaling. Expanding a sum gives $h\gamma_0+2\sum_{k=1}^{h-1}(h-k)\gamma_k$. With variance 1 and lag-one covariance .3, two-period variance is 2.6. Square-root scaling assumes zero cross terms. Examine squared-return autocorrelation for volatility clustering. Alternatives include HAC variance estimates and block bootstrap intervals.

OLS beta is covariance divided by benchmark variance from minimizing squared errors with an intercept. If $r=.001+.5b$ the slope is .5. A constant benchmark has no identifiable beta. Benchmark selection changes interpretation. USD exposure is meaningful for rupee currency risk but cannot proxy Indian stock wealth. Code in edge/model.py metrics and compare.py evaluate. **Interview** — Can two series have similar volatility but opposite beta?

## 11 · Monte Carlo

If $Z$ is standard normal then $m+sZ$ has mean $m$ and variance $s^2$. A linear projection of jointly Gaussian assets is Gaussian with portfolio moments. Simulate that scalar to avoid a full matrix factorization. For daily mean .001 and two independent sessions expected terminal wealth per unit is $1.001^2=1.002001$. Sampling error of a sample mean scales with $1/\sqrt N$, so four times the draws halve it. A seed makes a sequence repeatable. Model uncertainty remains. Independent Gaussian returns miss jumps and can fall below −100%. Alternatives include resampled blocks and multivariate heavy-tailed distributions.

Code in edge/model.py risk. Notebook 06. **Interview** — When would simulating the full vector be necessary?

## 12 · VaR, CVaR and stress

For loss $L=-r$, quantile $q$ is the smallest threshold with CDF at least $\alpha$. Expected shortfall averages the worst $1-\alpha$ mass. Splitting at $q$ gives $q+E[(L-q)_+]/(1-\alpha)$. For equally weighted losses 1, 2, 2, 4 at 60%, VaR is 2 and ES is 3.25. Historical replay assumes the sample covers relevant outcomes. Normal VaR is $-m+s\Phi^{-1}(\alpha)$ and ES replaces the quantile with $\phi(z)/(1-\alpha)$ by integrating $u\phi(u)$. A stress shock ignores frequency. A 40% sleeve falling 10% costs 4% if others are flat. Consider joint liquidity shocks and extreme-value methods.

Code in edge/model.py tail, risk, stress. Notebook 07. **Interview** — Why might mean losses strictly above VaR overstate empirical ES?

## 13 · Performance metrics

CAGR solves $(1+g)^{T/252}=V_T/V_0$. Two years growing from 100 to 121 imply 10% CAGR. Drawdown divides by the running peak and subtracts one. A 120 to 90 fall is −25%. Sharpe uses arithmetic mean excess divided by sample standard deviation. Sortino uses root mean squared negative excess over all observations. For excess returns −2% and 0%, daily downside deviation is 1.414%. Both ratios scale by $\sqrt{252}$ and may be undefined. The nominal annual hurdle is divided by 252. Zero is a reproducible baseline, not an observed INR cash return. Use aligned cash returns and elapsed-year growth for a different mandate.

Code in edge/model.py metrics. **Interview** — Why does the peak include initial capital?

## 14 · Walk-forward design and biases

A decision can only use available information. Fit through close $i-2$, size at close $i-1$ with observed drift, earn return $i$. Two initially equal holdings after +10% and 0% drift to 52.38% and 47.62%. Restoring equality trades 4.76% gross. At 10 bp the wealth cost is about 0.00476%. Assume fractional fills and proportional costs. Realistic alternatives model spreads, delays and impact. Compare cumulative turnover only over equal spans.

Future-informed constituents, including only survivors, inspecting final results repeatedly, asynchronous closes and excluding failed configurations can all bias evidence. Rolling estimation avoids one kind of leakage. Use point-in-time data, predeclared comparisons and a fresh future evaluation for new choices. Code in edge/study.py backtest, compare.py evaluate and tests/test_audit.py. Notebooks 08–10. **Interview** — Why can the final block still be contaminated after a time split?
