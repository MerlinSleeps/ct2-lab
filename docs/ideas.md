# Ideas for later

Extensions we may pick up if time allows (February at the earliest). Not part of the plan yet.

| Idea | What it would add | What we already have | Status |
| --- | --- | --- | --- |
| **Locations instead of activities** | Predict the next *room* and when the person goes there, matching the task's wording "time till next location". Map each motion sensor to a room via the floorplan, then merge consecutive readings in the same room into location events. | Floorplans for all CASAS homes (`data/raw/floorplans/`, incl. `aruba.jpg`); the newer homes already use room names as sensor IDs (e.g. `Bathroom`, `Kitchen`). | idea (Merlin, 26.11.) |
| **Second home as robustness check** | Show the method works on a different household, e.g. Milan (same Zenodo release as Aruba) or one of the HH homes. | Parser handles both CASAS formats; pipeline already ran on `hh101`. | idea |
| **Predictability (upper bound)** | Report accuracy relative to the theoretical maximum (Song et al.; lecture slides 102–108). | Formula and estimator in `docs/literature/lecture_alignment.md`. | idea |
| **Fine- vs. coarse-grained labels** | Newer homes have ~30 labels (e.g. `Cook_Breakfast`, `Cook_Dinner`); merging them into coarse classes and comparing accuracy shows how label granularity affects alignment. | `hh101` has 33 labels. | idea |
