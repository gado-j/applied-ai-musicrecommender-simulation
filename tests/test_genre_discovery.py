from src import discovery
from src.genre_space import BY_NAME, NODES, adventurous_genres, nearby_genres


SEEDS = [{
    "id": "seed", "title": "Spotify Canonical", "artist": "Spotify Artist",
    "input_title": "My Song", "input_artist": "My Artist",
}]


def test_genre_space_is_unique_and_neighbors_exclude_selected():
    assert len(NODES) == 36
    assert len(BY_NAME) == len(NODES)
    assert "dream pop" not in nearby_genres(["dream pop"])
    assert len(nearby_genres(["dream pop"], 5)) == 5
    assert set(adventurous_genres(["dream pop"])).isdisjoint({"dream pop"})


def test_vibe_profile_is_editable_hypothesis_with_valid_genres(monkeypatch):
    prompts = []

    def fake_generate(prompt, schema, *, instructions):
        prompts.append(prompt)
        assert schema is discovery.VibeProfile
        return schema(summary="A warm late-night pulse", microgenres=["trip-hop", "unknown", "trip-hop"],
                      energy=140, electronic=-20)

    monkeypatch.setattr(discovery, "generate_structured", fake_generate)
    profile = discovery.infer_vibe(SEEDS, "more dreamy")
    assert profile == {"summary": "A warm late-night pulse", "microgenres": ["trip-hop"],
                       "energy": 100, "electronic": 0}
    assert "My Song by My Artist" in prompts[0]
    assert "Spotify Canonical" not in prompts[0]


def test_modes_feedback_and_prior_songs_change_prompt_and_filter_results(monkeypatch):
    prompts = []

    def fake_generate(prompt, schema, *, instructions):
        prompts.append(prompt)
        return discovery.DiscoveryPlan(vibe="night drive", description="Wide but connected.", songs=[
            discovery.SuggestedSong(title="Old Pick", artist="Old Artist", reason="old"),
            discovery.SuggestedSong(title="No Thanks", artist="Pass Artist", reason="pass"),
            discovery.SuggestedSong(title="Fresh Track", artist="New Artist", reason="new path"),
        ])

    monkeypatch.setattr(discovery, "generate_structured", fake_generate)
    lookup_calls = []

    def fake_lookup(title, artist):
        lookup_calls.append(title)
        return {"id": "fresh", "title": "Spotify Verified", "artist": "Verified Artist"}

    profile = {"summary": "Nocturnal", "microgenres": ["trip-hop"], "energy": 30, "electronic": 65}
    feedback = [{"suggested_title": "No Thanks", "suggested_artist": "Pass Artist", "rating": "dislike"},
                {"suggested_title": "Loved Track", "suggested_artist": "Love Artist", "rating": "like"}]
    previous = [{"suggested_title": "Old Pick", "suggested_artist": "Old Artist"}]
    result = discovery.discover_from_profile(SEEDS, profile, "Explore nearby", feedback,
                                             previous, lookup=fake_lookup)
    assert lookup_calls == ["Fresh Track"]
    assert [song["id"] for song in result["recommendations"]] == ["fresh"]
    assert result["recommendations"][0]["suggested_title"] == "Fresh Track"
    assert "Loved Track by Love Artist" in prompts[0]
    assert "No Thanks by Pass Artist" in prompts[0]
    assert "Old Pick by Old Artist" in prompts[0]
    assert "Spotify Canonical" not in prompts[0]
    assert "trip-hop" in prompts[0]
    assert result["bridges"]
    discovery.discover_from_profile(SEEDS, profile, "Surprise me", lookup=fake_lookup)
    assert "Make tasteful, wider genre connections" in prompts[1]
    assert "Make tasteful, wider genre connections" not in prompts[0]


def test_trail_destination_steers_prompt_and_is_returned(monkeypatch):
    prompts = []

    def fake_generate(prompt, schema, *, instructions):
        prompts.append(prompt)
        return discovery.DiscoveryPlan(vibe="dreamy bridge", description="A step outward", songs=[])

    monkeypatch.setattr(discovery, "generate_structured", fake_generate)
    result = discovery.discover_from_profile(
        SEEDS, {"microgenres": ["trip-hop"], "energy": 40, "electronic": 60},
        "Explore nearby", trail_choice={"start": "trip-hop", "genre": "alternative R&B"},
        lookup=lambda *_: None,
    )
    assert "start at trip-hop; travel toward alternative R&B" in prompts[0]
    assert "destination as the primary direction" in prompts[0]
    assert result["trail_genre"] == "alternative R&B"
    assert result["trail_start"] == "trip-hop"
    assert result["bridges"] == nearby_genres(["alternative R&B"])


def test_trail_rejects_unknown_genres():
    try:
        discovery.discover_from_profile(
            SEEDS, {}, trail_choice={"start": "trip-hop", "genre": "not a genre"}
        )
    except ValueError as error:
        assert "listening trail" in str(error)
    else:
        raise AssertionError("Expected invalid trail genre to fail")
