# Decisions log

Record every decision that will need to be justified in the paper (dataset, preprocessing
parameters, algorithm settings, evaluation setup). One entry per decision; newest at the bottom.

| Date | Decision | Alternatives considered | Reason | Decided by |
| --- | --- | --- | --- | --- |
| 2026-11-26 | **Proposed:** use only the annotated `begin`/`end` markers; raw sensor readings are ignored | derive events from motion sensors | annotations are the ground truth for activities; sensors would need their own recognition step | proposed (Merlin), confirm 27.11 |
| 2026-11-26 | **Proposed:** overlaps resolved by "most recently started activity wins"; a nested activity splits the outer one (Sleeping, Bed_to_Toilet, Sleeping) | keep the outer activity whole and drop the nested one | keeps every annotated activity; alignment needs one event at a time | proposed (Merlin), confirm 27.11 |
| 2026-11-26 | **Proposed:** `Leave_Home` … `Enter_Home` (≤ 24 h apart) merged into one `Outside` event | keep both markers as separate short events | the time away is the meaningful event; two 30-second markers add no information | proposed (Merlin), confirm 27.11 |
| 2026-11-26 | **Proposed:** drop `Respirate` | keep it | very rare label; adds a symbol the alignment cannot learn | proposed (Merlin), confirm 27.11 |
| 2026-11-26 | **Proposed:** unannotated time stays a gap (no `Other` events) | insert `Other` for gaps > threshold | `Other` would become the most frequent symbol and dominate matches; gap length is kept in `gap_before_min` | proposed (Merlin), confirm 27.11 |
| 2026-11-26 | **Proposed:** chronological 80/20 history/test split, cut on an event boundary | random split, other ratios | no future information may leak into the history | proposed (Merlin), confirm 27.11 |
