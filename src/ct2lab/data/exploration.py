"""Descriptive statistics and figures for an event table (see ct2lab.data.events).

Used by notebooks/01_explore_aruba.ipynb and experiments/explore_aruba.py.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

from ct2lab.data.events import chronological_split

# --- style ---------------------------------------------------------------------------------------
# Categorical slots in fixed order (validated colour-blind-safe palette). Labels get slots by total
# time, so every figure uses the same colour for the same label. Labels beyond 8 fold into "Other".
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
OTHER = "#9c9c9c"
ONE_HUE = "#257de0"
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = LinearSegmentedColormap.from_list(
    "blue", ["#f5f9ff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])

STYLE = {
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": TEXT_2, "axes.labelcolor": TEXT, "axes.titlecolor": TEXT,
    "xtick.color": TEXT_2, "ytick.color": TEXT_2, "text.color": TEXT,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False,
}


def apply_style() -> None:
    """Applies the project figure style to matplotlib."""
    plt.rcParams.update(STYLE)


def pretty(labels):
    return [str(lab).replace("_", " ") for lab in labels]


def label_colors(events: pd.DataFrame) -> dict[str, str]:
    order = events.groupby("label")["duration_min"].sum().sort_values(ascending=False).index
    return {lab: (SLOTS[i] if i < len(SLOTS) else OTHER) for i, lab in enumerate(order)}


# --- statistics ----------------------------------------------------------------------------------

def label_stats(events: pd.DataFrame) -> pd.DataFrame:
    g = events.groupby("label")
    d = g["duration_min"]
    start_hour = events["start"].dt.hour + events["start"].dt.minute / 60
    stats = pd.DataFrame({
        "events": g.size(),
        "total_hours": d.sum() / 60,
        "median_min": d.median(),
        "q25_min": d.quantile(0.25),
        "q75_min": d.quantile(0.75),
        "mean_min": d.mean(),
        "std_min": d.std(),
        "median_start_hour": start_hour.groupby(events["label"]).median(),
        "std_start_hour": start_hour.groupby(events["label"]).std(),
    })
    stats["share_of_labelled_time"] = stats["total_hours"] / stats["total_hours"].sum()
    return stats.sort_values("total_hours", ascending=False).round(3)


def summary_lines(events: pd.DataFrame, report) -> list[str]:
    t0, t1 = events["start"].iloc[0], events["end"].iloc[-1]
    span_h = (t1 - t0).total_seconds() / 3600
    days = events["start"].dt.normalize().nunique()
    gaps = events["gap_before_min"].dropna()
    history, test = chronological_split(events, 0.8)
    return [
        "PREPROCESSING", *report.lines(), "",
        "OVERALL",
        f"period:                    {t0:%Y-%m-%d} to {t1:%Y-%m-%d} ({days} days with events)",
        f"events:                    {len(events)}  ({len(events) / days:.1f} per day)",
        f"distinct labels:           {events['label'].nunique()}",
        f"labelled share of time:    {events['duration_min'].sum() / 60 / span_h:.1%}",
        f"gap before event, median:  {gaps.median():.1f} min (gaps > 60 min: {(gaps > 60).mean():.1%})",
        f"80/20 split:               {len(history)} history / {len(test)} test events"
        + (f", test starts {test['start'].iloc[0]:%Y-%m-%d %H:%M}" if len(test) else
           " (test set empty: recording too short)"),
    ]


def transition_matrix(events: pd.DataFrame) -> pd.DataFrame:
    """P(next label | current label), counted over consecutive events."""
    pairs = pd.crosstab(events["label"].iloc[:-1].values, events["label"].iloc[1:].values,
                        rownames=["from"], colnames=["to"])
    return pairs.div(pairs.sum(axis=1), axis=0)


# --- figures -------------------------------------------------------------------------------------

def fig_label_overview(events, stats):
    order = stats.index[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 0.32 * len(order) + 0.9), sharey=True)
    for ax, col, title in [(axes[0], "events", "Number of events"),
                           (axes[1], "total_hours", "Total time (hours)")]:
        vals = stats.loc[order, col]
        ax.barh(pretty(order), vals, color=ONE_HUE, height=0.7)
        ax.set_title(title, loc="left")
        ax.grid(axis="y", visible=False)
        for y, v in enumerate(vals):
            ax.text(v, y, f" {v:,.0f}", va="center", fontsize=8, color=TEXT_2)
        ax.margins(x=0.15)
    return fig


def fig_durations(events, stats):
    order = stats.sort_values("median_min").index
    data = [events.loc[events["label"] == lab, "duration_min"].clip(lower=0.1) for lab in order]
    fig, ax = plt.subplots(figsize=(7.2, 0.32 * len(order) + 0.9))
    ax.boxplot(data, orientation="horizontal", widths=0.55, showfliers=True, patch_artist=True,
               boxprops=dict(facecolor="#cce3fd", edgecolor=ONE_HUE, linewidth=1),
               medianprops=dict(color="#0e3d7e", linewidth=2),
               whiskerprops=dict(color=ONE_HUE), capprops=dict(color=ONE_HUE),
               flierprops=dict(marker="o", markersize=2.5, markerfacecolor=TEXT_2,
                               markeredgewidth=0, alpha=0.5))
    ax.set_yticks(range(1, len(order) + 1), pretty(order))
    ax.set_xscale("log")
    ticks = [0.5, 1, 2, 5, 10, 30, 60, 120, 300, 600]
    ax.set_xticks(ticks, ["30 s", "1 min", "2", "5", "10", "30", "1 h", "2 h", "5 h", "10 h"])
    ax.minorticks_off()
    ax.set_xlabel("Duration (log scale)")
    ax.set_title("Event duration per label", loc="left")
    ax.grid(axis="y", visible=False)
    return fig


def split_by_day(events):
    """Cut events at midnight -> (day, label, start_hour, length_hours) pieces."""
    pieces = []
    for label, start, end in events[["label", "start", "end"]].itertuples(index=False):
        s = start
        while s < end:
            day = s.normalize()
            e = min(end, day + pd.Timedelta(days=1))
            pieces.append((day, label, (s - day).total_seconds() / 3600,
                           (e - s).total_seconds() / 3600))
            s = e
    return pd.DataFrame(pieces, columns=["day", "label", "x", "w"])


def fig_actogram(events, colors, split_fraction=0.8):
    pieces = split_by_day(events)
    days = pd.date_range(pieces["day"].min(), pieces["day"].max(), freq="D")
    row = {d: i for i, d in enumerate(days)}
    pieces["row"] = pieces["day"].map(row)
    fig, ax = plt.subplots(figsize=(7.2, min(9.5, 1.2 + 0.035 * len(days))))
    for label, grp in pieces.groupby("label"):
        for r, g in grp.groupby("row"):
            ax.broken_barh(list(zip(g["x"], g["w"])), (r - 0.42, 0.84),
                           facecolors=colors[label], linewidth=0)
    ax.set_xlim(0, 24)
    ax.set_ylim(len(days) - 0.5, -0.5)
    ax.set_xticks(range(0, 25, 3), [f"{h:02d}:00" for h in range(0, 25, 3)])
    step = 7 if len(days) <= 70 else 14
    ax.set_yticks(range(0, len(days), step), [d.strftime("%d %b %y") for d in days[::step]])
    ax.set_xlabel("Time of day")
    ax.grid(axis="y", visible=False)
    _, test = chronological_split(events, split_fraction)
    if len(test):
        cut = test["start"].iloc[0]
        cut_row = row[cut.normalize()] + (cut - cut.normalize()).total_seconds() / 86400
        ax.axhline(cut_row - 0.5, color=TEXT, linewidth=1, linestyle=(0, (4, 3)))
        ax.text(24.2, cut_row - 0.5, "history ↑\ntest ↓", va="center", fontsize=7.5, color=TEXT)
    ax.set_title("Daily routine: one row per day, white = no annotated activity", loc="left")
    used = list(dict.fromkeys(colors))
    handles, seen = [], set()
    for lab in used:
        c = colors[lab]
        name = "Other" if c == OTHER else lab
        if name not in seen:
            handles.append(Patch(facecolor=c, label=name.replace("_", " ")))
            seen.add(name)
    # anchored a fixed distance (in font sizes) below the axis, independent of figure height
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0, 0), borderaxespad=4.2,
              ncol=5, fontsize=8, handlelength=1, columnspacing=1.2)
    return fig


def fig_start_times(events, stats):
    labels = list(stats.index)
    ncol = 3
    nrow = int(np.ceil(len(labels) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(7.2, 1.45 * nrow + 0.4), sharex=True)
    axes = np.atleast_1d(axes).ravel()
    hours = events["start"].dt.hour + events["start"].dt.minute / 60
    for ax, lab in zip(axes, labels):
        ax.hist(hours[events["label"] == lab], bins=np.arange(0, 24.5, 0.5),
                color=ONE_HUE, edgecolor="white", linewidth=0.4)
        ax.set_title(f"{lab.replace('_', ' ')}  (n={int(stats.loc[lab, 'events'])})",
                     loc="left", fontsize=8.5)
        ax.set_xlim(0, 24)
        ax.set_xticks(range(0, 25, 6))
        ax.grid(axis="x", visible=False)
        ax.tick_params(labelsize=7.5, labelbottom=True)
    for ax in axes[len(labels):]:
        ax.set_visible(False)
    fig.supxlabel("Start time (hour of day)", fontsize=9)
    fig.supylabel("Events", fontsize=9)
    fig.suptitle("When does each activity start?", x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    return fig


def fig_transitions(events, stats):
    order = list(stats.index)
    tm = transition_matrix(events).reindex(index=order, columns=order).fillna(0)
    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    im = ax.imshow(tm.values, cmap=SEQ, vmin=0, vmax=1)
    short = [lab.replace("_", " ") for lab in order]
    ax.set_xticks(range(len(order)), short, rotation=40, ha="right")
    ax.set_yticks(range(len(order)), short)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for i in range(len(order)):
        for j in range(len(order)):
            v = tm.values[i, j]
            if v >= 0.1:
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                        color="white" if v > 0.55 else TEXT)
    ax.set_xlabel("Next event")
    ax.set_ylabel("Current event")
    ax.set_title("Transition probabilities (values ≥ 0.10 shown)", loc="left")
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=7.5)
    return fig


def fig_gaps(events):
    gaps = events["gap_before_min"].dropna()
    pos = gaps[gaps > 0]
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    if len(pos):
        bins = np.logspace(np.log10(max(pos.min(), 0.05)), np.log10(pos.max()), 40)
        ax.hist(pos, bins=bins, color=ONE_HUE, edgecolor="white", linewidth=0.4)
    ax.set_xscale("log")
    ticks = [0.1, 1, 10, 60, 600, 1440]
    ax.set_xticks(ticks, ["6 s", "1 min", "10 min", "1 h", "10 h", "1 day"])
    ax.set_xlabel("Gap between the end of one event and the start of the next (log scale)")
    ax.set_ylabel("Events")
    ax.grid(axis="x", visible=False)
    ax.set_title(f"Gaps before events  (median {gaps.median():.1f} min, "
                 f"{(gaps <= 0).mean():.0%} back-to-back)", loc="left")
    return fig


def make_figures(events: pd.DataFrame, stats: pd.DataFrame | None = None) -> dict[str, plt.Figure]:
    """All exploration figures, keyed by short name."""
    stats = label_stats(events) if stats is None else stats
    colors = label_colors(events)
    return {
        "labels": fig_label_overview(events, stats),
        "durations": fig_durations(events, stats),
        "actogram": fig_actogram(events, colors),
        "start_times": fig_start_times(events, stats),
        "transitions": fig_transitions(events, stats),
        "gaps": fig_gaps(events),
    }


def save_figures(figs: dict[str, plt.Figure], out: str | Path, prefix: str) -> None:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, fig in figs.items():
        fig.savefig(out / f"{prefix}_{name}.png")
