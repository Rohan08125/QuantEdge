# QuantEdge project audit · 17 December 2026

## Scope and standard of evidence

The review covered the original Python library, interfaces, input and generation code, notebooks added in this extension, test fixtures, synthetic panel, dependency pins, Streamlit settings, SQL persistence, Docker and CI configuration, README and mathematical notes. The plan is recorded in PLAN.md. The second implementation checks are independent computational routes created with the same AI assistance. This is not external assurance or professional certification.

Critical means a demonstrated invalid published result, data leakage or materially unsafe behavior. Major means a calculation can fail or mislead on plausible inputs. Minor means an edge case, validation weakness or documentation issue with limited effect on existing runs.

## Findings and repairs

| Severity | Observation | Action and evidence |
| --- | --- | --- |
| Critical | No confirmed critical defect in the evaluated runs. | Independent replay checks the ledger dates and realized results. No claim of exhaustive proof. |
| Major | Direct library callers could pass incomplete columns to pairwise covariance or incomplete backtests. Pairwise estimates can lose the common Gram interpretation and missing returns can contaminate wealth. | Validate finite complete inputs in moments, metrics and backtest. Reject nonpositive gross observations in the backtest. See test_invalid_inputs. |
| Major | Equal weight unnecessarily failed on constant or perfectly collinear panels because it passed through the same positive-definiteness gate as optimized weights. | Compute 1/n directly, then enforce constraints. Zero-volatility API contributions become null. Risk-dependent optimizers still reject singular inputs. |
| Major | A sufficiently large trade after leveraged drift could consume all capital through fees while the gross return remained positive. | Stop explicitly if the proportional fee reaches one. High leverage still requires more detailed financing and liquidation logic. |
| Minor | Floating-point noise in constant returns could yield a huge finite Sharpe. | Report missing for annual volatility at or below 1e−14. |
| Minor | Only solver-space residuals were checked. Some degenerate quantiles and negative turnover budgets were not validated explicitly. | Verify normalized budget, bounds, gross, target and turnover. Validate loss inputs and trade limits. |
| Minor | Notebook verification encountered Windows output encoding and an identity test expected exact zero after log addition. | Force UTF-8 output and use absolute tolerance 1e−14 for the 1.39e−17 cancellation residual. |

The initial concern about stale holdings was not confirmed. At the start of earned row i the simulator has already drifted through i−1. The test reconstructs this drift before the second trade and changes future observations to confirm earlier decisions are unchanged. Signals use data ending at i−2. Trade sizing can observe i−1 holdings. Exact closing fills remain an assumption.

## Evidence by component

| Component | Independent check |
| --- | --- |
| Simple and log returns | Hand-specified 100 → 110 → 99 path and telescoping logs. Split and cash reinvestment fixture. |
| Mean, variance, correlation | Reconstruct centered cross-products and diagonal normalization. Compare direct portfolio mean and sample variance with linear and quadratic forms. |
| Tangency and minimum variance | Solve linear systems using excess means including a nonzero rate and a unit vector. Compare diagonal and constrained examples. audit.py enumerates active sets across all 60 constrained synthetic windows. |
| Constraints and convergence | Require optimal CVXPY status, residuals within 1e−6, normalized postchecks and verified feasible ceiling. Check gross 1.2, caps, turnover, deliberately infeasible windows and full sample fallbacks. Equal risk budget iteration limits relative unnormalized equation error to 1e−9. |
| Frontier | Derive each two-asset weight from target mean and recalculate variance independently. Test monotonicity. The plotted endpoint is slightly inside the LP ceiling for numerical stability. |
| Tail modeling | Compare Gaussian VaR to a known quantile, ES to numerical quadrature, Monte Carlo estimates to absolute tolerances with fixed seed, empirical ES to sorted fractional mass including ties. |
| Performance | Independently compound annual growth, peak losses, sample SD and downside deviation. Verify rf/252, 252-session scaling, initial wealth peak and OLS beta on controlled returns. |
| Accounting | Rebuild every base trade using endpoint level ratios, no daily weight recursion. Verify entry, drift, fee multiplication and all daily returns within 1e−8 using rounded CSVs. |
| Benchmark | Check aligned dates and matching USD or synthetic Market returns against input levels. The benchmark is frictionless and cannot be selected inside the comparison universe. |
| Interfaces | FastAPI ASGI requests cover valid and rejected payloads. Streamlit AppTest checks the default run. SQLite archive exercised in a temporary file. |

## Executed checks

- Python 3.12 project environment, pinned dependencies. All 19 pytest cases passed in 113.88 seconds in the recorded full rerun. No package conflicts in the installed environment.
- compare.py historical and synthetic ran separately. verify_results.py independently verified historical 2,306 sessions and 550 decisions, synthetic 1,259 sessions and 300 decisions. Five strategies contribute decisions, the benchmark contributes no trades. It also checked the seven base performance and tail summaries per series. Sensitivity paths are regenerated on demand rather than independently replayed.
- check_notebooks.py ran all Python cells and assertions in ten separate namespaces. This included Plotly figure construction. The check does not validate browser rendering or execute a Jupyter kernel.
- Docker configuration was reviewed. Docker was unavailable locally and no hosted workflow result is asserted. The historical run used frozen local data. No live execution was performed.

## Remaining risks

The complete-panel assumption excludes changing membership and zero recoveries. The dashboard's optional carry-forward can suppress measured volatility. The zero hurdle, fixed 252 factor, synchronous closes and exact fractional fills constrain interpretation. Historical reference rates exclude carry. Constant-weight normal simulations omit jumps, estimation uncertainty and clustered volatility. There is no rolling VaR exception study, statistical significance claim or prospectively untouched future validation. A solver tolerance is not a confidence interval. The risk parity implementation checks exact budget feasibility and does not solve a constrained approximation. See [report](RESEARCH_REPORT.md) and [data register](HISTORICAL.md).

## Authorship and resume use

The student specified objectives and context. AI assistance produced application extensions, numerical checks, research scripts, documentation and study drafts. Code execution here demonstrates reproducibility on this machine. It does not establish the student's individual mastery or an external review. Record personal reruns, derivations and changes in a separate log. Follow [competency gates](INTERVIEW_MASTER_GUIDE.md) before making interview claims.

**Current portfolio description**

“QuantEdge — AI-assisted Python portfolio research project comparing five allocation policies against a benchmark across 2,306 out-of-sample INR spot observations, with transaction costs, volatility-state analysis and independently reconstructed trade accounting.”

**Use after personally reproducing the work**

“Reproduced a rolling portfolio study with CVXPY and NumPy, reconciled 550 historical allocation decisions against independent ledger calculations, and evaluated sensitivity to lookback, costs, caps and estimator assumptions.”

Do not present synthetic growth as historical performance, attribute the work to an employer, claim independent authorship of generated code, or suggest deployed investment performance.
