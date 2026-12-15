"""Load the pipeline parameters from params.yaml."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from churn.settings import Params

# Relative to the current folder: run every command from the root of the project
# (DVC, make and uv run all do).
PARAMS_FILE = Path("params.yaml")


def load_params(path: str | Path = PARAMS_FILE) -> dict[str, Any]:
    """Return the content of params.yaml as a dictionary."""
    # safe_load builds plain dicts, lists and scalars only: a YAML file can never make
    # Python create arbitrary objects (yaml.load with the default loader could).
    with open(path, encoding="utf-8") as f:  # an explicit encoding: the same result on every OS
        params = yaml.safe_load(f)
    # Lab 1.1 Step 10: a typo (unknown model, test_size 0.8) fails here, naming the bad key.
    Params.model_validate(params)
    return params
