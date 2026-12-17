# QuantEdge

**Quantitative portfolio optimization, walk-forward backtesting and financial risk analytics**

How much of an optimizer’s advantage survives estimation error and trading costs? QuantEdge compares five allocation policies using the same decision dates, measures turnover from drifted holdings and independently reconstructs net wealth from the trade ledger. The Python library powers an offline research workflow, a Streamlit dashboard and a FastAPI service.

[Research report](docs/RESEARCH_REPORT.md) · [Mathematical derivations](docs/MATH.md) · [Audit](docs/PROJECT_AUDIT.md) · [Notebooks](notebooks/) · [License](LICENSE)

![Streamlit performance view showing net wealth and benchmark comparisons on the synthetic panel](docs/images/performance.png)

*Dashboard capture using the synthetic demonstration panel. Historical results below come from a separate run.*

## Historical study · INR currency exposure

We converted [European Central Bank reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) into INR per EUR, JPY, GBP, CHF and USD. This measures spot changes without interest or executable fills. USD is held out as benchmark. The study covers 2,306 earned sessions from 28 December 2016 to 31 December 2025. Initial purchases and gross trades cost 10 bp. Each strategy uses long-only weights with a 100% ceiling.

| Policy | CAGR | Volatility | Sharpe | Gross traded |
| --- | ---: | ---: | ---: | ---: |
| Equal | 3.69% | 6.94% | .557 | 2.02× |
| Minimum variance, sample | 3.99% | 6.88% | .603 | 15.99× |
| Minimum variance, 25% shrinkage | 4.05% | 6.85% | .613 | 10.50× |
| Maximum Sharpe with four fallback decisions | 4.14% | 7.49% | .579 | 48.50× |
| Risk parity | 3.83% | 6.89% | .580 | 3.27× |
| USD in INR | 3.09% | 4.83% | .654 | 0 |

**Why USD had the highest realized Sharpe.** At a zero hurdle, Sharpe divides annualized arithmetic mean by annualized volatility. USD returned 3.16% on this measure with 4.83% volatility. Shrunk minimum variance returned 4.20% with 6.85% volatility. USD’s lower volatility more than offset its lower mean. The benchmark incurred no trading fees and was outside the feasible portfolio. All four sleeves also shared INR exposure. A fitted optimum within that universe cannot guarantee a higher realized ratio than USD.

**Turnover and costs.** Shrinkage reduced cumulative gross turnover by about 34% relative to sample minimum variance. Realized volatility changed by only 0.032 percentage points. The maximum-Sharpe policy switched to minimum variance on four dates when no positive estimated excess return was feasible. Its high turnover made its CAGR particularly sensitive to the fee per dollar traded.

| Annualized growth | 0 bp | 10 bp | 50 bp |
| --- | ---: | ---: | ---: |
| Minimum variance with shrinkage | 4.17% | 4.05% | 3.57% |
| Maximum Sharpe with fallback | 4.70% | 4.14% | 1.95% |

Sample minimum variance lost 1.64% annualized in validation. [All sensitivity and chronological results](results/historical/metrics.csv) include the unfavorable cases. The split is retrospective and the final block is descriptive.

**Scope.** The ECB rates are indicative reference observations, not executable trading prices. The study excludes currency interest income, financing costs, variable spreads and market impact. It measures INR-denominated currency changes only. See the [data register and instructions for authorized imports](docs/HISTORICAL.md).

[Research report](docs/RESEARCH_REPORT.md) · [Technical audit and CV wording](docs/PROJECT_AUDIT.md) · [Learning guide](docs/LEARNING_GUIDE.md) · [10 notebooks](notebooks/) · [72 interview questions](docs/INTERVIEW_MASTER_GUIDE.md)

## Run locally

Use Python 3.12. From the project root on Windows PowerShell, create the environment and install the pinned dependencies once.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run dashboard.py
```

Open [Portfolio lab](http://localhost:8501). Start the API separately if needed.

```powershell
.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

On macOS or Linux use `.venv/bin/python` in place of the Windows executable. After installation the dashboard, API calculations, tests and research scripts run without internet access. The dashboard imports the library directly and works with the API stopped.

Alternatively run `docker compose up --build`. Both ports bind to localhost. The dashboard's named volume persists saved studies. Run `docker compose down` to stop. The initial image build requires package access.

## Reproduce both studies

From an activated environment run

```bash
python -m pytest -q
python compare.py historical
python compare.py synthetic
python verify_results.py
python check_notebooks.py
python report.py
python audit.py
```

The two comparison commands write separate folders under results. They can take several minutes. The verification script independently rebuilds the saved base paths and summary statistics. Notebook checks execute Python cells without a browser. For interactive work install JupyterLab and ipykernel in the project environment with `python -m pip install jupyterlab ipykernel`, then run `python -m jupyter lab notebooks`. Use notebooks 01–08 for synthetic exercises and 09–10 for history. In Streamlit upload data/ecb_inr.csv, select USD and set the ceiling to 100% to match historical base constraints. Risk parity is available in the comparison script and API. The Docker image targets the dashboard, API and synthetic tests. Run the full research workflow from the checkout.

## Original synthetic experiment · 45% cap

The included [synthetic panel](synthetic.csv) has 1,513 weekday levels. Regenerate with `python generate.py` using seed 410. The factor process includes a deliberately adverse regime. See the [data contract](docs/DATA.md) for permitted historical imports, trading calendars, corporate actions and survivorship limitations.

Each strategy starts with unit capital. Estimate on 252 daily simple returns and execute at the next close. Rebalance every 21 sessions with drift between trades. Charge 10 bp per dollar of gross trading including purchases at inception. Long-only minimum variance has a 45% position cap, no turnover ceiling and 100% gross exposure. The annual risk-free rate is zero. The independent equal-weight control pays the same cost rate. Market is a frictionless synthetic benchmark.

### Measured results

Out-of-sample return dates run from 22 December 2020 through 17 October 2025, with 1,259 observations and 60 allocation dates. Drawdown is signed. Traded is cumulative gross traded value in units of contemporaneous capital.

| Portfolio | CAGR | Annual volatility | Sharpe | Sortino | Max drawdown | Beta | Traded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Minimum variance, 25% shrinkage | 2.220% | 4.827% | 0.479 | 0.691 | −8.477% | 0.176 | 3.031× |
| Minimum variance, sample covariance | 2.337% | 4.824% | 0.503 | 0.726 | −8.465% | 0.163 | 3.332× |
| Equal weight | −1.184% | 8.929% | −0.089 | −0.123 | −19.040% | 0.511 | 2.690× |
| Market | −4.459% | 14.846% | −0.233 | −0.322 | −30.370% | 1.000 | 0 |

Shrinkage reduced total trading by roughly 9% here. Realized volatility was almost identical, and annualized growth was about 12 basis points lower. Both minimum-variance portfolios had much lower market sensitivity than equal weighting in a falling synthetic market. This single path cannot establish superiority or predict investment performance.

The independent replication in [audit.py](audit.py) uses only NumPy and pandas. It enumerates free, zero and capped positions, solves each feasible face by linear algebra and holds each sleeve across a full block. This is exponential in asset count and intended for the small reference case. The test compares all 60 weight vectors and every daily return with the convex solver and daily accounting engine.

### Tail estimates

One-session losses at 95% confidence for the **fresh** minimum-variance target using the last 252 observations and 25% shrinkage, with 10,000 draws and seed 42.

| Estimator | VaR | CVaR |
| --- | ---: | ---: |
| Historical | 0.4718% | 0.5952% |
| Gaussian formula | 0.4261% | 0.5399% |
| Gaussian simulation | 0.4341% | 0.5479% |

The analytical VaR lies inside the approximate 95% Monte Carlo interval of 0.4228% to 0.4454%. That checks sampling accuracy under the specified model. The historical distribution gives a higher tail estimate.

## Portfolio mathematics and risk analytics

For annualized arithmetic means $\mu$, covariance $\Sigma$ and fully invested weights $w$, portfolio mean is $w^\top\mu$ and variance is $w^\top\Sigma w$. The constrained frontier minimizes variance at increasing return floors. Markowitz utility maximizes $w^\top\mu-\gamma w^\top\Sigma w/2$. A positive-excess transformation permits convex Sharpe optimization. The solver checks position bounds, gross exposure and optional turnover. Equal risk budgets use a separate positive coordinate solve.

The risk module compares empirical, Gaussian and simulated VaR and expected shortfall. It reports volatility contributions, drawdowns, benchmark beta, Sharpe and Sortino ratios. Simulation intervals quantify sampling uncertainty with fixed parameters. They exclude model error.

![Actual synthetic dashboard showing target weights and the efficient frontier](docs/images/allocation.png)

## Explore the application

1. Choose the universe and benchmark or import adjusted price levels. Tune bounds, gross exposure, rolling window, risk aversion, costs and covariance shrinkage.
2. Inspect net wealth, drawdown and the downloadable trade audit. The dashboard offers an explicitly labeled minimum-variance fallback for infeasible maximum-Sharpe rebalances. Disable it for strict evaluation. The API and fresh target remain strict.
3. Compare the latest fresh allocation with its constrained frontier and review volatility contributions. The turnover limit applies to later backtest trades only.
4. Compare one-day historical, Gaussian and Monte Carlo losses. Edit per-asset shocks or vary the projection horizon. The projection assumes constant weights, independent Gaussian returns and no fees.
5. Save the study summary to SQLite. The local database defaults to `research.sqlite` or the path in `QUANTEDGE_DB`. It stores identifiers, a return-panel hash, parameters and results. Retain the original CSV to reproduce a study.

```sql
SELECT id, created, json_extract(config, '$.policy.shrink') AS shrinkage,
       json_extract(results, '$.Strategy.Sharpe') AS sharpe
FROM studies ORDER BY id DESC;
```

## REST API

Use [interactive API docs](http://localhost:8000/docs) or this Python example with a running server. Inputs are chronological daily decimal returns. The rows below are a synthetic interface example only.

```python
import httpx

base = "http://127.0.0.1:8000"
panel = dict(assets=["A", "B"], returns=[[.01, .02], [-.01, .01], [.02, -.01], [.01, .01]])
allocation = httpx.post(base+"/optimize", json={**panel, "cap": .8}).raise_for_status().json()
weights = [allocation["weights"][a] for a in panel["assets"]]
losses = httpx.post(base+"/risk", json={**panel, "weights": weights, "alpha": .95,
                                      "shocks": [-.12, -.04]}).raise_for_status().json()
print(allocation, losses["daily_losses"])
```

`GET /health` checks availability. The optimization methods are `Minimum variance`, `Mean variance`, `Maximum Sharpe`, `Risk parity` and `Equal weight`. Supply previous weights in asset order for turnover limits. Returns, rates, losses and weights use decimals. Undefined mandates or invalid inputs produce HTTP 422. These local research interfaces have no user authentication. Keep them on a trusted machine.

## Architecture

```mermaid
flowchart LR
    CSV[Adjusted CSV or synthetic panel] --> V[Calendar and quote validation]
    V --> R[Simple and log returns]
    R --> M[NumPy and pandas estimators]
    API[FastAPI return panels] --> M
    M --> O[CVXPY and Clarabel]
    M --> T[SciPy tails and NumPy paths]
    O --> B[Rolling engine and statsmodels beta]
    B --> DB[(SQLite summaries)]
    B --> UI[Streamlit and Plotly]
    T --> UI
    O --> UI
    O --> API
    T --> API
```

```mermaid
sequenceDiagram
    participant W as Rolling window
    participant S as Solver
    participant L as Ledger
    W->>S: Observations through close i minus 2
    L->>S: Drifted holdings at execution
    S->>L: Trade at close i minus 1 and deduct fees
    L->>L: Earn return i then drift weights
    L->>W: Advance to next rebalance
```

[Mathematical derivations](docs/MATH.md) · [Data and limitations](docs/DATA.md) · [Interview guide](docs/INTERVIEW.md) · [Implementation plan](PLAN.md)

## Attribution and scope

The [MIT License](LICENSE) applies to original project software. The [dependency pins](requirements.txt) reference separately licensed packages. NumPy, pandas, SciPy and statsmodels use BSD-family terms with additional bundled notices. CVXPY, Clarabel and Streamlit use Apache-2.0. Plotly, FastAPI and pytest use MIT. Transitive packages retain their own terms, including certifi under MPL-2.0. Dependency binaries are not bundled in the source tree.

Source © European Central Bank. [Reference rates are available free from the ECB](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) under its [reuse conditions](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html). The filtered, converted [INR panel](data/ecb_inr.csv) and derived analyses are identified in the [provenance record](docs/HISTORICAL.md). The source-code license does not relicense ECB material.

AI assisted with implementation, documentation, tests and numerical checks. The [audit](docs/PROJECT_AUDIT.md) describes their scope. QuantEdge is a research and teaching project with no brokerage integration or live trading.
