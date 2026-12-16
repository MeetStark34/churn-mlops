# churn-mlops

A customer churn model taken from a notebook to a monitored production service, built lab by lab
during the Aivancity MLOps course: packaging, data validation, tests, DVC, MLflow, model registry,
FastAPI, Docker, CI/CD, Kubernetes, monitoring, drift detection, retraining, and canary releases.

## Current state

| | |
|---|---|
| Model in production | `churn-classifier` version 3 (logistic regression), trained on `data-v2` |
| Test ROC AUC | 0.8714 (5-fold cross-validation 0.876), quality gate at 0.75 |
| After the price increase | 0.894 on the week-8 customers, against 0.796 for the previous version |
| Tests | 72 passing (`uv run pytest`), Ruff and pre-commit clean |
| CI | lint and tests, then the DVC pipeline with its quality gate, then the image published to GitHub Packages |

The model card is in [MODEL_CARD.md](MODEL_CARD.md).

## Labs

| Lab | Topic | Where to look | Commits |
|---|---|---|---|
| 1.1 | From notebook to reproducible package | [src/churn/](src/churn/), [pyproject.toml](pyproject.toml), [uv.lock](uv.lock), [params.yaml](params.yaml) | `5da1ac8` |
| 1.2 | Validate, quarantine, fail fast | [schema.py](src/churn/schema.py), [prepare.py](src/churn/prepare.py) | `1db30b2` |
| 1.3 | A test suite that finds bugs | [tests/](tests/), [settings.py](src/churn/settings.py), [.pre-commit-config.yaml](.pre-commit-config.yaml) | `a8a25df` (`settings.py` in `ca332fc`) |
| 1.4 | Version, share, travel back in time | [customers.csv.dvc](data/raw/customers.csv.dvc), tag `data-v1` | `f1b3f2d` to `d80528b` |
| 2.1 | A cached DAG with a quality gate | [dvc.yaml](dvc.yaml), [dvc.lock](dvc.lock), [evaluate.py](src/churn/evaluate.py), [reports/metrics.json](reports/metrics.json) | `ca332fc` |
| 2.2 | Track, compare and reload with MLflow | [train.py](src/churn/train.py), [evaluate.py](src/churn/evaluate.py) | `a80314c` to `455a9c0` |
| 2.3 | Tune, test and price the model | [tune.py](src/churn/tune.py), [business.py](src/churn/business.py), [explain.py](src/churn/explain.py), [test_model.py](tests/test_model.py) | `f6f7d88` |
| 2.4 | Register, promote with evidence, roll back | [registry.py](src/churn/registry.py), [stats.py](src/churn/stats.py), [MODEL_CARD.md](MODEL_CARD.md) | `deafe47` to `b8a9785` |
| 3.1 | A production-grade prediction service | [api.py](src/churn/api.py), [batch.py](src/churn/batch.py), [test_api.py](tests/test_api.py) | `909da1f` |
| 3.2 | A small, cached, audited image | [Dockerfile](Dockerfile), [.dockerignore](.dockerignore) | `11f42b2` |
| 3.3 | Test, retrain, gate and publish on every change | [ci.yml](.github/workflows/ci.yml), pull requests [#1](https://github.com/MeetStark34/churn-mlops/pull/1) (metrics) and [#2](https://github.com/MeetStark34/churn-mlops/pull/2) (failed quality gate) | `72d5ba3` |
| 3.4 | Load test, deploy, update, autoscale | [loadtest/](loadtest/), [k8s/](k8s/), [loadtest/REPORT.md](loadtest/REPORT.md) | `0a8ab78`, `5655919` |
| 4.1 | Metrics, dashboards and alerts | [monitoring/](monitoring/), [docker-compose.yml](docker-compose.yml), [simulate.py](src/churn/simulate.py) | `82ef4ef` |
| 4.2 | Detect the drift, with and without labels | [monitoring.py](src/churn/monitoring.py), [test_monitoring.py](tests/test_monitoring.py), [DRIFT_FINDINGS.md](monitoring/DRIFT_FINDINGS.md) | `c25a401` |
| 4.3 | Close the loop: retrain, promote, redeploy | tag `data-v2`, [MODEL_CARD.md](MODEL_CARD.md) (version 3), [drift-check.yml](.github/workflows/drift-check.yml) | `184ec10`, `430cd04` |
| 4.4 | Shadow, canary, audit and govern | [router.py](src/churn/router.py), [test_router.py](tests/test_router.py), [READINESS.md](READINESS.md) (with the AI Act assessment) | `99efa48`, `a5f0985` |

## Results and write-ups

- [MODEL_CARD.md](MODEL_CARD.md): the model in production, its data, metrics, limits and promotion evidence.
- [loadtest/REPORT.md](loadtest/REPORT.md): latency per number of users; one container saturates at about 130 requests per second.
- [monitoring/DRIFT_FINDINGS.md](monitoring/DRIFT_FINDINGS.md): what each drift signal saw on weeks 7, 8 and 9.
- [READINESS.md](READINESS.md): the production readiness review, the shadow and canary evidence, and the AI Act assessment.

## Reproduce from a fresh clone

Requires [uv](https://docs.astral.sh/uv/) and Git (Docker for the image). The commands work in
PowerShell as well as in a POSIX shell.

```
git clone https://github.com/MeetStark34/churn-mlops.git
cd churn-mlops
uv sync --extra train
uv run python -m churn.data --n 5000 --seed 2026 --drift 1.0 --out data/raw/customers.csv
uv run dvc repro
uv run dvc metrics show
uv run pytest
```

The DVC remote of this project is a folder on the author's machine, so `dvc pull` is not available
from a clone. The fourth line regenerates `data-v2` from its seed instead. On Windows it gives the
file DVC tracks byte for byte; on other systems, the line endings of the CSV may differ, but not the
data. `dvc metrics show` should report a ROC AUC of 0.8714. For the first data version (`data-v1`,
ROC AUC 0.8571, the data CI uses), replace `--seed 2026 --drift 1.0` with `--seed 42`.

Serve the trained model:

```
uv run uvicorn churn.api:app --port 8000
docker build -t churn-api .
docker run --rm -p 8000:8000 churn-api
```

The API documentation is then on http://localhost:8000/docs. `docker compose up --build -d` starts
the API with Prometheus and Grafana; Grafana is on http://localhost:3000. On Linux and macOS, the
[Makefile](Makefile) wraps these commands (`make help`).

## Notes

- The MLflow tracking database and the model registry (`mlflow.db`) are local and not in Git. The
  promotion history is recorded in [MODEL_CARD.md](MODEL_CARD.md).
- `dvc queue` workers never started on Windows, so the depth sweep of Lab 2.1 ran its experiments
  one at a time with `dvc exp run`.
- [k8s/deployment.yaml](k8s/deployment.yaml) adds a 5-second `preStop` hook to the course version:
  without it, a rolling update under load refused about 0.3 % of requests on kind; with it, none.
- The weekly schedule of [drift-check.yml](.github/workflows/drift-check.yml) is commented out: the
  workflow is a design exercise and has no data platform to read from on GitHub.
- Branch protection for `main` (Lab 3.3 Step 5) is not active: GitHub refuses branch rules on a
  private repository of a free account. Pull request #2 shows the failing `train` check that the
  rule would turn into a blocked merge.
