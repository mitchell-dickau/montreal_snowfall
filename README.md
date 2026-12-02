# montreal_snowfall

Simple, re-runnable analysis of Montréal temperature using daily station observations from
Environment and Climate Change Canada (ECCC), fetched from the
[MSC GeoMet API](https://api.weather.gc.ca/collections/climate-daily).

Two Trudeau airport stations are joined into one record:

| Climate ID | Station | Daily data |
|---|---|---|
| 7025250 | MONTREAL/PIERRE ELLIOTT TRUDEAU INTL A | 1941-09-01 → 2013-02-13 |
| 7025251 | MONTREAL INTL A | 2013-02-14 → present |

## Setup

```bash
python3.11 -m venv .env_3118
source .env_3118/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python scripts/run_analysis.py --config november                  # download fresh data + analyze + plot
python scripts/run_analysis.py --config november --skip-download  # reuse the downloaded data
```

Outputs:
- `data/raw/`: daily station data (API responses cached for 1 day)
- `data/processed/<OUTPUT_NAME>.csv`: one row per year (`temp_mean`, `n` days, `coverage`)
- `figures/<OUTPUT_NAME>.png`: the figure

Years with less than `MIN_COVERAGE` of their days available are left out.

## Adding an analysis

Copy `configs/november.py` to a new file, e.g. `configs/december.py`, and change
`MONTH`, `PERIOD_LABEL` and `OUTPUT_NAME`. Set `MONTH = None` for whole-year means.
Run it with `--config december`.

For a window of days instead of a calendar month, set `DAY_RANGE = ("MM-DD", "MM-DD")`
(inclusive; it may cross month or year boundaries). `configs/late_november.py` is an example: it
imports everything from `november.py` and overrides only the window, label and output name.

`PANELS` sets which panels the figure shows (`"temperature"`, `"snowfall"`). Snowfall is supported, but ECCC stopped
measuring snowfall at Trudeau in the mid-2010s, so the record is incomplete after that.

## Layout

```
configs/   analysis configs (one module per analysis)
scripts/   download.py, analyze.py, plot.py, run_analysis.py (entry point)
```
