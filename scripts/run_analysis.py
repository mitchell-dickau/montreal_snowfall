"""Run the full pipeline: download -> aggregate -> plot.

Usage:
    python scripts/run_analysis.py --config november
    python scripts/run_analysis.py --config november --skip-download
"""

import argparse

from analyze import aggregate
from common import ROOT, load_config, raw_path
from download import download, load_raw
from plot import make_figure


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default="november", help="module name in configs/")
    parser.add_argument("--skip-download", action="store_true",
                        help="reuse the previously downloaded raw CSV")
    args = parser.parse_args()
    cfg = load_config(args.config)

    if args.skip_download and raw_path(cfg).exists():
        df = load_raw(cfg)
    else:
        df = download(cfg)

    yearly = aggregate(df, cfg)
    for path in make_figure(yearly, cfg):
        print(f"Figure → {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
