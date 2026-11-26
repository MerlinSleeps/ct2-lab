"""Shared event format used by every workstream.

One row per event, sorted by start time, no overlaps:

    label          str        context value, e.g. "Sleeping"
    start          datetime   start of the event
    end            datetime   end of the event (end > start)
    duration_min   float      (end - start) in minutes
    gap_before_min float      minutes since the previous event ended (NaN for the first event)

Stored as CSV. `save_events` validates the table before writing; `load_events` parses the dates
and validates the table after reading.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

EVENT_COLUMNS = ["label", "start", "end", "duration_min", "gap_before_min"]


def make_events(df: pd.DataFrame) -> pd.DataFrame:
    """Sort events and (re)compute the derived columns. Expects label, start, end."""
    out = df[["label", "start", "end"]].copy()
    out["start"] = pd.to_datetime(out["start"])
    out["end"] = pd.to_datetime(out["end"])
    out = out.sort_values(["start", "end"], kind="stable").reset_index(drop=True)
    out["duration_min"] = (out["end"] - out["start"]).dt.total_seconds() / 60.0
    out["gap_before_min"] = (out["start"] - out["end"].shift()).dt.total_seconds() / 60.0
    return out[EVENT_COLUMNS]


def validate_events(events: pd.DataFrame) -> None:
    """Raise ValueError if the table violates the event format."""
    missing = set(EVENT_COLUMNS) - set(events.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if events.empty:
        return
    if not events["start"].is_monotonic_increasing:
        raise ValueError("events are not sorted by start time")
    if (events["end"] <= events["start"]).any():
        raise ValueError("events with end <= start")
    overlap = events["start"].iloc[1:].values < events["end"].iloc[:-1].values
    if overlap.any():
        raise ValueError(f"{int(overlap.sum())} overlapping events")


def save_events(events: pd.DataFrame, path: str | Path) -> None:
    validate_events(events)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    events.to_csv(path, index=False, date_format="%Y-%m-%d %H:%M:%S.%f")


def load_events(path: str | Path) -> pd.DataFrame:
    events = pd.read_csv(path, parse_dates=["start", "end"])
    validate_events(events)
    return events


def chronological_split(events: pd.DataFrame, train_fraction: float = 0.8):
    """Split into (history, test) by time. The cut falls on an event boundary; never shuffle."""
    if not 0 < train_fraction < 1:
        raise ValueError("train_fraction must be between 0 and 1")
    t0, t1 = events["start"].iloc[0], events["end"].iloc[-1]
    cut = t0 + (t1 - t0) * train_fraction
    history = events[events["start"] < cut].reset_index(drop=True)
    test = events[events["start"] >= cut].reset_index(drop=True)
    return history, test
