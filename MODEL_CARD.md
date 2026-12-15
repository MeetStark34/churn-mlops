# Model card: churn-classifier v2

## Model details

Logistic regression (C = 1.0) in a scikit-learn pipeline (ratio features, scaling, one-hot
encoding). Trained on 2026-12-15 by the ML team. MLflow run `23cdf1c4dbf64eca979dcd5a5f9808eb`,
Git commit `2518086`. Registry alias: `@champion`.

## Intended use

Rank existing residential customers by risk of cancelling in the next month, to help
the retention team choose which customers to call (about 300 per week).

## Out-of-scope uses

Not for pricing, credit or any decision taken automatically without a human; not for
business customers or for new customers in their first month (no history).

## Training data

CRM export of 5 000 customers (DVC tag `data-v1`), 80 % for training (4 000 customers)
after removing duplicates. Churn rate 27 %.

## Evaluation data

The remaining 20 % (1 000 customers), stratified on churn, never used for model
selection.

## Metrics

| Metric | Value |
|---|---|
| ROC AUC (test) | 0.857 |
| ROC AUC (5-fold cross-validation, training set) | 0.824 |
| Precision / recall at threshold 0.5 | 0.70 / 0.52 |
| ROC AUC seniors (169 customers) vs others | 0.844 vs 0.859 (gap about 0.015) |
| Paired bootstrap vs v1 (test set) | +0.0143, 95 % interval [+0.0057, +0.0231] |

## Limitations

Trained on one year of data; performance will degrade if prices, offers or the
support process change (drift monitoring in place). Probabilities are not calibrated
for business forecasting. On one production week (600 customers) v2 cannot be told
apart from v1 (bootstrap interval contains 0).

## Ethical considerations

Uses age group (`is_senior`): checked for performance gaps; must not lead to less
favourable offers for seniors. Customers' data is personal data (GDPR): pseudonymised
ids, access restricted.

## Owners

ML team (ml-team@telconova.example). Business owner: head of retention.
