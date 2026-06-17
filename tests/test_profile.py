"""Tests for the data-quality profiler."""

import numpy as np
import pandas as pd
import pytest

from dataprofiler import profile_dataframe


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5, 5],          # has a duplicate row partner
        "age": [25, 30, 35, 40, None, 1000],  # one missing, one outlier
        "city": ["NY", "LA", "NY", "SF", "NY", "LA"],
        "active": [True, False, True, True, False, False],
    })


def test_dataset_level_counts(sample_df):
    profile = profile_dataframe(sample_df)
    assert profile.rows == 6
    assert profile.columns == 4
    assert profile.total_missing == 1


def test_duplicate_rows_detected():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    profile = profile_dataframe(df)
    assert profile.duplicate_rows == 1


def test_missing_percentage(sample_df):
    age = next(c for c in profile_dataframe(sample_df).column_profiles if c.name == "age")
    assert age.missing == 1
    assert age.missing_pct == pytest.approx(16.67, abs=0.01)


def test_numeric_stats_and_outlier(sample_df):
    age = next(c for c in profile_dataframe(sample_df).column_profiles if c.name == "age")
    assert age.is_numeric
    assert age.stats["min"] == 25.0
    assert age.stats["max"] == 1000.0
    # 1000 is far outside the IQR fence of the other ages.
    assert age.stats["outliers"] >= 1


def test_categorical_top_values(sample_df):
    city = next(c for c in profile_dataframe(sample_df).column_profiles if c.name == "city")
    assert not city.is_numeric
    assert city.top_values["NY"] == 3
    assert city.unique == 3


def test_bool_not_treated_as_numeric(sample_df):
    active = next(c for c in profile_dataframe(sample_df).column_profiles if c.name == "active")
    assert not active.is_numeric


def test_empty_numeric_column_has_no_stats():
    df = pd.DataFrame({"x": [np.nan, np.nan, np.nan]})
    col = profile_dataframe(df).column_profiles[0]
    assert col.missing == 3
    assert col.stats == {}


def test_summary_renders(sample_df):
    text = profile_dataframe(sample_df).summary()
    assert "Rows: 6" in text
    assert "age" in text
