"""Download daily station data from Environment and Climate Change Canada (ECCC).

Uses the MSC GeoMet OGC API (climate-daily collection). Several stations can be
joined into one record (e.g. an airport station and its successor).
"""

import argparse
from datetime import timedelta

import pandas as pd
import requests_cache
from retry_requests import retry

from common import DATA_DIR, load_config, months_needed, raw_path

URL = "https://api.weather.gc.ca/collections/climate-daily/items"
PAGE_SIZE = 10000

# ECCC field -> column name used by analyze.py
FIELDS = {"MEAN_TEMPERATURE": "temperature", "TOTAL_SNOW": "snowfall"}


def _session():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cache = requests_cache.CachedSession(
        str(DATA_DIR / ".cache_eccc"), expire_after=timedelta(days=1)
    )
    return retry(cache, retries=5, backoff_factor=0.5)


def _fetch_station(session, climate_id: str, month) -> pd.DataFrame:
    rows, offset = [], 0
    while True:
        params = {
            "CLIMATE_IDENTIFIER": climate_id,
            "sortby": "LOCAL_DATE",
            "limit": PAGE_SIZE,
            "offset": offset,
            "f": "json",
        }
        if month is not None:
            params["LOCAL_MONTH"] = month
        resp = session.get(URL, params=params, timeout=60)
        resp.raise_for_status()
        features = resp.json()["features"]
        rows += [f["properties"] for f in features]
        if len(features) < PAGE_SIZE:
            break
        offset += PAGE_SIZE

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df = df[["LOCAL_DATE", *FIELDS]].rename(columns={"LOCAL_DATE": "date", **FIELDS})
    df["date"] = pd.to_datetime(df["date"])
    df["station"] = climate_id
    # ECCC returns empty placeholder rows after a station closes; drop them
    return df.dropna(subset=list(FIELDS.values()), how="all")


def download(cfg) -> pd.DataFrame:
    session = _session()
    frames = []
    for climate_id in cfg.STATIONS:
        parts = [_fetch_station(session, climate_id, m) for m in (months_needed(cfg) or [None])]
        df = pd.concat(parts, ignore_index=True)
        if not df.empty:
            print(f"Station {climate_id}: {len(df):,} days, "
                  f"{df['date'].min():%Y-%m-%d} → {df['date'].max():%Y-%m-%d}")
        frames.append(df)

    # If stations overlap, keep the later station in cfg.STATIONS
    df = (pd.concat(frames, ignore_index=True)
            .drop_duplicates(subset="date", keep="last")
            .sort_values("date", ignore_index=True))

    out = raw_path(cfg)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Saved {len(df):,} daily rows → {out.relative_to(DATA_DIR.parent)}")
    return df


def load_raw(cfg) -> pd.DataFrame:
    df = pd.read_csv(raw_path(cfg), dtype={"station": str})
    df["date"] = pd.to_datetime(df["date"])
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="november")
    download(load_config(parser.parse_args().config))
