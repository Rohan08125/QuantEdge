# Interview prompts

**How would you defend the experiment?** Start with the information set. Show the ledger's last input and execution dates, then the first earned return. Perturb future observations and show unchanged prior decisions. Discuss why an out-of-sample result can still be biased by choosing parameters after viewing the whole experiment.

**Why might equal weighting win?** Optimizers amplify noise in means and low-variance directions. Equal weighting avoids estimation and may trade less. Separate the impact of allocation from fees by rerunning at zero cost. Compare risk at similar exposures before drawing conclusions.

**How would you check a solver?** Derive the budget-only solution on paper. For two uncorrelated assets with variance ratio 1 to 4, minimum variance assigns 80% to the first. Add an active cap and inspect primal residuals. A zero turnover limit can conflict with bounds after drift.

**Can volatility contribution be negative?** Yes. Marginal covariance and the position sign both matter. A hedge can reduce total volatility. Sum the contributions and recover portfolio volatility.

**What does a 99% VaR miss?** Loss severity beyond the cutoff. With 252 observations the worst 1% has only 2.52 observations of probability mass. Stress correlated shocks, report expected shortfall and investigate clustering of exceedances on independent data.

**Why could the Monte Carlo estimate agree perfectly and still be wrong?** The analytic and numerical methods share assumptions. Agreement checks implementation. Calibration needs held-out realized losses, coverage and independence tests, and a larger sample for rare events.

**What changes for a real historical study?** Acquire point-in-time constituents, delistings, effective corporate action dates, compatible benchmark total returns, common currency conversion and exchange-specific calendars. Specify a mandate before evaluation. Use nested rolling validation and a final untouched period. Model trading capacity and financing before discussing deployability.
