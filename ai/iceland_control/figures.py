"""Figures for the Iceland dual-channel reconstruction and 91-day comparison."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator

PAPER = "#212b34"
MUTED = "#53616d"
GRID = "#dce2e6"
COLORS = {
    "community": "#126184",
    "quarantine": "#99531d",
    "historical": "#313c48",
    "routine": "#82909c",
    "q_only": "#398374",
    "contact_only": "#bb7731",
    "optimal": "#365e9d",
}
LAB = {
    "historical": "Reconstructed intervention",
    "routine": "Routine control",
    "q_only": "Quarantine only",
    "contact_only": "Contact reduction only",
    "optimal": "Cost-optimal combination",
}
STYLES = {
    "historical": "-",
    "routine": (0, (1.0, 2.4)),
    "optimal": "-",
    "q_only": (0, (4, 2)),
    "contact_only": (0, (6, 2, 1, 2)),
}
STYLE = {
    "font.family": "STIXGeneral",
    "font.size": 10.5,
    "mathtext.fontset": "stix",
    "axes.labelcolor": PAPER,
    "axes.edgecolor": "#909da7",
    "axes.linewidth": .65,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": PAPER,
    "pdf.fonttype": 42,
    "savefig.facecolor": "white",
    "axes.unicode_minus": True,
}


def panel(ax, tag, title):
    ax.set_title(f"({tag})  {title}", loc="left", fontsize=13, pad=7)
    ax.yaxis.grid(True, color=GRID, linewidth=.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="both", length=3, width=.65, pad=3)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5, min_n_ticks=3))


def save(fig, directory, name):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for suffix in ("png", "pdf"):
        fig.savefig(directory / f"{name}.{suffix}", dpi=240)
    plt.close(fig)


def set_dates(ax, dates):
    span = pd.date_range(dates[0], dates[-1], freq="D")
    ticks = [d for d in span if d.day in (1, 15)]
    ax.set_xticks(ticks, labels=[d.strftime("%d %b").lstrip("0") for d in ticks])
    ax.set_xlim(dates[0] - pd.Timedelta(days=.6), dates[-1] + pd.Timedelta(days=.6))


def plot_reconstruction(dates, observed_c, fitted_c, observed_q, fitted_q,
                        contact, quarantine, c0, q0, out):
    dates = pd.DatetimeIndex(dates)
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(2, 2, figsize=(10.0, 6.5), sharex=True)
        fig.subplots_adjust(left=.08, right=.98, bottom=.095, top=.85,
                            wspace=.22, hspace=.38)
        fig.text(.08, .951, "Iceland   |   Reconstructing contact and quarantine",
                 fontsize=19, ha="left", va="center")
        top = [
            (axes[0, 0], "a", "Diagnosed outside quarantine", "community", observed_c, fitted_c),
            (axes[0, 1], "b", "Already in quarantine at diagnosis", "quarantine", observed_q, fitted_q),
        ]
        ymax = max(np.max(a) for a in (observed_c, observed_q, fitted_c, fitted_q))
        for ax, letter, title, channel, observed, fitted in top:
            panel(ax, letter, title)
            ax.scatter(dates, observed, s=11, fc="white", ec="#7c8b95", lw=.65, zorder=2)
            ax.plot(dates, fitted, color=COLORS[channel], lw=1.9, zorder=3)
            ax.set_ylim(-.02 * ymax, ymax * 1.08)
            ax.set_ylabel("Cases per day")
        lower = [
            (axes[1, 0], "c", "Contact rate", contact, c0, "community", r"$c(t)$  (per day)"),
            (axes[1, 1], "d", "Quarantine fraction", quarantine, q0, "quarantine", r"$q(t)$"),
        ]
        for ax, letter, title, estimate, ref, channel, label in lower:
            panel(ax, letter, title)
            ax.axhline(ref, color=MUTED, lw=1.15, linestyle=(0, (4, 3)))
            ax.plot(dates, estimate, color=COLORS[channel], lw=1.9)
            ax.set_ylabel(label)
            ax.set_ylim(0, 1.0 if letter == "d" else 1.08 * max(np.max(estimate), ref))
            set_dates(ax, dates)
        handles = [
            Line2D([], [], marker="o", ls="", mfc="white", mec="#7c8b95", ms=4,
                   label="Observed daily count"),
            Line2D([], [], color=PAPER, lw=1.8, label="Reconstruction"),
            Line2D([], [], color=MUTED, ls=(0, (4, 3)), lw=1.15, label="Routine reference"),
        ]
        fig.legend(handles=handles, loc="center left", bbox_to_anchor=(.076, .896),
                   ncol=3, frameon=False, handlelength=2.4, columnspacing=2.0, borderpad=0)
        save(fig, out, "iceland_reconstruction")


def plot_comparison(main, wave, out):
    configs = [
        (main, "2020-09-01", ["historical", "routine"], ["a", "b"]),
        (wave, "2020-09-15", ["historical", "optimal", "q_only", "contact_only", "routine"], ["c", "d"]),
    ]
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(2, 2, figsize=(10.3, 7.6))
        fig.subplots_adjust(left=.082, right=.979, top=.756, bottom=.071,
                            hspace=.63, wspace=.26)
        fig.text(.082, .954, "Iceland   |   Infection burden and intervention cost",
                 fontsize=19, ha="left", va="center")
        handles = [Line2D([], [], color=COLORS[k], ls=STYLES[k], lw=2, label=LAB[k])
                   for k in ("historical", "routine", "optimal", "q_only", "contact_only")]
        fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.075, .919),
                   ncol=3, frameon=False, fontsize=10, handlelength=2.8,
                   columnspacing=1.8, borderpad=.1)
        fig.text(.082, .810, "1 September start   ·   91 days   ·   Routine reference: 1–14 September",
                 fontsize=12.5, va="center", fontweight="bold")
        fig.text(.082, .379, "15 September start   ·   77 days   ·   Routine reference: 15–21 September",
                 fontsize=12.5, va="center", fontweight="bold")
        for row, (curves, start, order, letters) in enumerate(configs):
            t0 = pd.Timestamp(start)
            tend = t0 + pd.Timedelta(days=curves["t"].max())
            if row == 0:
                # Only draw the routine path if the three threshold alternatives
                # coincide with it for both outcomes over the entire first window.
                ref = curves.loc[curves.strategy.eq("routine")].sort_values("t")
                for key in ("optimal", "q_only", "contact_only"):
                    other = curves.loc[curves.strategy.eq(key)].sort_values("t")
                    assert np.allclose(ref[["t", "cumulative", "J"]], other[["t", "cumulative", "J"]])
            for ax, letter, title, variable, units in zip(
                    axes[row], letters, ["Cumulative new infections", "Cumulative intervention cost"],
                    ["cumulative", "J"], ["People", r"Quadratic cost $J$ (days)"]):
                panel(ax, letter, title)
                for key in order:
                    d = curves.loc[curves.strategy.eq(key)].sort_values("t")
                    dates = t0 + pd.to_timedelta(d["t"], unit="D")
                    ax.plot(dates, d[variable], color=COLORS[key], ls=STYLES[key], lw=1.9,
                            zorder=3 if key == "historical" else 2)
                ax.set_ylabel(units)
                ax.set_xlim(t0, tend)
                ticks = [d for d in pd.date_range(t0, tend) if d.day in (1, 15)]
                ax.set_xticks(ticks, labels=[d.strftime("%d %b").lstrip("0") for d in ticks])
                ymax = max(1, ax.get_ylim()[1])
                ax.set_ylim(-.02 * ymax, ymax)
                ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
        fig.text(.082, .436, "All three threshold strategies follow routine control throughout the upper panels.",
                 fontsize=10.4, color=MUTED, ha="left", va="center")
        save(fig, out, "iceland_91day_comparison")


def main():
    out = Path(__file__).resolve().parent / "results"
    daily = pd.read_csv(out / "daily.csv", parse_dates=["date"])
    main_curves = pd.read_csv(out / "curves.csv")
    wave_curves = pd.read_csv(out / "wave_start_curves.csv")
    plot_reconstruction(
        daily["date"], daily["community_observed"], daily["community_fit"],
        daily["quarantine_observed"], daily["quarantine_fit"],
        daily["c_effective"], daily["q_effective"], daily["c0"].iloc[0],
        daily["q0"].iloc[0], out,
    )
    plot_comparison(main_curves, wave_curves, out)


if __name__ == "__main__":
    main()
