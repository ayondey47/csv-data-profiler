# CSV Data Profiler

[![tests](https://github.com/ayondey47/csv-data-profiler/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/csv-data-profiler/actions/workflows/tests.yml)

An automated data-quality profiler for tabular data, built on **pandas**. Point
it at any CSV and get the first-pass quality report an analyst writes before
trusting a file — the kind of check that catches the problems that quietly break
downstream analysis.

## What it reports

**Per column:** data type, missing-value count and percentage, cardinality
(unique values), numeric summary stats (min / max / mean / std), an **IQR-based
outlier count**, and the top values for categorical columns.

**Per dataset:** row and column counts, total missing cells, and **duplicate-row
detection**.

## Install

```bash
git clone https://github.com/ayondey47/csv-data-profiler.git
cd csv-data-profiler
pip install -r requirements.txt
```

## Usage

```bash
python cli.py sample_data/customers.csv
python cli.py data.csv --json report.json
```

```
$ python cli.py sample_data/customers.csv
Rows: 201   Columns: 5   Duplicate rows: 1   Total missing: 16

column               dtype       miss%  unique  detail
------------------------------------------------------------------------
customer_id          object       0.0%     200  top: C0001(2), C0002(1), C0003(1)
age                  float64      4.0%      57  min=18.00 max=75.00 mean=45.24 outliers=0
city                 object       0.0%       5  top: Miami(48), Los Angeles(41), ...
balance              float64      4.0%     189  min=134.43 max=250000.00 mean=9542.37 outliers=4
active               object       0.0%       2  top: N(105), Y(96)
```

In one glance: a duplicate row, two columns with missing data, and four outliers
in `balance`.

## Library use

```python
import pandas as pd
from dataprofiler import profile_dataframe

profile = profile_dataframe(pd.read_csv("data.csv"))
profile.duplicate_rows
for col in profile.column_profiles:
    print(col.name, col.missing_pct, col.stats)
```

## Tests

```bash
python -m pytest
```

8 tests cover dataset counts, duplicate detection, missing-value math, numeric
stats and IQR outliers, categorical top-values, the boolean-vs-numeric
distinction, and empty columns.

## License

MIT — see [LICENSE](LICENSE).
