"""The guarantees of Lab 1.1: a bad configuration never trains, and training is repeatable."""

from pathlib import Path
from typing import get_args

import numpy as np
import pydantic
import pytest
import yaml

from churn.config import load_params
from churn.features import build_pipeline, split_xy
from churn.settings import TrainParams

PARAMS_FILE = Path(__file__).parents[1] / "params.yaml"  # works from any folder
# Every model params.yaml accepts: a model added to settings.py is tested automatically.
MODELS = get_args(TrainParams.model_fields["model"].annotation)


def test_the_project_params_are_valid():
    assert load_params(PARAMS_FILE)["train"]["model"] in MODELS


@pytest.mark.parametrize(
    "section, key, bad_value",
    [
        ("train", "model", "xgboost"),  # an algorithm the code does not know
        ("data", "test_size", 0.8),  # a test set larger than the training set
        ("train", "random_forest", {"n_estimators": 0}),  # a forest without trees
    ],
)
def test_invalid_params_are_rejected(tmp_path, section, key, bad_value):
    params = load_params(PARAMS_FILE)
    params[section][key] = bad_value
    broken = tmp_path / "params.yaml"
    broken.write_text(yaml.safe_dump(params), encoding="utf-8")
    # The error names the bad key, so the typo is found without reading the code.
    with pytest.raises(pydantic.ValidationError, match=key):
        load_params(broken)


@pytest.mark.parametrize("model", MODELS)
def test_training_is_deterministic(customers, model):
    # Lab 1.1 tip: train twice, compare. A forgotten random_state fails this test.
    X, y = split_xy(customers.iloc[:500])
    train_params = {**load_params(PARAMS_FILE)["train"], "model": model}

    def train_and_predict():
        return build_pipeline(train_params, seed=0).fit(X, y).predict_proba(X)

    # atol: the forest sums its trees in parallel, in thread order, which can change the
    # last bit of a float. A missing seed changes predictions by far more (about 1e-2).
    np.testing.assert_allclose(train_and_predict(), train_and_predict(), rtol=0, atol=1e-12)
