# QuantEdge interview practice

These are original preparation questions. Use the scripts below only after reproducing the calculations yourself. Distinguish the project’s capabilities from your personal contribution.

## 30 seconds

“QuantEdge is an AI-assisted Python research project comparing portfolio rules out of sample. It combines constrained optimization, a cost-aware rolling backtest and tail-risk estimates. One result I can explain is why the highest-growth strategy in an INR currency experiment also traded about 48 times capital and had a lower Sharpe ratio than USD. The evidence covers reference-rate changes, excluding interest and actual execution.”

## Two minutes

“I start with a question about estimation error. Does a more sophisticated optimizer improve a decision once estimates are noisy and turnover costs money? QuantEdge keeps an artificial factor experiment separate from an ECB reference-rate study. In the latter I can express EUR, JPY, GBP and CHF in rupees by dividing ECB quotes and compare them with USD in rupees.

“The program estimates moments using 252 sessions. It solves a quadratic minimum-variance problem with either sample covariance or diagonal shrinkage. It also computes equal risk budgets and transforms the positive-excess Sharpe problem into a convex quadratic program. The transformation fails when no feasible expected excess is positive. The ledger records each switch to minimum variance.

“The decision uses information ending one session before the assumed execution close. Relative weights drift between trades, so the engine charges on changes from actual pre-trade weights. A second implementation enumerates active sets for the small synthetic reference case and compounds whole holding blocks. That makes it possible to verify both the solver and the accounting.

“In the historical spot experiment, shrinkage lowered gross turnover from roughly 16 to 10.5 times capital. Realized volatility barely changed. The maximum-Sharpe policy’s full-period growth looked attractive but weakened at higher costs. The result depends on the benchmark, zero cash hurdle and missing carry. It is descriptive evidence. My next test would use licensed Indian total-return data, a matched cash series and a prospectively fixed evaluation period.”

## Whiteboard walkthrough

1. Write the dimensions of the return matrix, center each column and form the Gram matrix divided by T−1. Use the quadratic form to prove PSD. Then show how positive diagonal shrinkage lifts small eigenvalues.
2. Start with half variance minus a budget multiplier. Derive the normalized linear solve. Add a cap, its nonnegative multiplier and complementary slackness. Show how a feasible return floor generates the frontier. Derive the Sharpe change of variables and explain why a positivity check must precede division.
3. Differentiate volatility. Sum signed contributions and derive the equal-budget coordinate equation. Explain why clipping the solution would generally destroy equal contributions.
4. Draw the estimation, execution and earning dates. Compute holdings after one asset rallies. Deduct a fee from wealth using the pre-trade differences. Compare one path against the independently compounded sleeves.
5. Draw a loss CDF. Mark the cutoff and allocate fractional probability at a tie. Integrate the normal tail and compare simulated and analytic estimates using sampling uncertainty.

## Architecture walkthrough

Follow an uploaded level from edge/data.py through read_prices and returns. Streamlit selects columns, an objective and policy. edge/model.py estimates moments and checks constraints. edge/study.py runs the decision loop, returns daily returns and a trade ledger, and optionally saves summary and input hash in SQLite. The REST endpoints in api.py validate ordered return vectors, then call the same math directly. The browser does not need a running API. compare.py is a distinct offline experiment driver that slices common evaluation dates and writes four CSVs per study. audit.py bypasses the solver to reduce shared failure modes. The tests cover interfaces and independent identities. A CSV hash identifies data but does not preserve it. Save the input and dependency versions.

## 72 questions with answer checkpoints

### Probability and inference

1. **A payoff is +5 with probability .3 and −1 otherwise. Mean and variance?** Mean .8, second moment 8.2, variance 7.56.
2. **Two independent days each lose with probability .4. At least one loss?** One minus .6 squared gives .64.
3. **Alerts catch 90% of crashes and fire on 5% of other days. Crash prior 1%. Posterior?** .009 divided by .0585, about 15.38%.
4. **Does zero covariance imply independence?** No. For centered symmetric normal X, X and its square are dependent and uncorrelated.
5. **What is the standard error of a mean of 400 IID observations with SD 2%?** 0.1%. Dependence changes effective sample size.
6. **Why divide by T−1?** Estimating the mean removes one degree of freedom under IID sampling.
7. **What does the central limit theorem actually approximate?** A standardized sum under conditions such as IID finite variance. It need not describe individual losses.
8. **Explain Jensen’s inequality for growth.** Concavity gives expected log gross return at most the log expected gross return.
9. **Why block bootstrap?** Contiguous blocks preserve local serial structure. Vary block length to test sensitivity.
10. **What makes selecting the best of 100 backtests misleading?** Maximizing over noise introduces selection bias. Reserve independent evaluation and disclose the search.
11. **What if volatility clusters without return autocorrelation?** Look at squared or absolute returns and compare conditional variance models.
12. **How would you compare strategy means?** Analyze paired daily differences on common dates with a dependence-aware standard error and economic effect size.

### Linear algebra and covariance

13. **Prove sample covariance is PSD.** Its quadratic form equals a squared norm divided by T−1.
14. **Maximum rank for 40 observations of 70 assets?** At most 39 after centering.
15. **What if two assets are identical?** The difference vector is null. Portfolio weights can be nonunique.
16. **What does a large condition number mean?** Small perturbations may cause large relative changes in linear solves.
17. **Why use solve instead of inv?** Avoid forming unnecessary inverse entries and reduce numerical work.
18. **Derive two-asset variance.** Expand to a²v1+(1−a)²v2+2a(1−a)c.
19. **What is the unconstrained first weight?** (v2−c)/(v1+v2−2c) when the denominator is positive.
20. **Can diversification cancel risk exactly?** With perfect negative correlation, weights proportional to opposite volatilities can eliminate variance.
21. **How does diagonal shrinkage affect beta?** Cross-covariance shrinks while variances stay fixed if the benchmark is included in that estimator. Reported OLS beta is separately measured.
22. **How can pairwise deletion produce a negative eigenvalue?** Different observation sets break the common Gram representation.
23. **How would you simulate correlated normals?** Factor the covariance and multiply independent normals. Use an eigenfactor for singular PSD cases.
24. **How does asset scaling affect conditioning?** Mixed units distort eigenvalues. Check decimal returns and currency conventions before regularizing.

### Optimization

25. **Derive budget-only minimum variance.** Solve Sx=1 and normalize x by its sum.
26. **Why is the minimum global?** Convex quadratic plus convex feasible set. Positive definite curvature gives uniqueness.
27. **State the four KKT checks.** Stationarity, primal feasibility, dual feasibility and complementary slackness.
28. **Interpret a cap multiplier.** It prices a small cap relaxation in objective units, locally under regularity.
29. **Why is a 20% cap impossible for four assets?** The total cannot exceed 80%.
30. **If gross is 1.4 and net is 1, what are long and short totals?** 1.2 long and .2 short.
31. **Linearize absolute trades.** Bound auxiliary variables below by both signed changes and bound their sum.
32. **Can drift make a mandate infeasible?** Yes. Correcting breached caps can exceed the trade limit.
33. **How does risk aversion enter Markowitz?** The multiplier on half variance is positive. Increasing it discourages marginal variance.
34. **Why does a frontier omit low-return dominated portfolios?** The global minimum-variance point already meets all lower return floors.
35. **Derive tangency weights.** With unconstrained positive normalization, Cauchy–Schwarz after whitening gives direction inverse covariance times excess mean.
36. **What fails for negative excess?** Reciprocal squared Sharpe loses the sign. The positive normalization is infeasible.
37. **Why homogenize turnover?** Since w=y/t, the bound becomes norm(y−t previous) at most t times budget.
38. **How do you independently test an optimizer?** Use analytical special cases and enumerate active faces in a small universe. Check residuals.
39. **Derive portfolio volatility contributions.** Differentiate the square root of the quadratic form, multiply componentwise by weights and sum.
40. **Is inverse volatility always risk parity?** No. Unequal correlation row sums alter marginal risks. Recompute contributions.
41. **Why not clip parity weights?** Clipping changes risk budgets. Reject violations or explicitly optimize budget deviations.
42. **What if the solver says inaccurate?** Inspect scaling, conditioning and residuals. The project requires optimal status for convex allocations.

### Risk

43. **Define historical VaR.** The lower empirical quantile of losses, with positive loss sign.
44. **Why can VaR ignore catastrophic severity?** Moving mass farther beyond a fixed cutoff can leave the quantile unchanged.
45. **Give a non-subadditivity example.** Two independent losses of 1 each occurring with 4% probability have zero individual 95% VaR. Their sum loses at least 1 with probability 7.84%, so its VaR is 1.
46. **Derive Gaussian VaR.** Standardize loss with mean −m and SD s to get −m+s times the standard normal quantile.
47. **Derive Gaussian ES.** Integrate z times normal density above the cutoff using the negative density derivative, then divide by tail probability.
48. **How many observations support 99% ES with 252 days?** Only 2.52 observations of mass. An estimate can be highly unstable.
49. **How should ties enter ES?** Fill exactly the required tail probability, taking fractional mass at the threshold.
50. **What does quadrupling simulation count buy?** Approximately half the Monte Carlo standard error under independent finite-variance draws.
51. **Does a simulated quantile interval cover model uncertainty?** No. Refit simulated or bootstrapped datasets to study parameter variation.
52. **Why might square-root-of-time VaR fail?** Serial dependence, volatility shifts, nonzero drift and nonlinear compounding.
53. **How would you validate VaR forecasts?** Generate rolling predicted thresholds and inspect exception frequency and clustering. The study’s retrospective tails do not do this.
54. **Can risk contribution be negative?** A sleeve with negative weighted marginal covariance reduces aggregate volatility.

### Python, systems and modeling cases

55. **Write a vectorized return formula.** Use p.div(p.shift()).sub(1).iloc[1:] after validating quotes.
56. **Compute variance in NumPy.** Use w @ S @ w with matching ordered labels and a one-dimensional vector.
57. **Check an annualized sample SD.** Use np.std(a, ddof=1) multiplied by np.sqrt(252).
58. **Generate reproducible shocks.** Create np.random.default_rng(seed) locally. Record versions and shape.
59. **Why avoid forward filling long gaps?** It inserts artificial zero returns and alters measured dependence.
60. **What is a silent pandas alignment bug?** Multiplying misdated series can create missing rows or accidental overlap. Assert date equality.
61. **What does the API reject?** Examples include ragged return rows, duplicate labels and weights failing the unit budget. Test HTTP 422.
62. **How would you audit a saved experiment?** Retrieve config and hash, compare source and code versions, rerun and reconcile daily wealth.
63. **Why separate model code from Streamlit?** Identical functions are callable in tests, scripts and HTTP endpoints without UI state.
64. **How do you reduce simulation memory?** Generate batches and maintain sufficient statistics or quantile sketches with a documented accuracy tradeoff.
65. **A fund splits two for one overnight. What do you check?** Verify share multiplier units and whether the source is already adjusted.
66. **Two equal sleeves move +20% and zero. Gross turnover to restore equality?** Pre-trade weights 6/11 and 5/11. Gross change 1/11.
67. **Why is exact closing execution optimistic?** Sizing uses observed close weights. Pre-close orders and slippage would change fills.
68. **What if an attractive strategy collapses at 50 bp?** Quantify turnover and break-even costs. Compare less frequent trading without hiding the original result.
69. **A client asks whether the FX study beats an Indian equity fund.** The comparison lacks matched exposure, carry and an equity total-return benchmark. Obtain appropriate data first.
70. **Can a zero hurdle represent a client’s deposit alternative?** Only if explicitly appropriate. Use aligned investable cash rates and revisit excess returns.
71. **Why might a 45% cap help or hurt?** It limits concentration from noisy estimates but can force more exposure to risky sleeves.
72. **What would falsify a claim that shrinkage helps?** Specify a metric and threshold in advance. Compare paired outcomes across independent periods and report deterioration too.

## CV competency gates

| Claim | Demonstrate unaided before using it |
| --- | --- |
| Python data engineering | Load a malformed CSV, detect missing quotes and split errors, reconstruct adjusted levels, explain the index and units. |
| Linear algebra and statistics | Derive sample covariance, PSD, rank and shrinkage. Reproduce notebook 02 and explain a singular example. |
| Convex optimization | Derive budget and capped solutions, write the CVXPY constraints and check KKT signs and residuals. |
| Maximum Sharpe | Derive the scaling, handle an infeasible window and reconcile the fallback ledger. |
| Risk parity | Derive the coordinate root, implement an iteration and check contributions on correlated returns. |
| Risk modeling | Reproduce tied ES, Gaussian integration and the Monte Carlo interval. Explain why it is conditional. |
| Backtesting | Rebuild a two-trade ledger from scratch including entry, drift, fee timing and a future perturbation test. |
| Research | Reproduce all comparison rows, explain the benchmark and unfavorable regimes, distinguish exploratory analysis from confirmation. |
| API and SQL | Implement a validated endpoint, test invalid requests and query a saved study by its parameter set. |
| Deployment | Build and run the containers yourself and check both services before claiming Docker deployment. |

Do not claim sole authorship, live trading, investment alpha or production deployment. Keep a log of the tests and modifications you personally performed.
