"""Preprocessing for the CASAS Aruba dataset (also works for other CASAS homes in the same format).

Two raw formats are supported (one sensor reading per line, activity markers on some lines):

    original CASAS release (whitespace-separated)
        2010-11-04 00:03:50.209589 M003 ON Sleeping begin
        2010-11-04 00:03:57.399391 M003 OFF
        2010-11-04 05:40:51.303739 M004 ON Sleeping end

    Zenodo release (comma-separated)
        2012-07-20,11:09:18.9523,Bathroom,ON,Toilet="begin"
        2012-07-20,11:09:20.156992,Bathroom,OFF
        2012-07-20,11:10:01.751574,Bathroom,ON,Toilet          <- bare label, no begin/end

Only begin/end markers become events. Bare labels (single tagged sensor lines outside any
begin/end interval) have no duration; they are counted in the report but not used.

Pipeline (each step is configurable via PreprocessConfig; chosen settings: docs/decisions.md):

1. read_annotations   keep only lines with an activity marker (begin/end)
2. pair_intervals     pair each "X begin" with the next "X end"; count what cannot be paired
3. linearize          resolve overlaps so exactly one activity is active at a time
                      (a nested activity, e.g. Bed_to_Toilet during Sleeping, splits the outer one)
4. merge_outside      Leave_Home ... Enter_Home  ->  one "Outside" event
5. drop labels        e.g. Respirate (very rare); dropped events become gaps
6. make_events        sort, compute duration_min and gap_before_min

Gaps (time with no annotated activity) are kept as gaps; no "Other" events are inserted.

Entry points: notebooks/01_explore_aruba.ipynb and experiments/explore_aruba.py.
"""

from __future__ import annotations

import heapq
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from ct2lab.data.events import make_events, validate_events

MARKERS = ("begin", "end")
_CSV_MARKER = re.compile(r'^(\S+?)="?(begin|end)"?$')


@dataclass
class PreprocessConfig:
    merge_outside: bool = True
    leave_label: str = "Leave_Home"
    enter_label: str = "Enter_Home"
    outside_label: str = "Outside"
    max_outside_hours: float = 24.0
    drop_labels: tuple[str, ...] = ("Respirate",)
    min_duration_sec: float = 0.0  # events this short or shorter are dropped


@dataclass
class PreprocessReport:
    raw_lines: int = 0
    annotation_lines: int = 0
    unparsable_lines: int = 0
    intervals: int = 0
    issues: Counter = field(default_factory=Counter)

    def lines(self) -> list[str]:
        out = [
            f"raw lines read:                   {self.raw_lines}",
            f"annotation lines:                 {self.annotation_lines}",
            f"unparsable lines skipped:         {self.unparsable_lines}",
            f"paired intervals:                 {self.intervals}",
        ]
        out += [f"{k + ':':34s}{v}" for k, v in sorted(self.issues.items())]
        return out


# --- 1. read -------------------------------------------------------------------------------------

def read_annotations(path: str | Path, report: PreprocessReport | None = None) -> pd.DataFrame:
    """Return a DataFrame (timestamp, label, marker, line_no) of all begin/end markers."""
    report = report or PreprocessReport()
    rows = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line_no, line in enumerate(f, start=1):
            report.raw_lines += 1
            parsed = _parse_line(line, report)
            if parsed:
                rows.append((*parsed, line_no))
    df = pd.DataFrame(rows, columns=["timestamp", "label", "marker", "line_no"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], format="mixed", errors="coerce")
    bad = df["timestamp"].isna()
    report.unparsable_lines += int(bad.sum())
    df = df[~bad].sort_values(["timestamp", "line_no"], kind="stable").reset_index(drop=True)
    report.annotation_lines = len(df)
    return df


def _parse_line(line: str, report: PreprocessReport):
    """Return (timestamp string, label, marker) for a begin/end line, else None."""
    line = line.strip()
    if "," in line:  # Zenodo format: date,time,sensor,value[,Label="begin"]
        f = line.split(",")
        if len(f) < 5 or not f[4]:
            return None
        m = _CSV_MARKER.match(f[4].strip())
        if not m:
            report.issues["bare labels ignored (no begin/end)"] += 1
            return None
        return f"{f[0]} {f[1]}", m.group(1), m.group(2)
    tokens = line.split()  # original format: date time sensor value [Label begin|end]
    if len(tokens) >= 6 and tokens[-1] in MARKERS:
        return f"{tokens[0]} {tokens[1]}", tokens[-2], tokens[-1]
    if len(tokens) == 5:
        report.issues["bare labels ignored (no begin/end)"] += 1
    return None


# --- 2. pair -------------------------------------------------------------------------------------

def pair_intervals(ann: pd.DataFrame, report: PreprocessReport | None = None) -> pd.DataFrame:
    """Pair begin/end markers per label. Returns (label, start, end, order) intervals."""
    report = report or PreprocessReport()
    open_begin: dict[str, pd.Timestamp] = {}
    intervals = []
    for ts, label, marker in ann[["timestamp", "label", "marker"]].itertuples(index=False):
        if marker == "begin":
            if label in open_begin:
                report.issues["begin without end"] += 1  # earlier begin is discarded
            open_begin[label] = ts
        else:
            start = open_begin.pop(label, None)
            if start is None:
                report.issues["end without begin"] += 1
            elif ts <= start:
                report.issues["zero/negative duration"] += 1
            else:
                intervals.append((label, start, ts))
    report.issues["begin without end"] += len(open_begin)
    report.intervals = len(intervals)
    out = pd.DataFrame(intervals, columns=["label", "start", "end"])
    out["order"] = range(len(out))
    return out


# --- 3. linearize --------------------------------------------------------------------------------

def linearize(intervals: pd.DataFrame, report: PreprocessReport | None = None) -> pd.DataFrame:
    """Resolve overlaps: at every moment the most recently started open activity is active.

    A fully nested activity therefore splits the outer one into two events
    (Sleeping, Bed_to_Toilet, Sleeping). A partial overlap shortens the earlier activity.
    """
    report = report or PreprocessReport()
    if intervals.empty:
        return intervals[["label", "start", "end"]].copy()
    iv = intervals.sort_values(["start", "order"], kind="stable").reset_index(drop=True)
    earlier_end = iv["end"].cummax().shift()
    report.issues["overlapping intervals resolved"] += int((iv["start"] < earlier_end).sum())

    labels, ends = iv["label"].tolist(), iv["end"].tolist()
    bounds = sorted(set(iv["start"]).union(iv["end"]))
    active: list[tuple[int, int, int]] = []  # max-heap on (start, order) via negation
    nxt, segments = 0, []  # segments: [interval index, start, end]
    for t0, t1 in zip(bounds[:-1], bounds[1:]):
        while nxt < len(iv) and iv.at[nxt, "start"] <= t0:
            heapq.heappush(active, (-iv.at[nxt, "start"].value, -iv.at[nxt, "order"], nxt))
            nxt += 1
        while active and ends[active[0][2]] <= t0:  # lazily drop finished intervals
            heapq.heappop(active)
        if not active:
            continue  # nothing annotated here -> gap
        top = active[0][2]
        if segments and segments[-1][0] == top and segments[-1][2] == t0:
            segments[-1][2] = t1
        else:
            segments.append([top, t0, t1])
    return pd.DataFrame([(labels[i], s, e) for i, s, e in segments],
                        columns=["label", "start", "end"])


# --- 4. Outside ----------------------------------------------------------------------------------

def merge_outside(events: pd.DataFrame, cfg: PreprocessConfig,
                  report: PreprocessReport | None = None) -> pd.DataFrame:
    """Replace "Leave_Home, (gap), Enter_Home" by one Outside event covering both."""
    report = report or PreprocessReport()
    rows = events[["label", "start", "end"]].values.tolist()
    out, i = [], 0
    max_gap = pd.Timedelta(hours=cfg.max_outside_hours)
    while i < len(rows):
        label, start, end = rows[i]
        if (label == cfg.leave_label and i + 1 < len(rows)
                and rows[i + 1][0] == cfg.enter_label
                and rows[i + 1][1] - end <= max_gap):
            out.append([cfg.outside_label, start, rows[i + 1][2]])
            report.issues["Outside events created"] += 1
            i += 2
            continue
        if label in (cfg.leave_label, cfg.enter_label):
            report.issues[f"unpaired {label} kept"] += 1
        out.append([label, start, end])
        i += 1
    return pd.DataFrame(out, columns=["label", "start", "end"])


# --- full pipeline -------------------------------------------------------------------------------

def preprocess(path: str | Path, cfg: PreprocessConfig | None = None):
    """Raw CASAS file -> (events, report)."""
    cfg = cfg or PreprocessConfig()
    report = PreprocessReport()
    ann = read_annotations(path, report)
    iv = pair_intervals(ann, report)
    ev = linearize(iv, report)
    if cfg.merge_outside:
        ev = merge_outside(ev, cfg, report)
    if cfg.drop_labels:
        mask = ev["label"].isin(cfg.drop_labels)
        for lab, n in ev.loc[mask, "label"].value_counts().items():
            report.issues[f"dropped label {lab}"] += int(n)
        ev = ev[~mask]
    dur = (ev["end"] - ev["start"]).dt.total_seconds()
    short = dur <= cfg.min_duration_sec
    report.issues["dropped (too short)"] += int(short.sum())
    ev = make_events(ev[~short])
    validate_events(ev)
    return ev, report
