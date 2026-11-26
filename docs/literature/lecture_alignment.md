# Lecture notes: "Alignment for Context Prediction" (I. König, ComTec)

Notes on the 116-slide lecture, plus remarks on what matters for our project.
Prepared by Merlin Möller with AI assistance (see `ai_log.md`). Slide numbers in brackets.

## 1. Why prediction [3–21]

- Examples: preheating a home before someone comes home; optimised battery charging; EV charging
  (how much charge, how long, how far); patient / elderly monitoring (unusual behaviour = gap
  between prediction and reality); protection of vulnerable road users.
- **General rule [21]:** a prediction is needed when an action has to start *before* a state
  occurs — because the action takes time, or because we want to prevent the state.

## 2. From sensor data to context [22–28]

- Chain: sensor → sensor values → context source (e.g. user activity) → context value
  (e.g. walking) → context prediction (e.g. alignment) → predicted context value.
- Abstraction levels: voltage → °C → {cold, warm, hot}. Prediction works on the semantic level.

## 3. Ordinal vs. nominal [29–35]

- Ordinal (1, 2, 4, 8, 16): rules and arithmetic apply, the next value can be calculated.
- Nominal (hot, cold, warm): no order, no distance ("what follows cold?"). Only frequencies and
  patterns remain. Most context values are nominal.

## 4. Problems with time series [36–42]

- **Disturbances:** wrong values (sensor errors, people not repeating exactly).
- **Gaps:** missing samples.
- Both always occur; human behaviour is "similar to itself but not identical" → the algorithm
  must tolerate them.

## 5. Alignment [43–78]

- Proposed for context prediction at this chair. Advantages: works on nominal values; tolerates
  gaps and mismatches.
- Origin: bioinformatics. Global alignment (Needleman–Wunsch) compares whole sequences; local
  alignment (Smith–Waterman) finds a short pattern inside a long sequence.
- **Idea:** align the recently observed values (e.g. `B A C`) against the history; the value
  that follows the best match is the prediction.
- **Algorithm:**
  - table: recent sequence as rows (i = 1..m), history as columns (j = 1..n)
  - initialise first row **and** first column with 0
  - `v(i,j) = min{ v(i-1,j-1) + d(i,j), v(i-1,j) + penalty, v(i,j-1) + penalty }`,
    d = 0 on match, penalty otherwise; penalty = 1
  - minimum in the last row → its column is where the best match ends → next history value is
    the prediction
  - backtracking from that cell gives where the match starts
- [77]: low values at the very start of the last row are **"too early" and ignored**.

## 6. Multiple context sources [79–99]

- Several sources in parallel (activity, location, temperature, …).
- **Mapping approach:** combine sources into one joint symbol per step → loses information.
- **Multi-alignment approach:** align each source separately, use the matches to predict the target.
- Experiment (location, 41 places + temperature): 1 source 69 %; 2 sources: mapping 69 %,
  multi-alignment 76 % [99].

## 7. Selecting beneficial sources: predictability [100–108]

- **Predictability Π_max** = upper bound of prediction accuracy, via Fano's inequality (Song et al.):
  `H(X) = -Π log2 Π - (1-Π) log2((1-Π)/(N-1))`, N = alphabet size.
- Entropy estimated with a Lempel–Ziv-type estimator:
  `H_est = ( (1/n) · Σ Λ_i )^(-1) · ln n`, Λ_i = length of the shortest substring starting at i that
  has not appeared before.
- Choose the source combination with the highest predictability. Mostly tracks accuracy, but the
  best combination is user-dependent.

## 8. Stability against disturbances [109–115]

- Idea from communication technology: redundant channels → robustness.
- Experiment: 2 persons, 4 sources (activity, floor level, noise level, room), >3800 data points
  each; disturbances artificially added to the history in steps 0–50 %.
- Four sources degrade more slowly than one.

## Remarks for our project

1. **"Too early" rule needs a decision.** With the first column at 0, a match may start halfway
   through the recent sequence for free. Near the start of the history this gives artificially
   cheap matches. Options: ignore end positions j < m, or initialise the first column with
   i · penalty (forces the whole recent sequence to be matched). → `docs/decisions.md`, ask in Q&A.
2. **"Too late" case.** A match ending in the last history column has no successor → needs a rule.
3. **Ties → motivation for k-best.** On real data several end positions will share the lowest cost.
   The lecture does not say which wins. Aggregating the successors of all tied / k-best matches
   (e.g. median time) is a clean motivation for our extension.
4. **Backtracking matters more for time prediction.** The start column tells how long the matched
   history segment lasted vs. our recent sequence → possible time-scaling factor
   (time-until-next-event workstream).
5. **Time-sampled vs. event-based history.** The lecture's examples use one symbol per time step,
   so "when" is implicit (count steps). Our plan stores events (label, start, duration). Both are
   valid; state the difference in the paper and ask in Q&A.
6. **Pitch for the introduction:** alignment exists because contexts are nominal; our extension
   adds an ordinal quantity (time) on top of a nominal matcher.
7. **Predictability as an evaluation add-on.** Compute Π_max for Aruba and the synthetic data →
   "we reach X % of a theoretical maximum of Y %". Cheap, and it uses the supervisor's own method.
8. **Noise experiment template.** Slides 112–114 add 0–50 % disturbances in 10 % steps. Our
   synthetic-noise sweep can reuse that scale and cite [1].
9. **Motivation examples** (heating, charging) are time predictions: knowing *that* someone comes
   home is useless for heating without knowing *when*. Cite original sources, not the slides.

## References from the lecture (reading order)

| # | Reference | Use for us |
| --- | --- | --- |
| 4 | S. Sigg, PhD thesis, Univ. Kassel, 2007 (free online) | **Read first**: origin of alignment prediction, history/window definitions, evaluation |
| 1 | König, Klein, David, "On the Stability of Context Prediction", AwareCast workshop, UbiComp 2013 | Methodology for our noise experiment |
| 5 | I. König, PhD thesis, Univ. Kassel, 2016 | Full current method incl. predictability |
| 2 | König, Voigtmann, Klein, David, Context 2011, Springer LNAI 6967, pp. 159–172 | Multi-source; skim results |
| 3 | Lau, König, David et al., IEEE ISWCS 2010, pp. 810–814 | Motivation only |

Citation requirement (≥ 3 IEEE/ACM): only [3] is clearly IEEE and tangential; check whether [1]
is in the ACM UbiComp adjunct proceedings. Guaranteed three: Sigg et al. 2010 (IEEE Pervasive
Computing), Cook et al. 2013 (IEEE Computer), Minor et al. 2015 (ACM KDD) — all in
`paper/references.bib`.

## Questions for Q&A (10 Dec)

- How are "too early" and "too late" matches handled?
- Which match wins on a tie?
- Is the history time-sampled or event-based in your implementation?
- Is there reference code (e.g. from the thesis) we could compare against?
