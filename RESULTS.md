# Results

Rule: only numbers produced by runs are recorded here. Nothing is estimated.
LITE and FULL profiles are reported in separate tables, with exact model names, versions and
dates. Cost is notional cost at list price; store the price table and its date below.

## Peak memory per phase

Measured on the target machine (Windows, 8 GB RAM, Docker/WSL2 capped at about 3 GB).

| Phase | Profile | Peak memory | Command / run id | Date |
|---|---|---|---|---|
| 0 | n/a | no runs | | |
| 1 | n/a | measure on the target machine | `uv run python scripts/measure_peak_memory.py -- uv run pytest -q` | |

## Price table (for notional cost)

| Provider | Model | Input price | Output price | Source URL | Date read |
|---|---|---|---|---|---|

## Run log

| Run id | Phase | Profile | System under test | Judge | Cases | Requests used | Date |
|---|---|---|---|---|---|---|---|
