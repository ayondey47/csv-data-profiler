"""Automated data-quality profiling for tabular data."""

from .profile import profile_dataframe, ColumnProfile, DatasetProfile

__all__ = ["profile_dataframe", "ColumnProfile", "DatasetProfile"]
__version__ = "1.0.0"
