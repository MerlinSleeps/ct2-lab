# AI Usage Log

This log documents how our group used AI tools during the CT2 project. It is part of our
AI disclosure to the supervisor and shows our workflow transparently.

## Our rules

- **Paper:** every member writes their own sections. No AI-generated text blocks in the paper
  (course rule: this counts as plagiarism). AI may be used to explain concepts, find literature
  and give feedback on text we wrote ourselves; any such use is logged here.
- **Code:** AI may help write, explain and debug code. The member who commits it must understand
  it, test it and is responsible for it.
- **Sources:** facts and references suggested by AI are checked against the original source
  before we use them.
- **Logging:** each member logs their own AI use, ideally on the same day.

## How to write an entry

Copy the template below and add it at the bottom of the log.

```
### YYYY-MM-DD – <member> – <tool and model>
- **Task:** what we wanted to achieve
- **What the AI did:** explanation / code / review / search …
- **What we used:** what we kept, changed or discarded
- **Verification:** how we checked the result (tests, source, manual review)
- **Files affected:** paths, commits or PR numbers (if any)
```

## Log

### 2026-11 (before 12.11.) – Merlin Möller – Claude (Anthropic)
- **Task:** understand the topic and the module organisation; prepare the group work plan.
- **What the AI did:** summarised the organisation slides and deadlines; explained alignment-based
  context prediction and synthetic data generation; drafted a first plan outline; later edited
  the formatting of our group's work plan to include feedback points listed by Merlin
  (lead/second per workstream, internal deadlines, Q&A sessions, response letter, final presentation).
- **What we used:** the group's own work plan (written by a group member) was the base; the
  feedback points and team assignments were decided by the group.
- **Verification:** dates checked against the official CT2 slides.
- **Files affected:** work plan document (submitted via Moodle).

### 2026-11-25 – Merlin Möller – Claude (Anthropic)
- **Task:** repository setup; overview of the CASAS datasets; background reading list.
- **What the AI did:** created the folder structure, `.gitignore`, `README.md`, this log,
  `docs/decisions.md` and a LaTeX skeleton (section headings, page budget and owners only, no
  paper text); compared the CASAS datasets and suggested a preprocessing pipeline for Aruba.
- **What we used:** repository scaffold as created; dataset choice to be decided by the group.
- **Verification:** structure reviewed by Merlin; dataset facts to be checked against
  casas.wsu.edu and the downloaded files.
- **Files affected:** initial repository commit.

### 2026-11-26 – Merlin Möller – Claude (Anthropic)
- **Task:** lecture notes on the alignment slides; first preprocessing and exploration of the CASAS data.
- **What the AI did:** summarised the lecture slides with remarks for our project
  (`docs/literature/lecture_alignment.md`); extended the parser to the Zenodo file format; wrote the shared event format (`src/data/events.py`),
  the CASAS preprocessing (`src/data/aruba.py`), tests on a hand-written sample in the raw CASAS format
  (`tests/`), and an exploration script with statistics and figures (`experiments/explore_aruba.py`);
  proposed preprocessing defaults (`docs/decisions.md`).
- **What we used:** code as written, to be reviewed by the group; the preprocessing defaults are
  proposals until the group confirms them.
- **Verification:** pytest tests pass on hand-written samples of both CASAS file formats (original and
  Zenodo); figure layout checked on a separate artificial dataset (not committed) and on the real CASAS
  home `hh101`. Not yet run on Aruba (not in the downloaded archive).
- **Files affected:** see above.

### 2026-11-26 (later) – Merlin Möller – Claude (Anthropic)
- **Task:** reproducible Python environment with uv; notebooks instead of scripts.
- **What the AI did:** created `pyproject.toml` and `uv.lock`; turned the code into the installable package
  `src/ct2lab/`; moved the exploration statistics and figures into `ct2lab.data.exploration`; created
  `notebooks/01_explore_aruba.ipynb` (the script in `experiments/` now calls the same functions);
  removed `requirements.txt` and `pytest.ini` (replaced by `pyproject.toml`); updated the README setup.
- **What we used:** as written.
- **Verification:** clean `uv sync --locked` in a fresh environment (Python 3.12, pandas 3.1); 8 tests pass;
  notebook executed end to end without errors on CASAS home `hh101`; script and notebook give identical numbers.
- **Files affected:** see above.

### 2026-11-26 (evening) – Merlin Möller – Claude (Anthropic)
- **Task:** check Merlin's first observations on the Aruba figures; document the findings.
- **What the AI did:** ran ad-hoc checks on the processed events and the raw sensor data (labelling
  completeness of outings via door + motion, sensor locations of Work, fragmentation, sleep per month);
  wrote `docs/data_findings.md` (section 1 = Merlin's observations, section 2 = measured findings).
- **What we used:** observations are Merlin's; numbers and their interpretation to be reviewed by the group.
- **Verification:** numbers computed from the data; resident description checked against Zenodo 15708568
  (gender/visitors not verified).
- **Files affected:** `docs/data_findings.md`.

### 2026-11-26 (night) – Merlin Möller – Claude (Anthropic)
- **Task:** project clean-up for the group.
- **What the AI did:** rewrote comments and notebook texts to describe the code instead of giving
  instructions; corrected the notebook note on split Sleeping events; created the tracked folder
  `results/figures/01_data_exploration/` with the first Aruba figures; rewrote the README for the team.
- **What we used:** as written, to be reviewed by the group.
- **Verification:** tests pass; notebook and script run without errors on `aruba.txt`; `.gitignore`
  checked (snapshot folder tracked, data and generated output ignored).
- **Files affected:** README.md, notebooks/01_explore_aruba.ipynb, experiments/explore_aruba.py,
  src/ct2lab/data/*.py, paper/main.tex, paper/references.bib, .gitignore, results/figures/01_data_exploration/.

