# Drift findings (Lab 4.2)

Champion v2 (logistic regression), reference `data/processed/train.csv` (data-v1), 600 customers
per simulated week. Full reports: `reports/drift-week{7,8,9}.json` (rebuilt, not committed).

| Week | Market | PSI flags | Domain classifier AUC | Real ROC AUC | Estimated / real precision | Verdict |
|---|---|---|---|---|---|---|
| 7 | normal (drift 0.0) | none | 0.483 | 0.846 | 0.659 / 0.661 | no action |
| 8 | after the price increase (1.0) | monthly_charges 0.372, support_calls 0.433 (29 %) | 0.821 | 0.796 | 0.731 / 0.485 | retrain |
| 9 | intermediate (0.6) | monthly_charges 0.230 only (14 %) | 0.689 | 0.770 | 0.711 / - | retrain |

- **Week 7:** every signal is quiet; 0.846 vs 0.857 offline is sampling noise on 600 rows.
- **Week 8:** data drift (bills up 14 EUR, more support calls, more monthly contracts) *and*
  concept drift: the ROC AUC falls by 0.06 with the same model and code. `contract` moved
  (PSI 0.157) but stays under the 0.2 threshold: watch it. The label-free estimate is wrong in the
  reassuring direction (0.73 promised, 0.49 real): the model's probabilities no longer mean what
  they did, so the estimate cannot replace labels under concept drift.
- **Week 9:** only one feature crosses the PSI threshold, so there is no dataset drift, yet the
  ROC AUC has already dropped to 0.770 and the domain classifier (0.689 > 0.6) sees the combined
  shift. Input drift per feature is an early but incomplete signal: monitor the multivariate
  drift and the real performance too, and get labels as early as possible.
