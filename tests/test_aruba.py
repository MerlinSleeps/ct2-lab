"""Tests for the Aruba preprocessing, run on a hand-written sample in the raw CASAS format."""

from pathlib import Path

import pandas as pd
import pytest

from ct2lab.data.aruba import PreprocessConfig, preprocess
from ct2lab.data.events import chronological_split, load_events, save_events, validate_events

SAMPLE = Path(__file__).parent / "fixtures" / "aruba_sample.txt"
T = pd.Timestamp


@pytest.fixture(scope="module")
def result():
    return preprocess(SAMPLE)


def test_event_sequence(result):
    events, _ = result
    assert events["label"].tolist() == [
        "Sleeping", "Bed_to_Toilet", "Sleeping",     # nested activity splits Sleeping
        "Meal_Preparation", "Eating",                # tab-separated line, no microseconds
        "Outside",                                   # Leave_Home ... Enter_Home merged
        "Work",                                      # second begin wins, first is dropped
        "Housekeeping", "Wash_Dishes",               # partial overlap shortens Housekeeping
        "Sleeping",                                  # crosses midnight
    ]


def test_times(result):
    events, _ = result
    first = events.iloc[0]
    assert first["end"] == T("2010-11-04 03:00:00")
    assert events.iloc[2]["start"] == T("2010-11-04 03:05:00")
    outside = events[events["label"] == "Outside"].iloc[0]
    assert outside["start"] == T("2010-11-04 08:00:00")
    assert outside["end"] == T("2010-11-04 12:00:20")
    hk = events[events["label"] == "Housekeeping"].iloc[0]
    assert hk["end"] == T("2010-11-04 17:30:00")
    assert events.iloc[-1]["duration_min"] == pytest.approx(8 * 60)


def test_gaps(result):
    events, _ = result
    assert pd.isna(events["gap_before_min"].iloc[0])
    eating = events[events["label"] == "Eating"].iloc[0]
    assert eating["gap_before_min"] == pytest.approx(2.0)


def test_report(result):
    _, report = result
    assert report.unparsable_lines == 1
    assert report.issues["end without begin"] == 1        # Relax
    assert report.issues["begin without end"] == 1        # first Work begin
    assert report.issues["dropped label Respirate"] == 1
    assert report.issues["Outside events created"] == 1


def test_no_outside_merge():
    events, _ = preprocess(SAMPLE, PreprocessConfig(merge_outside=False))
    assert "Outside" not in set(events["label"])
    assert {"Leave_Home", "Enter_Home"} <= set(events["label"])


def test_roundtrip_and_split(result, tmp_path):
    events, _ = result
    path = tmp_path / "events.csv"
    save_events(events, path)
    loaded = load_events(path)
    pd.testing.assert_frame_equal(events, loaded, check_dtype=False)
    history, test = chronological_split(loaded, 0.5)
    assert len(history) + len(test) == len(loaded)
    assert history["start"].max() < test["start"].min()


def test_validate_rejects_overlap(result):
    events, _ = result
    broken = events.copy()
    broken.loc[1, "start"] = broken.loc[0, "start"] + pd.Timedelta(minutes=1)
    with pytest.raises(ValueError):
        validate_events(broken)


ZENODO_SAMPLE = Path(__file__).parent / "fixtures" / "zenodo_sample.csv"


def test_zenodo_format():
    events, report = preprocess(ZENODO_SAMPLE)
    assert events["label"].tolist() == ["Outside", "Toilet", "Sleep"]
    assert events.iloc[1]["start"] == T("2012-07-20 11:09:18.9523")
    assert events.iloc[2]["duration_min"] == pytest.approx(8 * 60 + 15)
    assert report.issues["bare labels ignored (no begin/end)"] == 2
