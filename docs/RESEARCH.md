# Risk-Parity Portfolio Construction with Statistical Arbitrage Overlay

## Version 2: historical equity and statistical arbitrage extension

The original study employed sector momentum/reversal proxies and a synthetic company screen. This extension replaces them as the main research evidence with an observed ETF cointegration study and an observed NSE dividend/low-volatility study. The original price-rank and simulation experiments remain as explicitly labeled ancillary research, not evidence for the new strategy.

### Data and scope

The USD experiment uses 23 ETFs (the original eight core instruments plus fifteen complementary ETFs) from the original checksum-pinned market snapshot. The twelve economically motivated candidate pairs are explicitly listed in statarb.py before any trading, but chosen retrospectively; no assertion of a preregistered universe is made.

The INR experiment uses twenty actual NSE equities across five research-defined sectors, downloaded from https://github.com/aswinv90/indian-market-historical-data at immutable commit be7951a266fecefaa28d7b8d3be3d22b329ea8a1. Exact per-file URLs and SHA-256 values are in equity_manifest.json. No raw third-party market data is redistributed. Only dates through December 2025 are used.

The twenty stocks are a fixed, retrospectively selected surviving universe. Event-date dividends are lagged correctly, but the source is a later historical snapshot, not an audited vintage-preserved database. Split-normalized close and dividends are assumed to use a consistent per-share basis per the provider schema; not independently validated against corporate action notices. Consequently this is a historical/as-of signal construction study, **not** a survivorship-free point-in-time constituent research dataset. INR and USD portfolios are reported separately; no implicit currency conversion or aggregation.

### Dividend and low-volatility equity selection

The trailing dividend yield at decision date t is the sum of dividend events in the preceding 365 calendar days through t-1, divided by the close at t-1. No current dividend yield, future announcements, or future payouts are used. Returns come from adjusted close and dividends are not added again. Zero-volume rows are excluded; common trading dates are retained. Trailing 63-session annualized volatility is ranked in the opposite direction. The composite is the sum of the dividend percentile rank and negative volatility percentile rank; select the top two per sector, then minimize the same convex risk-budgeting objective used in the core on these ten stocks. Compare equal weight, all-stock ERC, dividend-only ERC, low-volatility-only ERC and combined screen ERC. The equal number per group and equal selected-company risk budgets imply 20% ex-ante risk contribution from each research sector; country diversification is not tested (India only).

### Statistical arbitrage

For each candidate (i,j), estimate on 252 prior log adjusted closes:

    log(P_i,t) = alpha + beta log(P_j,t) + epsilon_t

Use Engle-Granger cointegration p-values (appropriate residual-based nonstandard critical values), then Benjamini-Hochberg false discovery rate adjustment across the twelve candidates at each monthly refit. The ordinary residual ADF statistic is archived as a diagnostic, not used as an ordinary p-value. Require q <= 0.10, positive hedge ratio between 0.1 and 5, and estimated mean-reversion half-life between 2 and 63 trading days. For residual AR(1), half-life = -log(2)/log(phi), when 0 < phi < 1. Cointegration is conditional on the usual I(1) assumption; this implementation does not independently pretest integration orders. FDR control is approximate for correlated pairs and does not control all windows jointly.

Freeze fitted alpha, beta, spread mean and standard deviation between 21-session refits. Evaluate z = (log(P_i)-alpha-beta log(P_j)-mean)/sd using prior close. Enter long spread at -2 standard deviations or short at +2; exit on convergence to +/-0.5, adverse absolute z >=4, or maximum holding min(63, max(5, floor(3*half-life))). Refit resets all positions, so the actual longest holding is one refit interval. Normalize each hedge-weight vector to unit gross using (1,-beta)/(1+abs(beta)). This hedges the local log-price spread exposure, not necessarily dollar, beta or factor exposure. Divide by count of eligible pairs (not active pairs) so inactivity remains in cash. Positions are rebalanced daily and costs assessed on changes from drifted holdings.

Core = 40/40/20 risk-budget portfolio scaled toward 10% forecast volatility with a 2x leverage cap. Combined = standalone drifted core weights + 0.45 * pairs exposure, capped at 2x gross each day. Drawdown scaling halves exposure when previous NAV is below 85% of historical peak. CombinedNoControl uses same core and pairs without drawdown scaling. Funding proxy prior 3-month bill yield plus 50 bp, 150 bp annual borrow on net short holdings, 5 bp gross turnover; no cash yield. The standalone core updates monthly, whereas combined resets to the reference core daily. Thus the combined-vs-core difference includes rebalancing, drawdown and overlay effects, not pure alpha. Overlapping legs net at portfolio level; cost assumptions omit locates and execution slippage. Adjusted closes are economic return proxies, not executable quotes. Prior close signal/same next close-to-close return is an idealized execution assumption.

### Statistical inference and interpretation

A 21-session circular block bootstrap with 2,000 replicates gives paired annualized mean-return difference intervals. The combined/core comparison is not a causal estimate of pair alpha. Review PairsOnly and CombinedNoControl as ablations. The equity screen comparison is against all-stock ERC. Both studies use data through 2025 and are retrospective; a future preregistered holdout and independently sourced data are required before inferring investable alpha.

See the machine-generated results tables in results/statarb and results/equity. Fit and signal audits give the date, estimated hedge ratio, EG p-value, FDR q-value, half-life, z-score, position and age; selection audits give dated yields, realized vol estimates, weights and risk contributions. All results include modeled costs. The simulation is optional and is not used in either headline result.

### Next steps

Use actual point-in-time constituent lists, corporate action notices, execution-time quotes, point-in-time exchange membership, international stock data and FX conversion. Test integration-order assumptions and regime breaks; use nested validation, alternative FDR procedures, robust trading-cost and locate modelling, and dynamic hedge ratios. Compare a true beta-neutral residual portfolio to the current spread hedge; add merger and share-class data only if historical deal terms and timestamps are available. The current strategy is statistical relative value, not risk-free or merger arbitrage and not a reconstruction of PanAgora's proprietary strategy.

## Executed results

### USD portfolio and statistical arbitrage (4,460 sessions; April 2008–December 2025)

| Strategy | CAGR | Annualized volatility | Zero-cash Sharpe | Maximum drawdown |
|---|---:|---:|---:|---:|
| 60_40 | 7.19% | 11.38% | 0.667 | -32.94% |
| ERC | 4.12% | 6.94% | 0.617 | -18.48% |
| RiskBudget | 4.14% | 6.98% | 0.616 | -20.58% |
| VolTarget | 4.88% | 11.01% | 0.488 | -30.17% |
| PairsOnly | -0.21% | 1.17% | -0.176 | -6.18% |
| Combined | 3.01% | 9.22% | 0.368 | -22.96% |
| CombinedNoControl | 4.78% | 10.96% | 0.481 | -30.36% |

![USD wealth ](../results/statarb/wealth.png)

The pairs engine selected 72 of 2,556 candidate-window fits, with 256 active trading days. Standalone pairs lost 0.21% annualized; the combined portfolio reduced volatility and drawdown but also sacrificed CAGR. The paired annualized mean difference versus VolTarget was -1.98 pp (95% block-bootstrap CI: -3.57 to -0.35 pp). Because drawdown scaling and reference-weight rebalancing differ, this interval does not isolate arbitrage alpha. The no-control combination was also weaker than the standalone core.

### INR stock sleeve (4,212 sessions; October 2008–December 2025)

| Strategy | CAGR | Annualized volatility | Zero-cash Sharpe | Maximum drawdown |
|---|---:|---:|---:|---:|
| EqualWeight | 21.33% | 19.24% | 1.102 | -38.70% |
| AllStockERC | 20.95% | 16.93% | 1.209 | -34.61% |
| DividendERC | 19.77% | 18.26% | 1.080 | -32.64% |
| LowVolERC | 21.62% | 17.15% | 1.228 | -36.94% |
| DividendLowVolERC | 22.19% | 17.66% | 1.224 | -33.44% |

![INR wealth ](../results/equity/wealth.png)

The combined dividend/low-volatility screen improved historical CAGR relative to all-stock ERC (22.19% versus 20.95%) while modestly increasing volatility. Its paired mean-return difference was +1.14 pp (95% CI -0.85 to +3.07 pp), not statistically distinguishable from zero. Retrospective selection of surviving stocks can materially overstate these results.

