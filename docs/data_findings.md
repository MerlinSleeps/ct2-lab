# Data findings: CASAS Aruba

Status: 26.11.2026 · Data: Zenodo record 17180309, `aruba.txt` · Preprocessing: proposed defaults
(`docs/decisions.md`) · Reproduce the figures and statistics with `notebooks/01_explore_aruba.ipynb`.

Section 1 collects first impressions from looking at the figures. Section 2 holds the measured facts
they were checked against. Section 3 lists what follows for the project.

---

## 1. First observations (exploration of the figures, 26.11., Merlin)

1. **Most time goes to Relax, Sleeping and Outside**, which seems natural for a person at home.
   The low counts for Work and for Enter/Leave Home looked suspicious: possibly a labelling issue,
   and one would expect "Outside" to partly mean "working".
   → Not a labelling issue, see 2.5; Work happens at home, see 2.6.
2. **Daily routine:** wake-up around 06:00–08:00, bedtime around 22:00–24:00. Bedtime seems to shift
   from late to earlier over the months. Outliers exist, most notably in early April a night from about
   03:00 to 11:00, with no outing that day.
   → Shift confirmed, see 2.4; the April nights and similar ones, see 2.9.
3. **Recurring chains:** Bed_to_Toilet is followed by Sleeping; Meal_Preparation, Eating and
   Wash_Dishes appear together.
   → Confirmed for Bed_to_Toilet; the meal chain is weaker than it looks, see 2.7.
4. **Transition matrix:** besides Bed_to_Toilet → Sleeping (0.98), Relax is most often followed by
   more Relax or by Meal_Preparation, presumably because Relax lasts long.
   → The Relax → Relax transitions come from fragmented annotation, not from long durations, see 2.8.

**Open question:** who was observed (age, working, living alone)? → See 2.1.

---

## 2. Data findings

### 2.1 Dataset and resident

- One resident, described as a **"community-dwelling older adult"** (Zenodo 15708568, homes table).
  Age, gender, occupation and household details are not given there.
- The original CASAS README reportedly describes a woman whose children and grandchildren visit
  regularly. **Not yet verified**; check the README in `aruba.zip` (casas.wsu.edu) before citing.
- Recording: 04.11.2010 to 11.06.2011, **220 days**. Sensors: motion (M, ~1.6 M readings),
  temperature (T), doors D001 front, D002 back, D004 garage (see `data/raw/floorplans/floorplans/aruba.jpg`).
- For the paper, the safe description is "a single older adult living independently".

### 2.2 Preprocessing outcome

| Step | Count |
| --- | --- |
| Raw lines | 1,719,558 |
| Annotation lines (begin/end) | 12,954 |
| Paired intervals | 6,440 |
| Begin without end / end without begin | 37 / 37 |
| Overlapping intervals resolved | 56 |
| Leave_Home … Enter_Home merged into Outside | 425 |
| Respirate dropped | 6 |
| **Events after preprocessing** | **6,043 (27.5 per day)** |
| Share of the recording covered by events | 81.1 % |
| History / test (80/20, chronological) | 4,897 / 1,146 events; test starts 29.04.2011 |

### 2.3 Activities

| Label | Events | Total time (h) | Median duration (min) | Share of labelled time |
| --- | ---: | ---: | ---: | ---: |
| Relax | 2,928 | 1,617 | 21.8 | 37.8 % |
| Sleeping | 398 | 1,598 | 258.3 | 37.3 % |
| Outside | 425 | 742 | 93.5 | 17.3 % |
| Meal_Preparation | 1,604 | 206 | 5.3 | 4.8 % |
| Work | 171 | 49 | 9.3 | 1.1 % |
| Eating | 258 | 42 | 6.6 | 1.0 % |
| Housekeeping | 35 | 11 | 10.4 | 0.3 % |
| Wash_Dishes | 64 | 8 | 4.9 | 0.2 % |
| Bed_to_Toilet | 156 | 7 | 2.6 | 0.2 % |

Two unpaired Leave_Home and two unpaired Enter_Home events remain as separate labels.

### 2.4 Sleep and daily rhythm

Per night (all Sleeping events assigned to the night they belong to): median bedtime **23:54**
(IQR 22:49–00:19), median wake-up **07:02** (IQR 06:01–08:05).

| Month | Nights | Median bedtime | Median wake-up | Sleeping events per night |
| --- | ---: | ---: | ---: | ---: |
| Nov 2010 | 28 | 23:56 | 08:18 | 2.3 |
| Dec 2010 | 31 | 23:00 | 07:01 | 2.1 |
| Jan 2011 | 30 | 00:09 | 07:59 | 1.6 |
| Feb 2011 | 28 | 00:09 | 07:13 | 1.5 |
| Mar 2011 | 31 | 00:05 | 07:05 | 1.8 |
| Apr 2011 | 30 | 23:43 | 06:36 | 1.7 |
| May 2011 | 31 | 22:37 | 06:01 | 1.7 |
| Jun 2011 | 11 | 22:17 | 05:19 | 1.8 |

- From April on, bedtime moves about 1.5 h earlier and wake-up about 2 h earlier. **The test period
  (from 29.04.) falls into this changed phase.**
- 132 of 220 nights contain at least one Bed_to_Toilet event; Sleeping is therefore often split into
  several events per night by the annotation itself (overlap resolution added only 56 cases).
- Events per day are the same on weekdays and weekends (27.6 vs 27.2).

### 2.5 Outings (Outside)

- The raw file contains **431 Leave_Home and 431 Enter_Home pairs** (about 2 per day). The low counts in
  the label figure are an effect of our preprocessing, which merges each pair into one Outside event.
- **Labelling completeness check:** every opening of an outer door followed by ≥ 30 min without any
  motion inside: 297 cases, of which **290 (98 %) are labelled Outside**. Only 7 are not; 3 of these
  fall on one night (16.11.2010). With ≥ 60 min: 251 of 254 labelled.
- 416 of 431 departures go through **D004, the garage door**.
- Outing duration: median 93 min (IQR 17–167 min).
- Outings per day: 0 on 32 days, 1 on 60, 2 on 68, 3 or more on 60.
- By weekday: most on Friday (81) and Tuesday (79), fewest on Saturday (39).

### 2.6 Work happens at home

89 % of the motion during Work events comes from the two office sensors (M026: 62 %, M027: 27 %).
Work is desk activity in the home office (median 9 min), not employment. Since all labels come from
sensors inside the apartment, "Outside" only means "not at home".

### 2.7 Transitions (P(next | current))

| From → to | Probability |
| --- | ---: |
| Bed_to_Toilet → Sleeping | 0.98 |
| Sleeping → Bed_to_Toilet | 0.39 |
| Wash_Dishes → Relax | 0.69 |
| Relax → Relax | 0.63 |
| Meal_Preparation → Relax | 0.46 |
| Eating → Relax | 0.34 |
| Outside → Relax | 0.32 |
| Work → Relax | 0.31 |
| Relax → Meal_Preparation | 0.19 |
| Eating → Wash_Dishes | 0.15 |
| Meal_Preparation → Eating | 0.12 |

The full chain Meal_Preparation → Eating → Wash_Dishes is rare: 1,604 Meal_Preparation events, but only
258 Eating and 64 Wash_Dishes events. Most meal preparation is not followed by a labelled meal.

### 2.8 Fragmented annotation

Share of events followed by an event with the **same** label:

| Label | Events | Followed by same | Median gap to the next same-label event |
| --- | ---: | ---: | ---: |
| Relax | 2,928 | 63 % | 3.9 min |
| Meal_Preparation | 1,604 | 36 % | 2.5 min |
| Outside | 425 | 24 % | 5.5 min |
| Work | 171 | 22 % | 5.2 min |
| Eating | 258 | 12 % | 1.2 min |

77 % of the gaps between two Relax events are ≤ 10 min. One longer Relax period is therefore often
annotated as several short pieces.

### 2.9 Irregular nights

12 nights start between 01:00 and 05:00 and last over 5 hours, spread from December to April, e.g.
02.04.2011 (Sat) 03:57–09:44 and 04.04.2011 (Mon) 02:33–08:22. The data contains nothing that explains
them; describe, do not interpret.

---

## 3. Implications for the project

- **Fragmentation (2.8):** Relax → Relax makes next-event prediction look easier than it is and
  shrinks the time until the next event to a few minutes. Proposal: optionally merge consecutive
  same-label events with a gap ≤ X min (e.g. 10) and compare both variants. → group decision.
- **Routine drift (2.4):** the test period lies in the earlier-sleep phase. Test a sliding history window
  (only the last N weeks) against the full history (time-until-next-event workstream).
- **Split Sleeping (2.4):** several Sleeping events per night are part of the original annotation.
  Decide whether nightly Sleeping pieces should be merged into one night event.
- **Irregular nights (2.9):** candidates for the failure analysis in the results section.
- **Location idea (`docs/ideas.md`):** the floorplan maps sensors to rooms, as used for Work in 2.6.
- **To check:** whether timestamps are local time incl. daylight saving changes (07.11.2010, 13.03.2011).

## Method notes

Sections 2.2–2.4 and 2.7–2.9 are computed from `data/processed/aruba_events.csv`; 2.5 and 2.6 also use
the raw door and motion readings. The checks in 2.4–2.9 were run as ad-hoc scripts and are not yet part
of the notebook.

## Sources

- CASAS Smart Home dataset (aruba, cairo, milan, tulum), Zenodo 17180309: https://zenodo.org/records/17180309
- CASAS Smart Home dataset (189 homes, homes table and floorplans), Zenodo 15708568: https://zenodo.org/records/15708568
- D. J. Cook, A. S. Crandall, B. L. Thomas, N. C. Krishnan, "CASAS: A smart home in a box," IEEE Computer 46(7), 2013.
