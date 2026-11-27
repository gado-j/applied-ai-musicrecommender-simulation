from src.genre_space import BY_NAME
from src.trails import DEFAULT_ANCHOR, ROUTES, STAGE_MODES, build_trail


def test_every_mapped_genre_has_three_valid_original_choices():
    assert set(ROUTES) == set(BY_NAME)
    for anchor in BY_NAME:
        trail = build_trail(anchor)
        assert trail["start"] == anchor
        choices = trail["choices"]
        assert len(choices) == 3
        assert [(choice["stage"], choice["mode"]) for choice in choices] == list(STAGE_MODES)
        genres = [choice["genre"] for choice in choices]
        assert len(set(genres)) == 3
        assert anchor not in genres
        assert all(genre in BY_NAME for genre in genres)
        assert all(choice["explanation"].strip() for choice in choices)


def test_trip_hop_uses_the_previewed_musical_route():
    choices = build_trail("trip-hop")["choices"]
    assert [choice["genre"] for choice in choices] == [
        "downtempo", "alternative R&B", "dark ambient"
    ]


def test_unknown_and_empty_anchor_fall_back_consistently():
    default = build_trail(DEFAULT_ANCHOR)
    assert build_trail("") == default
    assert build_trail("not in this map") == default
    assert build_trail(None) == default
    assert build_trail("  DREAM POP  ") == default


def test_trails_are_deterministic():
    for anchor in BY_NAME:
        assert build_trail(anchor) == build_trail(anchor)
