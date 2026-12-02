"""Aggregate daily station data into one row per year for the configured month (or whole year)."""

import numpy as np
import pandas as pd

from common import PROCESSED_DIR, day_range

# column -> (output name, aggregation, label, unit)
VARIABLES = {
    "temperature": ("temp_mean", "mean", "Mean temperature", "°C"),
    "snowfall": ("snow_total", "sum", "Total snowfall", "cm"),
}


def aggregate(df: pd.DataFrame, cfg) -> pd.DataFrame:
    variables = [v for v in cfg.PANELS if v in VARIABLES]
    df = df.dropna(subset=variables).copy()
    window = day_range(cfg)
    df["year"] = df["date"].dt.year
    if window:
        start, end = window
        mmdd = df["date"].dt.strftime("%m-%d")
        if start <= end:
            df = df[(mmdd >= start) & (mmdd <= end)]
        else:  # wraps past Dec 31: early-year days belong to the previous year's window
            df["year"] -= (mmdd <= end).astype(int)
            df = df[(mmdd >= start) | (mmdd <= end)]
    elif cfg.MONTH is not None:
        df = df[df["date"].dt.month == cfg.MONTH]

    aggs = {VARIABLES[v][0]: (v, VARIABLES[v][1]) for v in variables}
    yearly = df.groupby("year").agg(**aggs, n=(variables[0], "size"))

    def expected(year: int) -> int:
        if window:
            end_year = year if window[0] <= window[1] else year + 1
            return len(pd.date_range(f"{year}-{window[0]}", f"{end_year}-{window[1]}"))
        if cfg.MONTH is None:
            days = 366 if pd.Timestamp(year=year, month=1, day=1).is_leap_year else 365
        else:
            days = pd.Period(year=year, month=cfg.MONTH, freq="M").days_in_month
        return days

    yearly["coverage"] = yearly["n"] / [expected(y) for y in yearly.index]
    dropped = yearly.index[yearly["coverage"] < cfg.MIN_COVERAGE].tolist()
    if dropped:
        print(f"Dropping incomplete years (coverage < {cfg.MIN_COVERAGE:.0%}): {dropped}")
    yearly = yearly[yearly["coverage"] >= cfg.MIN_COVERAGE]

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    yearly.round(3).to_csv(PROCESSED_DIR / f"{cfg.OUTPUT_NAME}.csv")
    summarize(yearly, cfg, variables)
    return yearly


def summarize(yearly: pd.DataFrame, cfg, variables) -> None:
    years = yearly.index.values
    print(f"\n{cfg.LOCATION_NAME} — {cfg.PERIOD_LABEL}, {years.min()}–{years.max()} (n={len(years)})")
    for v in variables:
        col, _, label, unit = VARIABLES[v]
        slope = np.polyfit(years, yearly[col].values, 1)[0] * 10
        print(
            f"  {label:<17} mean {yearly[col].mean():6.2f} {unit}  "
            f"trend {slope:+.2f} {unit}/decade  latest ({years[-1]}) {yearly[col].iloc[-1]:.2f} {unit}"
        )
