# CT2 – Predicting Time Until the Next Event Using Alignment

Group project for *Communication Technologies 2 (Machine Learning)*, Universität Kassel, WiSe 2026/27.
Supervisor: Dr.-Ing. Immanuel König (ComTec).

Alignment-based context prediction matches the most recent sequence of events against the history and
predicts the event that followed the best match. This project implements that method and extends it to
predict **when** the next event starts and **how long** it lasts. The method is evaluated on the CASAS
Aruba smart-home dataset and on synthetic data, documented in a 5-page IEEE paper and presented on
18 March 2027.

## Status (26.11.2026)

| Area | State |
| --- | --- |
| Repository, Python environment (uv), tests | done |
| Dataset choice: CASAS Aruba (Zenodo 17180309) | proposed, confirm at the meeting on 27.11. |
| Preprocessing of Aruba into the shared event format | done, settings proposed (`docs/decisions.md`) |
| Data exploration and first findings | done (`docs/data_findings.md`, `results/figures/01_data_exploration/`) |
| Alignment baseline | next, milestone 18.12. |
| Time-until-next-event and duration extension | next, milestone 17.01. |
| Synthetic data generator | planned |
| Paper | skeleton in `paper/` |

## Team and workstreams

| Workstream | Lead | Second | Code |
| --- | --- | --- | --- |
| Alignment algorithm | Merlin Möller | Aayush Raj | `src/ct2lab/alignment/` |
| Data and preprocessing | Merlin Möller | Shaurya Sharma | `src/ct2lab/data/` |
| Time-until-next-event | Shaurya Sharma | Aayush Raj | `src/ct2lab/temporal/` |
| Duration and integration | Aayush Raj | Shaurya Sharma | `src/ct2lab/temporal/` |
| Evaluation | Shaurya Sharma | Merlin Möller | `src/ct2lab/evaluation/` |

## Quick start

1. Install [uv](https://docs.astral.sh/uv/) once
   - Windows: `winget install --id=astral-sh.uv -e`
   - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Clone and set up
   ```bash
   git clone https://github.com/MerlinSleeps/ct2-lab.git
   cd ct2-lab
   uv sync                       # .venv with Python 3.12 and all packages from uv.lock
   uv run pytest                 # all tests pass
   uv run nbstripout --install   # notebook outputs are stripped on commit
   ```
3. Get the data (not in git): download `new_labeled_data.zip` from
   [Zenodo record 17180309](https://zenodo.org/records/17180309) and unzip `aruba.txt` into `data/raw/aruba/`.
   Floorplans (optional, sensor positions): `floorplans.zip` from
   [Zenodo record 15708568](https://zenodo.org/records/15708568) into `data/raw/floorplans/`.
4. Run `notebooks/01_explore_aruba.ipynb` with the `.venv` kernel (VS Code: *Select Kernel* → `.venv`;
   browser: `uv run jupyter lab`). It creates `data/processed/aruba_events.csv`, the input for all
   other workstreams.

Same without Jupyter: `uv run python experiments/explore_aruba.py --raw data/raw/aruba/aruba.txt`

## Data and event format

All workstreams use one event table (`src/ct2lab/data/events.py`), one row per event, sorted, no overlaps:

| Column | Type | Meaning |
| --- | --- | --- |
| `label` | str | activity, e.g. `Sleeping` |
| `start`, `end` | datetime | start and end of the event |
| `duration_min` | float | duration in minutes |
| `gap_before_min` | float | minutes since the previous event ended (empty for the first event) |

```python
from ct2lab.data.events import load_events, chronological_split

events = load_events("data/processed/aruba_events.csv")
history, test = chronological_split(events, train_fraction=0.8)   # chronological, never shuffled
```

Aruba after preprocessing: 220 days (04.11.2010–11.06.2011), 6,043 events, 9 main activity labels.
Main findings so far (details in `docs/data_findings.md`):

- Relax, Sleeping and Outside cover 92 % of the labelled time.
- Outings are labelled very completely (98 % of detected outings carry a label).
- Relax and Meal_Preparation are annotated in many short pieces (63 % of Relax events are followed by
  another Relax), which affects next-event and time prediction.
- From April on, bedtime and wake-up shift 1.5–2 h earlier; the test period lies in this phase.

## Repository structure

```
src/ct2lab/            Python package, installed by `uv sync`
  data/                CASAS parser (aruba.py), event format (events.py), statistics and figures (exploration.py)
  alignment/           alignment algorithm (next)
  temporal/            time-until-next-event and duration estimation (next)
  evaluation/          baselines and metrics (next)
notebooks/             analysis notebooks, numbered; they import from ct2lab
experiments/           command-line versions of the notebooks
tests/                 pytest tests and small sample files in tests/fixtures/
data/                  raw/, processed/, synthetic/ – not in git
results/
  figures/01_data_exploration/   first results, tracked in git
  figures/, tables/              other generated output, not in git
docs/
  data_findings.md     observations and measured facts about the data
  decisions.md         all decisions that need a justification in the paper
  ideas.md             possible extensions
  literature/          notes on the lecture and papers
  meeting_notes/       one file per meeting
paper/                 LaTeX skeleton (IEEE conference), one file per section with owner and page budget
ai_log.md              log of all AI use (part of the AI disclosure)
```

## Working together

- **Branches:** one branch per task (`alignment/backtracking`, `data/merge-fragments`, …); merge into
  `main` via pull request after a review by the workstream's second.
- **Code:** reusable code goes into `src/ct2lab/`, notebooks only call it. New packages via
  `uv add <package>`; commit `pyproject.toml` and `uv.lock` together.
- **Decisions:** every choice that the paper has to justify (data, parameters, evaluation) goes into
  `docs/decisions.md` with alternatives and reason.
- **AI use:** each member logs their own AI use in `ai_log.md`. Code may be AI-assisted if the committing
  member understands and tests it. The paper text is written by each member personally (course rule:
  AI-generated text blocks count as plagiarism).
- **Language:** English for code, comments, documents and communication.

## Deadlines

| Date | What | Type |
| --- | --- | --- |
| 27.11.2026 | Dataset and data format fixed | internal |
| 10.12.2026, 10:00 | Q&A session 1 (R2413 / online) | course |
| 18.12.2026 | Baseline alignment and first time/duration prediction | internal |
| 14.01.2027, 10:00 | Q&A session 2 | course |
| 17.01.2027 | Temporal extension integrated and tested on real data | internal |
| 26.01. / 28.01.2027 | Draft paper and program (internal / Moodle) | course |
| 09.02. / 11.02.2027 | Reviews of two other papers (internal / Moodle) | course |
| 15.03. / 17.03.2027 | Final paper, program, slides, individual response letters (internal / Moodle) | course |
| 18.03.2027, 10:00–14:00 | Final presentation, 20 min, every member presents a part (R2413) | course |

Missing a course deadline or the presentation fails the module for the whole group.

## References

- D. J. Cook, A. S. Crandall, B. L. Thomas, N. C. Krishnan, "CASAS: A smart home in a box," *IEEE Computer*,
  46(7), 2013 – dataset.
- S. Sigg, S. Haseloff, K. David, "An alignment approach for context prediction tasks in UbiComp
  environments," *IEEE Pervasive Computing*, 9(4), 2010 – method.
