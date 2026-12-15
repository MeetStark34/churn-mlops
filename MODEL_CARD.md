# Model card: churn-classifier v3

## Model details

Logistic regression (C = 1.0) in a scikit-learn pipeline (ratio features, scaling, one-hot
encoding). Trained on 2026-12-15 by the ML team on data-v2. MLflow run `b9faa6deab4547a88066c7d755d3cd74`.
Registry alias: `@champion` (replaces v2; rollback: `uv run python -m churn.registry alias
champion 2`, then `make export` and `docker compose up --build -d api`).

## Intended use

Rank existing residential customers by risk of cancelling in the next month, to help
the retention team choose which customers to call (about 300 per week).

## Out-of-scope uses

Not for pricing, credit or any decision taken automatically without a human; not for
business customers or for new customers in their first month (no history).

## Training data

CRM export of 5 000 customers after the price increase (DVC tag `data-v2`), 80 % for
training (4 000 customers) after removing duplicates. Churn rate 31 %.

## Evaluation data

The remaining 20 % (1 000 customers), stratified on churn, never used for model
selection.

## Metrics

| Metric | Value |
|---|---|
| ROC AUC (test set of data-v2) | 0.871 |
| ROC AUC (5-fold cross-validation, training set) | 0.876 |
| Precision / recall at threshold 0.5 | 0.70 / 0.63 |
| ROC AUC on the week after the price increase (600 customers) | 0.894 (v2: 0.796) |
| Paired bootstrap vs v2 (same week) | +0.0983, 95 % interval [+0.0624, +0.1367] |

## Limitations

Trained on one year of data; performance will degrade if prices, offers or the
support process change (drift monitoring in place). Probabilities are not calibrated
for business forecasting. Trained on the post-increase market only: on a week of the old
market its ROC AUC is lower (see Lab 4.3 Step 5); retrain if the price change is reverted.

## Ethical considerations

Uses age group (`is_senior`): checked for performance gaps; must not lead to less
favourable offers for seniors. Customers' data is personal data (GDPR): pseudonymised
ids, access restricted.

## Owners

ML team (ml-team@telconova.example). Business owner: head of retention.
