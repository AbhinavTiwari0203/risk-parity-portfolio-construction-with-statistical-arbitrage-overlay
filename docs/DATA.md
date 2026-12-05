# Data and provenance

## Observed data

Third-party snapshot: https://github.com/manisahni/marketdata (daily_adjclose.csv on main).
Raw endpoint: https://raw.githubusercontent.com/manisahni/marketdata/main/daily_adjclose.csv
SHA-256: 6d05c7a8b7e3cdd03331666c67118d2b27bf1547928c04d6e2dc7d9daa6e53fe

The upstream publisher describes the fields as historical adjusted closes. We verified file structure, positive prices and unique dates; we did not independently reconcile observations against an exchange or vendor. Original data is not licensed or redistributed by this repository. The fetch script retrieves it separately. Direct Yahoo returned a rate limit and Stooq returned an error during development.

| Risk bucket | ETF proxies | Target contribution |
|---|---|---:|
| Equity | SPY, EFA, EEM | 40% |
| Rates | IEF, TLT | 40% |
| Inflation-sensitive | GLD, DBC, TIP | 20% |

These are imperfect proxies: TIPS retain duration risk, commodities can have roll effects, gold is not a pure inflation hedge. IEF and TLT are both US rates; global fixed-income exposure is missing. The nine US sector ETFs are XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY. No company-level yield or country-neutral exposures are observable here. The 3-month bill proxy ^IRX is used as an indicative funding rate with a 50 bp spread.

Complete-case dates, adjusted-price simple returns, cutoff December 31 2025. No forward-filled prices. Fixed surviving ETF set introduces selection and inception bias. Rebalance every 21 observed sessions, use previous 252 returns, then apply current return as a close-to-close execution approximation. No intraday execution assumption.

## Simulation

Seed 42, 2005–2025 business weekdays (not exchange calendar). Three-state Markov process, factor loadings for eight assets, six sectors, 36 simulated equities, inception-fixed dividend characteristics. Returns have no deliberately injected security selection alpha. Regime labels are latent simulation truth used only for ex-post attribution. Synthetic yields are characteristics, not cash flows; they are not counted as income. This experiment is a mechanism check, not empirical validation.
