"""Preprocess a CASAS file and write statistics and figures (command-line version of
notebooks/01_explore_aruba.ipynb).

    uv run python experiments/explore_aruba.py --raw data/raw/aruba/<file>

Writes
    data/processed/<name>_events.csv       event table in the shared format (ct2lab.data.events)
    results/tables/<name>_summary.txt      preprocessing report + overall statistics
    results/tables/<name>_label_stats.csv  per-label statistics
    results/figures/01_data_exploration/<name>_*.png   figures (committed snapshot, see --fig-dir)
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from ct2lab.data.aruba import PreprocessConfig, preprocess  # noqa: E402
from ct2lab.data.events import save_events  # noqa: E402
from ct2lab.data.exploration import (  # noqa: E402
    apply_style, label_stats, make_figures, save_figures, summary_lines)

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--raw", required=True, help="raw CASAS file")
    ap.add_argument("--name", default="aruba", help="prefix for output files")
    ap.add_argument("--fig-dir", default="results/figures/01_data_exploration",
                    help="folder for the figures, relative to the project root")
    ap.add_argument("--keep-leave-enter", action="store_true",
                    help="do not merge Leave_Home/Enter_Home into Outside")
    ap.add_argument("--keep-label", action="append", default=[],
                    help="do not drop this label (default drops Respirate)")
    args = ap.parse_args()

    cfg = PreprocessConfig(merge_outside=not args.keep_leave_enter)
    cfg.drop_labels = tuple(lab for lab in cfg.drop_labels if lab not in args.keep_label)
    events, report = preprocess(args.raw, cfg)

    tables = ROOT / "results" / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    save_events(events, ROOT / "data" / "processed" / f"{args.name}_events.csv")
    stats = label_stats(events)
    stats.to_csv(tables / f"{args.name}_label_stats.csv")
    lines = summary_lines(events, report)
    (tables / f"{args.name}_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    apply_style()
    save_figures(make_figures(events, stats), ROOT / args.fig_dir, args.name)

    print("\n".join(lines))
    print("\nPer-label statistics:")
    print(stats[["events", "total_hours", "median_min", "median_start_hour"]].to_string())


if __name__ == "__main__":
    main()
