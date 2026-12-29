"""Shared fixtures. Tests that need the raw dataset are skipped when it is absent."""

import pytest

from src.data import DATA_PATH, load_dataset


@pytest.fixture(scope="session")
def dataset_df():
    if not DATA_PATH.exists():
        pytest.skip("Dataset not downloaded (see README)")
    return load_dataset()
