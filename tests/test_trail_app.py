"""UI contract for the two ways of exploring VibeMatch."""

import pytest
from streamlit.testing.v1 import AppTest

from src import discovery, spotify
from src.trails import build_trail


def _button(app, label):
    return next(button for button in app.button if button.label == label)


def _add_seed(app, monkeypatch):
    monkeypatch.setattr(
        spotify, "find_spotify_track",
        lambda title, artist: {
            "id": "seed-1", "title": title, "artist": artist,
            "spotify_url": "https://open.spotify.com/track/seed-1",
        },
    )
    next(widget for widget in app.text_input if widget.label == "Song title").set_value("My Song")
    next(widget for widget in app.text_input if widget.label == "Artist name").set_value("My Artist")
    _button(app, "+ Add song").click().run()
    assert not app.exception
    assert not _button(app, "Find my next songs").disabled


@pytest.mark.parametrize(
    "stage,mode,index",
    [("Stay close", "Stay close", 0),
     ("Step sideways", "Explore nearby", 1),
     ("Go further", "Surprise me", 2)],
)
def test_trail_choice_drives_discovery_mode_and_destination(monkeypatch, stage, mode, index):
    calls = []

    def fake_discover(seeds, profile, mode, feedback=None, previous=None,
                      *, trail_choice=None):
        calls.append((seeds, profile, mode, trail_choice))
        return {
            "vibe": "A wider route", "description": "A new turn.",
            "mode": mode, "bridges": [],
            "trail_start": trail_choice["start"],
            "trail_genre": trail_choice["genre"],
            "recommendations": [],
        }

    monkeypatch.setattr(discovery, "discover_from_profile", fake_discover)
    app = AppTest.from_file("src/app.py").run()
    assert not app.exception
    assert app.radio(key="explore_view").value == "Listening trail"
    assert app.selectbox(key="trail_anchor").value == "trip-hop"
    assert {button.key for button in app.button if button.key and button.key.startswith("trail_")} == {
        "trail_Stay close", "trail_Step sideways", "trail_Go further",
    }

    app.selectbox(key="trail_anchor").set_value("dream pop").run()
    assert not app.exception
    _add_seed(app, monkeypatch)
    assert app.selectbox(key="trail_anchor").value == "dream pop"
    app.button(key="trail_" + stage).click().run()
    assert not app.exception
    assert app.button(key="trail_" + stage).label == "Selected ✓"

    _button(app, "Find my next songs").click().run()
    assert not app.exception
    assert len(calls) == 1
    seeds, profile, actual_mode, destination = calls[0]
    assert [(seed["input_title"], seed["input_artist"]) for seed in seeds] == [
        ("My Song", "My Artist")
    ]
    assert profile["energy"] == 50
    assert actual_mode == mode
    assert destination == {
        "start": "dream pop",
        "genre": build_trail("dream pop")["choices"][index]["genre"],
    }
    assert any("dream pop" in item.value and destination["genre"] in item.value
               for item in app.caption)


def test_constellation_remains_available_as_alternate_view():
    app = AppTest.from_file("src/app.py").run()
    app.radio(key="explore_view").set_value("Sound constellation").run()
    assert not app.exception
    assert app.radio(key="explore_view").value == "Sound constellation"
    assert next(radio for radio in app.radio if radio.label == "How far should we travel?").value == "Explore nearby"
    assert not any(select.label == "Start this trail at" for select in app.selectbox)
    assert any("36-style constellation" in item.value for item in app.caption)


def test_inferred_profile_updates_trail_anchor_after_reordered_form(monkeypatch):
    monkeypatch.setattr(
        discovery, "infer_vibe",
        lambda seeds, direction: {
            "summary": "Warm electronic pulse", "microgenres": ["deep house"],
            "energy": 72, "electronic": 83,
        },
    )
    app = AppTest.from_file("src/app.py").run()
    _add_seed(app, monkeypatch)
    _button(app, "✦ Read my vibe").click().run()
    assert not app.exception
    assert app.selectbox(key="trail_anchor").value == "deep house"
    assert app.multiselect(key="selected_genres").value == ["deep house"]
    assert app.text_input(key="profile_summary").value == "Warm electronic pulse"
