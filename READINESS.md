# Production readiness review: churn-classifier v3

Reviewed on 2026-12-15 (Lab 4.4, Step 8). "none" marks a row without evidence: a risk to fix.

| Area | Question | Where in your project | Evidence |
|---|---|---|---|
| Reproducibility | Can anyone rebuild this exact model from a commit? | Git, uv.lock, DVC, dvc.lock | `dvc.lock` pins data, code and params; a fresh clone in a clean `python:3.12-slim` container (`uv sync --frozen`, `dvc repro`) gave ROC AUC 0.8571 exactly (Lab 3.3); `tests/test_reproducibility.py` trains twice and compares |
| Data | Is the input validated? Is the data versioned and documented? | pandera, Pydantic, DVC, case study | `src/churn/schema.py` (fails fast in `prepare`, quarantines in `batch`); Pydantic models in `src/churn/api.py` (422 on invalid input) and `src/churn/settings.py`; DVC tags `data-v1`, `data-v2` |
| Quality | Does it pass a quality gate, beat a baseline, behave sensibly on slices? | evaluate, model tests | `min_roc_auc: 0.75` gate in `evaluate.py` (fails `dvc repro`); `tests/test_model.py`: baseline, behavioural, senior slice and equal-opportunity tests; 72 tests pass |
| Lineage | From a prediction, can we find the model, run, data and code? | model version in responses, registry tags, MLflow | every response carries `model_version`; `models/metadata.json` holds run id, model URI and git commit; registry version tags hold test metrics and `git_commit` |
| Delivery | Is it built, tested and published automatically? Can we roll back in minutes? | CI/CD, image tags, aliases | `.github/workflows/ci.yml` (quality, train + gate, image); rollback rehearsed: alias move + export + rebuild in 21 s (Lab 4.3); k8s rolling update under in-cluster load: 92 373 requests, 0 failed (with the `preStop` hook), then `rollout undo` (Lab 3.4). **none** yet for a green run on GitHub: the repository is not pushed |
| Operations | Do we see latency, errors, inputs, predictions? Who is alerted? | Prometheus, Grafana, alerts | `monitoring/alerts.yml`: `ChurnRateShift` fired in Lab 4.1 (share 0.425 > 0.35); Grafana dashboard `churn-api.json`; recording rules. Nobody is alerted yet: **none** for Alertmanager routing |
| Drift | Will we notice when it degrades? Is retraining defined? | drift report, retraining loop | `src/churn/monitoring.py` flagged week 8 (PSI, domain classifier 0.82, ROC AUC 0.796); retraining loop run in Lab 4.3 (v3 promoted on week 8, drift report clean); `drift-check.yml` is a design only (schedule off) |
| Documentation | Is there a model card with intended and out-of-scope uses? | MODEL_CARD.md | `MODEL_CARD.md` (v3, data-v2, metrics, limits, owners) |
| Responsibility | Are risks for people assessed? Is there human oversight? | the AI Act assessment of Step 9 | AI Act assessment below; a human makes every retention call; senior gap checked by tests |

## Safe release evidence (Lab 4.4)

- Shadow: v3 behind v2 on the drifted week, 174 / 600 decisions differ (29 %), mean probability
  difference 0.23, 0 shadow errors.
- Canary 25 %: 246 / 1 000 customers to v3; v3 flags 30 % of its customers, v2 44 %, real churn
  rate 31.4 %.
- Canary stopped: automatic rollback after 2 errors in 22 calls (9 % > 5 %), no client error;
  resumed at 5 % by a human with `PUT /router/canary`.

## AI Act assessment (Step 9), 2026-12-15, to be reviewed by legal / compliance

| Use case | Deployment and guardrails | Risk level | Main measures |
|---|---|---|---|
| TelcoNova churn ranking (this model) | Canary (shadow first for a new feature set); error rate, latency, share of predicted churners, retention of called customers vs a control group | Most likely minimal: marketing analytics, a human makes each call | GDPR: purpose, minimisation, retention of the prediction log; check seniors are not treated less favourably (slice tests) |
| TelcoNova credit check (24-month instalments) | Shadow against the current rules, then canary with human review of every refusal | High (creditworthiness of natural persons) | Risk management, data governance, technical documentation, decision logging, human oversight, explanations to applicants, GDPR Art. 22 (human intervention, right to contest) |
| Start-up CV ranking (top 10 % interviewed) | Shadow with a fairness audit per protected group before any use; human review of every rejection | High (employment and recruitment) | Transparency to candidates, monitoring of selection rates per group; not deploying is a valid outcome |
