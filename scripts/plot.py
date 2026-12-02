"""Time-series figure: one panel per entry in cfg.PANELS (e.g. temperature, snowfall).

Classic journal style: white background, thin closed black frame, inward ticks on
the bottom and left axes, matplotlib's default font, no gridlines, framed legend.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MultipleLocator

from common import FIG_DIR

TEMP_COLOR = "#1f4e9c"
SNOW_COLOR = "#7f9fcf"

STYLE = {
    "font.size": 9,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7.5,
    "axes.linewidth": 0.6,
    "axes.edgecolor": "black",
    "axes.grid": False,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": False,
    "ytick.right": False,
    "xtick.minor.visible": False,
    "ytick.minor.visible": False,
    "xtick.major.size": 3.5,
    "ytick.major.size": 3.5,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": True,
    "legend.fancybox": False,
    "legend.edgecolor": "black",
    "legend.framealpha": 1.0,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
}


def _trend_line(ax, years, values, unit):
    """Draw the least-squares linear trend, labelled in the legend with its slope per decade."""
    slope, intercept = np.polyfit(years, values, 1)
    x = np.array([years.min(), years.max()])
    ax.plot(x, slope * x + intercept, color="black", lw=0.9, ls="--", zorder=3,
            label=f"Trend ({slope * 10:+.2f} {unit} per decade)")


def _highlight_latest(ax, years, values, fmt, color):
    ax.plot(years[-1], values[-1], "o", ms=5, mfc="white", mec=color, mew=1.2, zorder=4)
    ax.annotate(
        f"{years[-1]}: {fmt.format(values[-1])}",
        xy=(years[-1], values[-1]), xytext=(-7, 0), textcoords="offset points",
        ha="right", va="center", fontsize=8, color=color,
    )


def _temperature(ax, yearly, cfg):
    years, vals = yearly.index.values, yearly["temp_mean"].values
    ax.plot(years, vals, color=TEMP_COLOR, lw=1.0, marker="o", ms=2.8, zorder=2,
            label=f"{cfg.PERIOD_LABEL} mean")
    _trend_line(ax, years, vals, "°C")
    _highlight_latest(ax, years, vals, "{:.1f} °C", TEMP_COLOR)
    ax.set_ylabel("Mean temperature (°C)")


def _snowfall(ax, yearly, cfg):
    years, vals = yearly.index.values, yearly["snow_total"].values
    ax.bar(years, vals, width=0.75, color=SNOW_COLOR, edgecolor="black", lw=0.4,
           zorder=2, label="Total snowfall")
    _trend_line(ax, years, vals, "cm")
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Total snowfall (cm)")


PANEL_FUNCS = {"temperature": _temperature, "snowfall": _snowfall}


def make_figure(yearly: pd.DataFrame, cfg) -> list:
    years = yearly.index.values
    n = len(cfg.PANELS)
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(
            n, 1, sharex=True, squeeze=False,
            figsize=(7, 1.2 + 2.3 * n), layout="constrained",
        )
        axes = axes[:, 0]
        for ax, panel in zip(axes, cfg.PANELS):
            PANEL_FUNCS[panel](ax, yearly, cfg)
            # Headroom so the legend sits clear of the data
            lo, hi = ax.get_ylim()
            ax.set_ylim(lo, hi + 0.18 * (hi - lo))
            legend = ax.legend(loc="upper left", bbox_to_anchor=(0.02, 0.96), ncol=2,
                               borderpad=0.4, handlelength=2.0, columnspacing=1.5)
            legend.get_frame().set_linewidth(0.6)
        axes[-1].set_xlim(years.min() - 1, years.max() + 1)
        axes[-1].xaxis.set_major_locator(MultipleLocator(10))
        axes[-1].set_xlabel("Year")

        if n > 1:
            for i, ax in enumerate(axes):
                ax.text(0.99, 0.96, f"({chr(97 + i)})", transform=ax.transAxes,
                        ha="right", va="top")

        title = cfg.TITLE.format(
            period=cfg.PERIOD_LABEL, location=cfg.LOCATION_NAME,
            start=years.min(), end=years.max(),
        )
        fig.suptitle(title, fontsize=10)
        bottom = 0.03 * 2 / n  # reserve a fixed-height strip for the watermark
        fig.get_layout_engine().set(h_pad=0.06, rect=(0, bottom, 1, 1 - bottom))
        fig.text(0.99, 0.008 * 2 / n, f"{cfg.AUTHOR}  |  Data: {cfg.DATA_SOURCE}",
                 ha="right", va="bottom", fontsize=6.5, color="0.4")

        FIG_DIR.mkdir(parents=True, exist_ok=True)
        paths = []
        for ext in cfg.FIG_FORMATS:
            path = FIG_DIR / f"{cfg.OUTPUT_NAME}.{ext}"
            fig.savefig(path, dpi=cfg.DPI)
            paths.append(path)
        plt.close(fig)
    return paths
