# Does an estimated optimum survive implementation costs?

**QuantEdge research note · 17 December 2026**

Historical INR spot study and separate synthetic replication

## Executive finding

In 2,306 common out-of-sample sessions, diagonal shrinkage cut cumulative traded value by about 34% relative to sample minimum variance, with only a 0.032 percentage point difference in annual volatility. A policy targeting maximum estimated Sharpe had the highest full-period growth among the five strategies. It also had the heaviest trading and a lower realized Sharpe than holding USD. At 50 bp its annualized growth dropped to 1.95%.

These observations describe one historical panel and cost convention. They offer little evidence about the sign of future excess returns. The universe, missing carry and choice of benchmark materially limit interpretation.

## Design and provenance

Source © [European Central Bank](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html). We converted ECB euro reference rates to INR per EUR, JPY, GBP, CHF and USD, then calculated daily changes. The [data register](HISTORICAL.md) describes modifications, terms and calendar checks. The ten complete calendar years 2016–2025 supply 2,560 dates. USD is reserved as a liquid single-currency comparison. A four-currency equal allocation is the within-universe baseline. These exposures share rupee risk. Neither benchmark isolates investment skill.

We used one 252-session lookback, one execution delay and a 21-session trading interval. The strategy is long-only with net and gross exposure one and an individual ceiling of 100%. This differs from the 45% ceiling in the original synthetic report. Each dollar of absolute traded value costs 10 bp, including initial purchases. Fees reduce wealth proportionally before the next return. The benchmark is frictionless. Annual nominal hurdle is zero. Results annualize by 252 observations even though the ECB publication calendar varies. See [math](MATH.md) for the formulas.

Sample uses unshrunk minimum variance. Shrink uses 25% diagonal shrinkage. Parity solves equal volatility contributions with the same shrinkage. SharpeMix uses sample means and the shrunk covariance. When the feasible excess-return ceiling is effectively nonpositive, it uses minimum variance. This happened on 4 of 110 historical decisions. The mixed rule must be judged as implemented. No negative-Sharpe solution is claimed.

## Historical results

Full evaluation from 28 December 2016 to 31 December 2025. Growth, volatility and signed maximum drawdown are percentages. Gross turnover is cumulative in units of contemporaneous capital. VaR and ES are empirical one-session 95% losses in percent of capital **on realized net returns**. They are retrospective summaries, not daily forecasts.

| Portfolio | CAGR % | Vol % | Sharpe | Sortino | DD % | Traded × | VaR % | ES % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Equal | 3.69 | 6.94 | .557 | .859 | −12.50 | 2.02 | .632 | .872 |
| Sample | 3.99 | 6.88 | .603 | .926 | −16.04 | 15.99 | .631 | .871 |
| Shrink | 4.05 | 6.85 | .613 | .942 | −14.80 | 10.50 | .621 | .867 |
| SharpeMix | 4.14 | 7.49 | .579 | .885 | −11.15 | 48.50 | .702 | .947 |
| Parity | 3.83 | 6.89 | .580 | .893 | −12.87 | 3.27 | .626 | .869 |
| USD | 3.09 | 4.83 | .654 | .999 | −8.12 | 0 | .454 | .661 |

Minimum variance minimizes a fitted one-period quadratic objective inside a restricted universe. Its realized drawdown can exceed that of equal weighting. USD is outside the feasible set, so the optimizer cannot select it. A common INR component limits cross-currency diversification.

### Chronological checks

The first half of earned sessions is exploratory (through 2 July 2021), the following quarter is validation (5 July 2021–26 September 2023) and the remaining 577 observations form the final block (27 September 2023–31 December 2025). Estimation uses rolling past observations across boundaries. Wealth statistics restart at each boundary but holdings continue without artificial entry fees. No model is chosen by ranking the final block. All variants are disclosed. The split is retrospective, not a prospectively locked trial.

Sample CAGR was 5.05%, −1.64% and 7.74% across the three blocks. The negative validation result cautions against extrapolating the final gains. In the final block Shrink earned 7.85% CAGR and 1.175 Sharpe versus SharpeMix at 5.96% and .887, Equal at 6.83% and .984, Parity at 7.15% and 1.048, Sample at 7.74% and 1.156 and USD at 3.39% and 1.064. See [all rows](../results/historical/metrics.csv).

### Sensitivities

Each change below is made independently with the same evaluation dates. The shorter lookback discards early training rows. Changing trading frequency changes both sampling and holding length. Pulling means halfway toward their contemporaneous cross-sectional average and replacing covariance with its diagonal are estimation perturbations. They do not reveal true parameter errors.

| Change | Shrink CAGR | SharpeMix CAGR | SharpeMix gross traded |
|---|---:|---:|---:|
| Base | 4.05% | 4.14% | 48.50× |
| 126-session window | 4.11% | 2.93% | 69.93× |
| Rebalance every 63 sessions | 4.01% | 4.44% | 24.59× |
| Zero fees | 4.17% | 4.70% | 48.50× |
| 50 bp fees | 3.57% | 1.95% | 48.50× |
| 45% cap | 4.08% | 3.71% | 30.63× |
| 50% mean pull | unaffected by means | 3.73% | 51.95× |

Fully diagonal covariance produced 4.08% growth and 4.68× turnover for minimum variance. Risk parity was tested with the shared long-only mandate. Imposing a cap can make exact parity infeasible, so the cap experiment targets the return and variance optimizers. Equal weights satisfy the 45% ceiling by construction.

### Volatility states

At each earned session compare the 21-session USD return standard deviation with the 252-session value, both ending two observations earlier. Elevated volatility accounts for 879 days and the remaining state for 1,427. SharpeMix's average annualized arithmetic return was 2.07% in elevated periods versus 5.73% otherwise. Its one-day ES increased from .846% to 1.089%. Shrink ES rose from .781% to 1.000%. These are conditional averages of scattered days. No discontinuous wealth curve is compounded. See [state statistics](../results/historical/states.csv).

## Separate synthetic experiment

The artificial factor model uses seed 410 and includes an imposed stress interval. For 1,259 evaluation sessions, with the same uncapped base policy as above, sample minimum variance earned 2.72% CAGR, Shrink 2.66%, Equal −1.18%, SharpeMix 1.43%, Parity 1.14% and the synthetic benchmark −4.46%. Sample Sharpe .670 exceeded Shrink .658. The sign of the growth comparison is reversed relative to the historical currency experiment. The synthetic process has different exposures and is not a second market sample. [Detailed results](../results/synthetic/metrics.csv) include the separate Cap45 scenario that matches the original report.

## Interpretation and reproducibility

Optimizing a noisy mean vector can turn small relative errors into large trades, especially when return estimates are near zero. Covariance errors change effective concentration. A numerically exact solution cannot anticipate a regime change or eliminate costs. No statistical significance, executable FX performance or domestic multi-asset evidence is claimed. Before taking a new claim to an independent period, freeze a metric, cost model, matched cash hurdle and universe. Evaluate paired return differences with dependence-aware uncertainty.

Run `python compare.py historical`, `python compare.py synthetic`, then `python verify_results.py`. Base daily series and first-earned trade ledgers are in the corresponding results folders. Sensitivities are re-estimated from source data on each run. The original constrained synthetic replication remains in report.py and audit.py.
