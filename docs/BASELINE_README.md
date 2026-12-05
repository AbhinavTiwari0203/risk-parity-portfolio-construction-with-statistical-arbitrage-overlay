# Risk-Budgeted Multi-Asset Portfolios and Diversified Relative-Value Overlays

**Independent quantitative research inspired by public PanAgora Asset Management filings.**

Can a portfolio built around contributions to risk, rather than forecasts of expected returns, withstand different market conditions? And does adding systematic long/short exposure improve it after trading and financing costs?

This project treats those as testable questions rather than assuming that diversification or arbitrage generates alpha. It combines a filing-inspired 40/40/20 risk budget, a volatility-targeted implementation, and three relative-value signal horizons. A second, controlled simulation investigates company-level dividend/low-volatility screening.

## Main results — observed ETFs

4,755 daily observations, February 2007–December 2025, common inception history and one-year estimation window. Net of modeled trading, financing and borrow costs.

| Portfolio | CAGR | Ann. volatility | Zero-cash Sharpe | Max drawdown |
|---|---:|---:|---:|---:|
| 60/40 | 7.00% | 11.29% | 0.656 | -33.43% |
| Equal risk contribution | 4.85% | 6.85% | 0.726 | -18.33% |
| 40/40/20 risk budget | 4.77% | 6.89% | 0.711 | -20.48% |
| Volatility target | 6.16% | 10.99% | 0.599 | -30.02% |
| Combined | 5.38% | 9.81% | 0.583 | -24.02% |
| Overlay alone | -0.59% | 3.65% | -0.144 | -19.91% |

![Observed wealth](results/empirical/wealth.png)

The unlevered ERC portfolio reduced drawdown and delivered a higher zero-cash Sharpe than 60/40, but at a lower compound growth rate. Leverage weakened the risk-adjusted result. The overlay was unprofitable on its own, and the combined-minus-vol-target annualized mean return difference was -0.86 percentage points (95% circular-block bootstrap interval: -2.12 to +0.49 pp). This is not evidence of positive incremental alpha.

![Observed drawdown](results/empirical/drawdown.png)

## Architecture

```mermaid
flowchart TD
 A[Adjusted returns] --> B[Rolling covariance and shrinkage]
 B --> C[Risk budgets and ERC]
 C --> D[Volatility scaling]
 A --> E[Long / medium / short horizon signals]
 E --> F[Dollar-neutral overlay]
 D --> G[Combine and cap exposure]
 F --> G
 G --> H[Drawdown scaling and costs]
 H --> I[Walk-forward attribution]
```

## Run

Python 3.10+ recommended.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python fetch_data.py
python empirical.py
python run.py
```

The third-party price snapshot is fetched and SHA-256 checked, not redistributed. If its upstream bytes change, the fetch deliberately fails rather than substituting data silently. All generated results are included. The simulation is self-contained and runs without network access.

## Repository map

- `src/model.py`: covariance, optimizer, risk contributions, neutral ranks.
- `src/data.py`: seeded regime-based simulated assets and company universe.
- `empirical.py`: observed ETF portfolio construction, attribution, crisis windows, bootstrap.
- `run.py`: controlled experiment, yield screen, sensitivity grid and regime attribution.
- `results/empirical/`: observed analysis, CSV and charts.
- `results/`: simulated results, explicitly separate from observed data.
- `docs/RESEARCH.md`: mathematical formulation, interpretation, limitations and research extensions.
- `docs/DATA.md`: provenance, assumptions and mapping.
- `tests/`: optimization and causal-timing checks; GitHub Actions workflow included.

## Research scope

The 2016 diversified arbitrage filing and 2022 multi-asset filing describe different funds. This is a new combination of public ideas, not a reconstruction of a proprietary model or actual fund performance. The observed overlay is a price-based sector relative-value proxy, not merger, share-class or event arbitrage. Actual company-level dividend histories, borrow availability, country exposures and corporate events are not present. No performance claim is made about PanAgora itself.

See the full [research report](docs/RESEARCH.md) for what is and is not supported.
