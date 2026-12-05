# Risk-Parity Portfolio Construction with Statistical Arbitrage Overlay

Independent quantitative research inspired by public PanAgora Asset Management disclosures.

This project asks whether covariance-based risk allocation can improve downside risk, whether statistically selected mean-reverting spreads add value after implementation costs, and whether a historical dividend/low-volatility screen changes the risk-return profile of a stock portfolio.

## Methodology

- Eight-ETF multi-asset core, with 40/40/20 equity, fixed-income and inflation risk budgets, convex ERC optimization, 252-day covariance shrinkage and 10% volatility targeting.
- Rolling Engle-Granger cointegration, OLS hedge ratios, residual ADF diagnostics, false discovery rate control, AR(1) half-life estimates, daily z-score signals and cost-aware long/short implementation across twelve candidate ETF pairs.
- Historical dividend and low-volatility equity selection across twenty NSE stocks in five sectors, with equal-risk-contribution weighting and benchmark ablations.
- Two separate currency-specific experiments: USD multi-asset/pairs and INR stock selection. They are not merged without FX data.
- Paired circular block bootstrap, fixed research parameters, explicit trade and selection audit trails, automated model tests.

## Executed results (net of modeled costs)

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

![USD wealth](results/statarb/wealth.png)

The pairs engine selected 72 of 2,556 candidate-window fits, with 256 active trading days. Standalone pairs lost 0.21% annualized; the combined portfolio reduced volatility and drawdown but also sacrificed CAGR. The paired annualized mean difference versus VolTarget was -1.98 pp (95% block-bootstrap CI: -3.57 to -0.35 pp). Because drawdown scaling and reference-weight rebalancing differ, this interval does not isolate arbitrage alpha. The no-control combination was also weaker than the standalone core.

### INR stock sleeve (4,212 sessions; October 2008–December 2025)

| Strategy | CAGR | Annualized volatility | Zero-cash Sharpe | Maximum drawdown |
|---|---:|---:|---:|---:|
| EqualWeight | 21.33% | 19.24% | 1.102 | -38.70% |
| AllStockERC | 20.95% | 16.93% | 1.209 | -34.61% |
| DividendERC | 19.77% | 18.26% | 1.080 | -32.64% |
| LowVolERC | 21.62% | 17.15% | 1.228 | -36.94% |
| DividendLowVolERC | 22.19% | 17.66% | 1.224 | -33.44% |

![INR wealth](results/equity/wealth.png)

The combined dividend/low-volatility screen improved historical CAGR relative to all-stock ERC (22.19% versus 20.95%) while modestly increasing volatility. Its paired mean-return difference was +1.14 pp (95% CI -0.85 to +3.07 pp), not statistically distinguishable from zero. Retrospective selection of surviving stocks can materially overstate these results.

## Reproduce

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python fetch_data.py
python fetch_equities.py
python statarb.py
python equity.py
python stress.py
```

Third-party raw snapshots are downloaded separately and checked against expected SHA-256 hashes. The equity source is pinned to an immutable commit. No silent simulation fallback. The original `empirical.py` and `run.py` are optional earlier proxy and synthetic experiments, respectively. See docs/BASELINE_RESEARCH.md for those results.

## Structure

- `src/model.py`: covariance and risk optimization
- `src/pairs.py`: cointegration, hedge ratio and signal state machine
- `statarb.py`: historical USD multi-asset plus pairs overlay
- `equity.py`: historical INR dividend/low-volatility stock screen
- `fetch_data.py`, `fetch_equities.py`: data acquisition and validation
- `docs/RESEARCH.md`: methodological and limitations report
- `docs/equity_manifest.json`: exact data provenance
- `results/statarb/`, `results/equity/`: empirical results and reproducibility audits
- `tests/`: automated validation

## Sources and scope

SEC filing, 2016 diversified arbitrage/yield fund: https://www.sec.gov/Archives/edgar/data/890540/000113542816001906/pangora-485bpos.txt

SEC filing, 2022 multi-asset risk portfolio: https://www.sec.gov/Archives/edgar/data/1126087/000119312522124316/d298904d485bpos.htm

The funds are distinct. This project develops transparent, independent implementations inspired by their public disclosures, not a replication. Historical dividends are used only after their event dates; the fixed ex-post universe remains subject to survivorship bias. No claim of vintage-preserved point-in-time membership, executable arbitrage, proprietary strategies or investment advice.
