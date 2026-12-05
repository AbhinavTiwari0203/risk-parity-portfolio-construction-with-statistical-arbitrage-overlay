# Risk-Parity Portfolio Construction with Statistical Arbitrage Overlay

Independent quantitative research inspired by public PanAgora Asset Management disclosures.

This project asks whether covariance-based risk allocation can improve downside risk, whether statistically selected mean-reverting spreads add value after implementation costs, and whether a historical dividend/low-volatility screen changes the risk-return profile of a stock portfolio.

## 1. Research motivation

The project draws on two distinct PanAgora fund disclosures: a multi-asset risk-budgeting framework and a diversified arbitrage/yield-oriented equity approach. Rather than attempting to reconstruct proprietary signals, the study develops transparent, testable analogues. The central question is whether allocating **risk rather than capital** creates a more resilient portfolio, and whether long–short statistical arbitrage adds incremental value once financing, turnover and exposure management are included.

Three hypotheses are evaluated:

1. Risk-budgeted allocation can reduce volatility and drawdown relative to a conventional 60/40 allocation.
2. Cointegration-selected mean-reverting spreads can diversify a volatility-targeted risk-parity core.
3. Combining historical dividend yield and low realized volatility can improve a stock sleeve relative to unfiltered ERC.

The two currency-specific experiments are intentionally separate; INR returns are not combined with USD returns without FX conversion.

## 2. Data and research universe

| Experiment | Universe | Frequency | Evaluation period | Sessions |
|---|---|---|---|---:|
| USD multi-asset / pairs | 23 ETFs | Daily | 11 Apr 2008–31 Dec 2025 | 4,460 |
| INR dividend / low volatility | 20 NSE stocks | Daily | 16 Oct 2008–31 Dec 2025 | 4,212 |

| Core risk bucket | Instruments | Target risk budget |
|---|---|---:|
| Equity | SPY, EFA, EEM | 40% |
| Fixed income | IEF, TLT | 40% |
| Inflation-sensitive | GLD, DBC, TIP | 20% |

Additional ETF candidates are IWM, QQQ, XLP, XLU, XLV, XLY, XLI, XLB, XLF, XLK, XLE, HYG, LQD, SHY and VNQ.

The INR universe is divided into five research-defined sectors:

| Sector | Companies |
|---|---|
| IT | TCS, INFY, WIPRO, HCLTECH |
| Banking | HDFCBANK, SBIN, ICICIBANK, AXISBANK |
| Consumer | ITC, HINDUNILVR, DABUR, BRITANNIA |
| Energy/utilities | RELIANCE, ONGC, NTPC, POWERGRID |
| Materials | TATASTEEL, HINDALCO, JSWSTEEL, VEDL |

Sources: [ETF adjusted-close snapshot](https://github.com/manisahni/marketdata) and [NSE historical prices and dividend events](https://github.com/aswinv90/indian-market-historical-data). File hashes and pinned equity URLs are in [equity_manifest.json](docs/equity_manifest.json). All headline returns are observed market returns, not simulations. The surviving instrument universe is retrospectively selected, and vendor adjustments are not independently reconciled.

## 3. Research architecture

```mermaid
flowchart TD
    A[Historical prices] --> B[Rolling covariance]
    B --> C[Convex risk budgeting]
    C --> D[Volatility targeting]
    A --> E[Cointegration and OLS]
    E --> F[FDR and half-life filters]
    F --> G[Spread trading signals]
    D --> H[Combined USD portfolio]
    G --> H
    H --> I[Exposure control and costs]
    I --> J[Backtest and attribution]
```

The INR experiment independently uses historical dividend events, trailing volatility, sector selection and ERC optimization.

## 4. Mathematical formulation

### 4.1 Returns and covariance

Daily simple returns from adjusted closing prices are

$$
r_{i,t}=\frac{P^{adj}_{i,t}}{P^{adj}_{i,t-1}}-1.
$$

For a trailing window of 252 daily returns, the annualized covariance estimate uses fixed diagonal shrinkage:

$$
\widehat\Sigma=(1-\lambda)S+\lambda\operatorname{diag}(S)+\varepsilon I,
\qquad \lambda=0.20,\quad \varepsilon=10^{-8}.
$$

Here $S$ is the annualized sample covariance. Regularization reduces sensitivity to noisy off-diagonal estimates and improves numerical conditioning; it is not a fitted Ledoit–Wolf estimator.

### 4.2 Euler risk decomposition

$$
\sigma_p=\sqrt{w^\top\widehat\Sigma w},
\qquad MRC_i=\frac{(\widehat\Sigma w)_i}{\sigma_p}.
$$

$$
RC_i=w_i MRC_i,
\qquad c_i=\frac{RC_i}{\sigma_p}
=\frac{w_i(\widehat\Sigma w)_i}{w^\top\widehat\Sigma w}.
$$

Euler homogeneity implies $\sum_i c_i=1$. Capital allocation and risk allocation consequently need not coincide.

### 4.3 Convex risk budgeting

For a strictly positive target budget vector $b$ with $\sum_i b_i=1$, solve

$$
\min_{x_i>0}\left(\frac12x^\top\widehat\Sigma x-\sum_i b_i\log x_i\right).
$$

The first-order condition is

$$
x_i(\widehat\Sigma x)_i=b_i.
$$

Normalize $w=x/(\sum_i x_i)$. The implementation solves the equivalent correlation-scaled L-BFGS-B problem and checks the maximum absolute budget residual against $10^{-4}$.

The neutral asset-level budgets are

$$
b=(0.4/3,0.4/3,0.4/3,0.4/2,0.4/2,0.2/3,0.2/3,0.2/3).
$$

ERC instead sets every asset budget to $1/8$.

### 4.4 Volatility targeting

$$
L_t=\min\left(2,\frac{0.10}{\sqrt{w_t^\top\widehat\Sigma_t w_t}}\right),
\qquad w_t^{core}=L_tw_t.
$$

The target is 10% forecast annualized volatility, not a guarantee of realized volatility.

### 4.5 Statistical arbitrage: cointegration and hedge estimation

Each candidate pair is fitted on 252 prior log adjusted closes:

$$
\log P_{i,s}=\alpha+\beta\log P_{j,s}+\epsilon_s.
$$

OLS estimates the intercept and hedge ratio. Engle–Granger tests the null of no cointegration. The residual ADF statistic is retained as a diagnostic; ordinary ADF p-values are not substituted for Engle–Granger critical values.

For the twelve candidate p-values ordered as $p_{(1)}\le\cdots\le p_{(m)}$, the Benjamini–Hochberg procedure finds the largest index $k$ satisfying

$$
p_{(k)}\le\frac{k}{m}q,\qquad q=0.10.
$$

The correction is applied at each refit, not jointly across all dates. Cointegration assumes suitable integration orders, which are not independently pretested.

Estimate the residual AR(1) process

$$
\epsilon_s=a+\phi\epsilon_{s-1}+u_s,
\qquad h=-\frac{\ln 2}{\ln\phi},\quad 0<\phi<1.
$$

Eligible fits require adjusted q-value at most 0.10, hedge ratio between 0.1 and 5, half-life between 2 and 63 sessions, and nondegenerate residual variance.

### 4.6 Spread signals and position sizing

Freeze the fitted parameters between 21-session refits. At the next decision, compute

$$
z_t=\frac{\log P_{i,t-1}-\widehat\alpha-\widehat\beta\log P_{j,t-1}-\widehat\mu_\epsilon}{\widehat\sigma_\epsilon}.
$$

| Condition | Position |
|---|---|
| -4 < z <= -2 | Long spread |
| 2 <= z < 4 | Short spread |
| Existing long: z >= -0.5 | Exit |
| Existing short: z <= 0.5 | Exit |
| Absolute z >= 4 | Stop or avoid entry |
| Age reaches holding cap or monthly refit | Close/reset |

The holding cap is $\min(63,\max(5,\lfloor3h\rfloor))$ sessions, further limited by monthly position resets.

For direction $d\in\{-1,0,1\}$, normalized pair exposure is

$$
w^{pair}=\frac{d(1,-\widehat\beta)}{1+|\widehat\beta|}.
$$

Average exposures across eligible pairs, including inactive pairs as zero. This normalizes gross pair notional, not market beta or dollar exposure.

### 4.7 Dividend and low-volatility equity sleeve

For each equity, trailing yield uses historical event-date distributions only:

$$
DY_{i,t}=\frac{\sum_{s\in(t-365,t)}D_{i,s}}{P_{i,t-1}^{close}},
\qquad \sigma_{i,t}^{63}=\sqrt{252}\operatorname{SD}(r_{i,t-63:t-1}).
$$

$$
Score_{i,t}=\operatorname{PctRank}(DY_{i,t})-
\operatorname{PctRank}(\sigma_{i,t}^{63}).
$$

Select two stocks per research sector and optimize equal risk contributions across the ten selected stocks. The ex-ante sector risk target is therefore 20% each. Dividend cash flows are not added to adjusted-price returns a second time.

### 4.8 Portfolio integration and downside protection

$$
u_t=w_t^{core}+0.45w_t^{overlay},
\qquad v_t=u_t\min\left(1,\frac{2}{\lVert u_t\rVert_1}\right).
$$

$$
DD_{t-1}=\frac{NAV_{t-1}}{\max_{s\le t-1}NAV_s}-1.
$$

If the previous drawdown is below -15%, halve the combined target exposure; otherwise retain the capped vector. The standalone core rebalances every 21 sessions while the combined portfolio references its drifted weights daily.

## 5. Backtest, implementation costs and validation

| Parameter | Value |
|---|---:|
| Covariance / cointegration lookback | 252 sessions |
| Equity volatility lookback | 63 sessions |
| Refitting interval | 21 sessions |
| Forecast volatility target | 10% |
| Maximum combined gross exposure | 2x NAV |
| Overlay scaling | 0.45 |
| Trading cost | 5 bp per unit gross turnover |
| Borrow fee | 150 bp annualized |
| Financing | Lagged 3-month bill rate + 50 bp |
| Drawdown trigger / scaling | -15% / 0.5x |
| Bootstrap | 2,000 circular blocks of 21 sessions |

Trading costs are computed against drifted pre-trade weights:

$$
TC_t=0.0005\sum_i |w_{i,t}-w^-_{i,t}|.
$$

$$
FC_t=\frac{\max(\sum_i w_{i,t}-1,0)(r_{f,t-1}+0.005)+0.015\sum_i\max(-w_{i,t},0)}{252}.
$$

$$
r_{p,t}^{net}=w_t^\top r_t-TC_t-FC_t,
\qquad NAV_t=NAV_{t-1}(1+r_{p,t}^{net}).
$$

Cash yield is zero. The INR stock sleeve charges turnover costs only. All decisions use information through the previous observation; next close-to-close execution remains an idealization.

### Performance measurement

$$
CAGR=\left(\prod_{t=1}^{T}(1+r_{p,t})\right)^{252/T}-1,
\qquad \sigma_{ann}=\sqrt{252}\,s(r_p).
$$

$$
Sharpe_0=\frac{\sqrt{252}\,\overline{r_p}}{s(r_p)},
\qquad MDD=\min_t\left(\frac{NAV_t}{\max_{s\le t}NAV_s}-1\right).
$$

Daily 95% expected shortfall is the average of the worst ceiling(0.05T) daily observations. The Sharpe measure assumes zero cash return.

A paired circular block bootstrap preserves local time dependence within 21-session blocks. Resample the daily strategy-minus-benchmark differences and compute annualized mean differences; the 2.5th and 97.5th percentiles form the reported confidence interval.

## 6. Executed results (net of modeled costs)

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

<p align="center"><img src="results/statarb/wealth.png" width="650" alt="USD portfolio wealth curves"></p>

<p align="center"><img src="results/statarb/active_pairs.png" width="550" alt="Eligible and active statistical arbitrage pairs"></p>

The pairs engine selected 72 of 2,556 candidate-window fits, with 256 active trading days. Standalone pairs lost 0.21% annualized; the combined portfolio reduced volatility and drawdown but also sacrificed CAGR. The paired annualized mean difference versus VolTarget was -1.98 pp (95% block-bootstrap CI: -3.57 to -0.35 pp). Because drawdown scaling and reference-weight rebalancing differ, this interval does not isolate arbitrage alpha. The no-control combination was also weaker than the standalone core.

### INR stock sleeve (4,212 sessions; October 2008–December 2025)

| Strategy | CAGR | Annualized volatility | Zero-cash Sharpe | Maximum drawdown |
|---|---:|---:|---:|---:|
| EqualWeight | 21.33% | 19.24% | 1.102 | -38.70% |
| AllStockERC | 20.95% | 16.93% | 1.209 | -34.61% |
| DividendERC | 19.77% | 18.26% | 1.080 | -32.64% |
| LowVolERC | 21.62% | 17.15% | 1.228 | -36.94% |
| DividendLowVolERC | 22.19% | 17.66% | 1.224 | -33.44% |

<p align="center"><img src="results/equity/wealth.png" width="650" alt="INR equity sleeve wealth curves"></p>

The combined dividend/low-volatility screen improved historical CAGR relative to all-stock ERC (22.19% versus 20.95%) while modestly increasing volatility. Its paired mean-return difference was +1.14 pp (95% CI -0.85 to +3.07 pp), not statistically distinguishable from zero. Retrospective selection of surviving stocks can materially overstate these results.

## 7. Interpretation and limitations

**What worked:** risk budgeting materially reduced realized volatility and peak-to-trough losses in the USD sample. The dividend/low-volatility combination improved INR growth relative to all-stock ERC, and the audit trails establish which pairs and equities were selected at each decision.

**What did not work:** the arbitrage sleeve lost money on a standalone basis. The combined portfolio's negative incremental result also incorporates daily reference-weight rebalancing and drawdown scaling, so the result is not an isolated estimate of pair alpha. The equity screening confidence interval spans zero.

**Scope for further research:** independently verify data, construct an actual point-in-time constituent universe, incorporate delistings and historical dividend revisions, pretest integration orders, account for correlated hypothesis tests across refits, use dynamic hedge ratios and factor neutrality, test nonlinear execution and borrow availability, and preregister a genuine prospective holdout. Global company/sector/country risk budgeting and actual merger-arbitrage terms are not implemented. The current INR universe is single-country and retrospectively selected. No inference about PanAgora fund performance is made.

See [the full technical report](docs/RESEARCH.md) and the machine-readable [USD results](results/statarb/) and [INR results](results/equity/).

## 8. Reproduce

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

## 9. Repository structure

- `src/model.py`: covariance and risk optimization
- `src/pairs.py`: cointegration, hedge ratio and signal state machine
- `statarb.py`: historical USD multi-asset plus pairs overlay
- `equity.py`: historical INR dividend/low-volatility stock screen
- `fetch_data.py`, `fetch_equities.py`: data acquisition and validation
- `docs/RESEARCH.md`: methodological and limitations report
- `docs/equity_manifest.json`: exact data provenance
- `results/statarb/`, `results/equity/`: empirical results and reproducibility audits
- `tests/`: automated validation

## 10. Sources and scope

SEC filing, 2016 diversified arbitrage/yield fund: https://www.sec.gov/Archives/edgar/data/890540/000113542816001906/pangora-485bpos.txt

SEC filing, 2022 multi-asset risk portfolio: https://www.sec.gov/Archives/edgar/data/1126087/000119312522124316/d298904d485bpos.htm

The funds are distinct. This project develops transparent, independent implementations inspired by their public disclosures, not a replication. Historical dividends are used only after their event dates; the fixed ex-post universe remains subject to survivorship bias. No claim of vintage-preserved point-in-time membership, executable arbitrage, proprietary strategies or investment advice.
