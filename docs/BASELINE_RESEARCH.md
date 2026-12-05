# Technical research report

## 1. Motivation and source interpretation

The public 2016 filing describes long-horizon stock selection, intermediate relative-value trades including corporate-action spreads, and short-horizon event opportunities. It also describes a separate yield-oriented, lower-volatility global equity strategy. The 2022 filing describes a multi-asset risk framework with a neutral budget of 40% equity, 40% fixed income and 20% inflation risk.

Sources:
- SEC, PanAgora Diversified Arbitrage Yield Fund, December 2016: https://www.sec.gov/Archives/edgar/data/890540/000113542816001906/pangora-485bpos.txt
- SEC, Brighthouse Funds Trust I, April 2022: https://www.sec.gov/Archives/edgar/data/1126087/000119312522124316/d298904d485bpos.htm

Risk budgeting is a risk allocation method, not inherently an alpha source. The covariance matrix identifies estimated volatility contributions; returns, implementation frictions and actual arbitrage opportunities require additional data.

## 2. Mathematical formulation

Let w be the asset weights and Sigma the annualized covariance matrix. Portfolio volatility is sqrt(w' Sigma w). Its marginal contribution from asset i is (Sigma w)_i / volatility; component contribution is w_i times marginal contribution. The normalized risk contribution is

    RC_i = w_i (Sigma w)_i / (w' Sigma w).

Euler's identity gives sum(RC_i)=1 for nonzero volatility. We use 252-day sample covariance with 20% shrinkage toward its diagonal and a small positive diagonal regularizer. This is fixed shrinkage, not an estimated Ledoit-Wolf intensity.

We solve a convex risk-budgeting objective for positive x:

    minimize 0.5 x' Sigma x - sum_i b_i log(x_i).

The first-order condition is x_i (Sigma x)_i = b_i. Normalize x by its sum to get capital weights. Code solves the equivalent scaled correlation problem for conditioning, then verifies risk residual below 1e-4. The 40/40/20 bucket budgets are divided equally across proxies within each bucket. ERC instead equalizes all eight asset contributions; these are not equivalent.

For the simulated equity sleeve, rank dividend characteristics positively and trailing 63-day volatility negatively, retain two names from each of six synthetic sectors, and solve ERC on the selected companies. Sector representation is enforced, but sector and country risk budgets are NOT jointly optimized. Equal company RC need not imply equal sector RC when group sizes differ.

## 3. Overlay design and controls

Three signals use prior prices only: cumulative 12-month momentum excluding the most recent month; negative 63-day return; and negative five-day return. Normalize each by trailing volatility. Allocate equal long and short gross within ranked groups and average the three vectors. These are relative-value hypotheses, not verified arbitrage trades or contractual convergences.

In the observed experiment the overlay ranks sector ETFs across one group; in simulation it ranks within six sectors. Net initial dollar exposure is zero, but beta and factor exposure remain and holdings drift between rebalances. The signals are recomputed every 21 days; historical lookback is not a guaranteed holding period.

Target leverage is min(2, 0.10 / estimated portfolio volatility). The observed combined portfolio adds 0.45 times the dollar-neutral overlay to the volatility-target core, limits gross exposure to 2 at rebalances, and halves exposure when prior NAV is more than 15% below its high water mark. The trigger is checked at rebalance, not continuously. Combined volatility is not explicitly re-targeted. In simulation the combined weights instead allocate 70% of the scaled core and 30% of the screened equity sleeve alongside the overlay.

## 4. Backtest and cost model

All decisions use returns through the prior session; same-day return is applied after weights are set. The model uses gross turnover (sum absolute changes in weights), multiplied by 5 bp. Holdings drift after each daily return, so rebalance turnover is measured against actual modeled holdings. Borrow fee is 150 bp annualized on short notional, while positive net financed exposure pays the prior bill rate plus 50 bp (simulation: fixed 4%). Cash earns zero. Assumptions omit collateral rebates, margin calls, market impact, taxes, stock locate failures and forced liquidations. Gross cap applies at rebalance only.

Benchmarks include 60/40, equal weight, inverse volatility, ERC, filing-inspired risk budget, volatility targeting, overlay alone, and ablations. The 60/40 benchmark uses 40/15/5 equity proxy allocations and 30/10 bond allocations. The observed no-overlay ablation is intentionally identical to the volatility-target benchmark.

Metrics use geometric CAGR, annualized daily volatility, annualized mean divided by volatility (zero-cash Sharpe-like ratio), maximum drawdown and empirical daily 95% ES. A conventional excess-return Sharpe would require an explicit cash benchmark. Crisis-window returns are computed on the actual in-window daily observations. The post-2019 slice is retrospective, not a preregistered holdout. Bootstrap uses circular 21-session blocks, paired across portfolios, and 2,000 replications in the observed sample; it assumes approximate stationarity and is not a guarantee of future performance.

## 5. Findings

The observed ERC solution improved volatility (6.85% versus 11.29%) and maximum drawdown (-18.33% versus -33.43%) relative to 60/40, at the expense of CAGR (4.85% versus 7.00%). The 40/40/20 risk budget was similar but not superior to ERC. Scaling the filing-inspired budget to 10% estimated volatility produced realized 10.99%, illustrating model lag and estimation risk.

The combined strategy achieved 5.38% CAGR and a 24.02% maximum drawdown, versus 6.16% and 30.02% for the volatility-targeted core. Overlay-only CAGR was -0.59%; the bootstrap interval for combined-minus-core includes zero and the point estimate is negative. The no-control combined ablation (5.74% CAGR, -28.97% drawdown) suggests drawdown scaling reduced realized losses but also reduced compound returns.

The simulation is deliberately difficult; its base case does not demonstrate alpha. The combined strategy loses capital over the simulated path, and the sensitivity grid tests how modeled transaction costs and covariance shrinkage change the outcome. This is useful evidence about failure modes under the assumed process, not external validation.

## 6. Strengths and limitations

Strengths: explicit risk budget residual checks; causal signal timing; drift-aware turnover; two separate evidence types; comparative benchmarks; net implementation costs; crisis and regime attribution; transparent negative result and dependence-aware uncertainty estimate.

Limitations: proxy universe is fixed retrospectively, adjusted prices are third-party, and no point-in-time company data or historical membership is available. No observed dividend screen or cross-country risk neutrality. No actual corporate-action deal terms, event timestamps, bid/ask, futures rolls or swap funding. No formal multi-level constrained risk parity. No independent replication, genuine untouched holdout, multiple-testing adjustment or robust out-of-sample parameter selection. Endogenous drawdown scaling can be procyclical and prevent recovery. Linear costs understate crowded trades. Correlations may rise sharply in inflation regimes.

## 7. Research extensions

1. Build a point-in-time global equity universe with historical dividends, delisting returns, industry and domicile. Optimize country/sector risk budgets with constrained nonlinear optimization; diagnose infeasible budgets.
2. Replace ETF ranking proxies with announcement-stamped merger and dual-share-class spreads; estimate completion probability, break price, carry, borrow and legal-event timing.
3. Use futures total returns and collateral with actual rolls, margin requirements, financing curves and liquidity limits.
4. Compare shrinkage, exponentially weighted covariance, factor covariance and stressed correlation matrices. Test target-volatility overshoot and turnover constraints with nested walk-forward selection.
5. Use publication-lagged CPI and activity indicators or real-time vintages for observed growth/inflation regime attribution; distinguish ex-ante decisions from ex-post labels.
6. Conduct independent vendor validation, preregister a holdout, and use multiple-testing corrections before making an investment claim.

This is educational independent research, not investment advice or a representation of proprietary PanAgora strategies.
