"""The valid shape of params.yaml, checked with Pydantic (Lab 1.1, Step 10).

A typo in params.yaml (modle: random_forest, test_size: 0.8) would silently produce another
model. config.load_params validates the file against these models every time it is read.
"""

from typing import Literal

from pydantic import BaseModel, Field


# One model per section of params.yaml. Field(...) states the valid range: a value
# outside it is refused when the file is loaded, with the name of the key.
class RandomForestParams(BaseModel):
    n_estimators: int = Field(ge=10, le=2000)
    max_depth: int | None = Field(default=None, ge=1)  # None: no limit
    min_samples_leaf: int = Field(default=1, ge=1)


class LogisticParams(BaseModel):
    C: float = Field(gt=0)


class TrainParams(BaseModel):
    # Literal: only these two strings are accepted; "xgboost" or a typo fails.
    model: Literal["random_forest", "logistic_regression"]
    random_forest: RandomForestParams
    logistic_regression: LogisticParams


class DataParams(BaseModel):
    raw_path: str
    processed_dir: str
    test_size: float = Field(gt=0, lt=0.5)  # a test set larger than train is a typo


# extra="allow": the sections added later (evaluate, mlflow...) do not break loading.
class Params(BaseModel, extra="allow"):
    seed: int
    data: DataParams
    train: TrainParams
