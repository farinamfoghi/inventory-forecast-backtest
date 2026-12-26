# Inventory forecast backtest

**Synthetic / Simulated Decision-Science Benchmark:** decide which purchasing products merit a shadow trial of a model against the four-week weekday naïve buying rule.

**Raw validation and shortlist check complete.**

## Executive decision

Start a supervised shadow trial on the **18 consistent products**. Keep the existing buying rule on the other 18; collect fresh demand and track shortages and excess units before switching purchasing decisions.

| Source-computed result | Value | Meaning |
|---|---:|---|
| Products | 36 | Eligible shortlist population |
| Lower full-period average MAE | 28/36 | A permissive average-only gate |
| Lower MAE in both halves | 18/36 | Shadow-trial candidates |
| Average-only winners excluded | 10 | Unstable advantage across test halves |

The mean MAE improvement reconstructed from equally weighted, three-decimal half summaries is 1.024 units. From 2,808 raw rows, baseline MAE is 9.489 and model MAE is 8.465. Non-overlapping sensitivity: 9.009 to 8.373 units.

Illustrative sensitivity: requiring more than 0.5 units of improvement in each half leaves 14 candidates; more than 1 unit leaves 7. These are analytic thresholds, not economically optimized cutoffs.

![Product classification by split half](figures/01_trial_pattern.png)

![Average-only shortlist versus stability gate](figures/03_shortlist_gate.png)

## Why this approach matters

- Compare forecasts on the same product and origin; lower MAE means smaller absolute quantity errors, not higher profit.
- Require positive model improvement in both halves. A good period cannot conceal a poor period in the candidate rule.
- The 14-day forecast windows overlap. A non-overlapping check is a useful sensitivity test, not a new holdout or proof of future performance.

## Data schema overview

| File | Rows | Grain |
|---|---:|---|
| `data/forecast-trial-by-product.csv` | 36 verified | One synthetic product; two rounded MAE improvement values and the published trial decision |
| `data/forecast-validation-source.csv` | 2,808 verified | Forecast start date × product; observed target and two predictions |

The case describes 78 daily origins from 1 October through 17 December 2025, split into the first and last 39 dates. Each target covers the next 14 days. The source case describes historical inputs ending before each origin and model depth selection on July validation; the original training histories and fitted model are not available in the linked evidence.

## Reproduce

```bash
python -m pip install -r requirements.txt
python src/run_analysis.py --require-raw
```

The strict command checks both exact CSVs and validates their agreement. The standalone notebook is under [notebooks/01_decision_analysis.ipynb](notebooks/01_decision_analysis.ipynb).

## Sources and references

- [Live case study and interactive evidence](https://reasonandresult.com/case-studies/inventory-forecast-validation/)
- [Published product shortlist](https://reasonandresult.com/wp-content/uploads/rr-evidence/decision-comparisons/forecast-trial-by-product.csv)
- [Published raw forecast file](https://reasonandresult.com/wp-content/uploads/rr-evidence/forecast-validation-source.csv)
- [Farinam Lab 0.5.0](https://pypi.org/project/farinam-lab/)

The two original synthetic CSVs are dedicated under [CC0 1.0](data/LICENSE-CC0.txt). Original code is [MIT](LICENSE). See [data provenance](DATA_RIGHTS.md).

## Kaggle dataset

[Inventory Forecast vs. Naive Baseline Backtest](https://www.kaggle.com/datasets/farinamfoghi/inventory-forecast-backtest) provides the exact source CSVs and their data dictionary.
