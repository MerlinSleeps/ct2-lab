# 01 – Data exploration (CASAS Aruba)

First results of the data processing, 26.11.2026. Produced by `notebooks/01_explore_aruba.ipynb`
(or `experiments/explore_aruba.py`) with the proposed preprocessing defaults from `docs/decisions.md`.
Interpretation and exact numbers: `docs/data_findings.md`.

| File | Content |
| --- | --- |
| `aruba_labels.png` | Number of events and total time per activity label |
| `aruba_actogram.png` | Daily routine: one row per day, coloured by activity; dashed line = start of the test period |
| `aruba_start_times.png` | Start-time distribution (hour of day) per activity |
| `aruba_durations.png` | Duration distribution per activity (log scale) |
| `aruba_transitions.png` | Transition probabilities P(next activity \| current activity) |
| `aruba_gaps.png` | Distribution of the gaps between consecutive events (log scale) |

The folder is tracked in git; re-running the notebook overwrites the files.
