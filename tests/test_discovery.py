from src import discovery, spotify


def test_discovery_uses_user_seeds_and_filters_unverified_or_duplicate_tracks(monkeypatch):
    plan = discovery.DiscoveryPlan(
        vibe="bright, danceable pop",
        description="Upbeat songs with a strong groove.",
        songs=[
            discovery.SuggestedSong(title="Seed Song", artist="Seed Artist", reason="same song"),
            discovery.SuggestedSong(title="New Song", artist="New Artist", reason="same energy"),
            discovery.SuggestedSong(title="New Song", artist="New Artist", reason="duplicate"),
            discovery.SuggestedSong(title="Made Up", artist="Nobody", reason="unverified"),
            discovery.SuggestedSong(title="Another Song", artist="Other Artist", reason="same mood"),
        ],
    )
    prompts = []

    def fake_generate(prompt, schema, *, instructions):
        prompts.append(prompt)
        assert schema is discovery.DiscoveryPlan
        assert instructions
        return plan

    tracks = {
        ("New Song", "New Artist"): {
            "id": "new-id", "title": "New Song", "artist": "New Artist",
            "spotify_url": "https://open.spotify.com/track/new-id",
        },
        ("Another Song", "Other Artist"): {
            "id": "other-id", "title": "Another Song", "artist": "Other Artist",
            "spotify_url": "https://open.spotify.com/track/other-id",
        },
    }
    lookups = []

    def fake_lookup(title, artist):
        lookups.append((title, artist))
        return tracks.get((title, artist))

    monkeypatch.setattr(discovery, "generate_structured", fake_generate)
    seeds = [{
        "id": "seed-id", "title": "Canonical Spotify Title", "artist": "Seed Artist",
        "input_title": "Seed Song", "input_artist": "Seed Artist",
    }]
    result = discovery.discover_songs(seeds, "more energetic", lookup=fake_lookup)

    assert "Seed Song by Seed Artist" in prompts[0]
    assert "Canonical Spotify Title" not in prompts[0]
    assert "more energetic" in prompts[0]
    assert result["vibe"] == "bright, danceable pop"
    assert [song["id"] for song in result["recommendations"]] == ["new-id", "other-id"]
    assert result["recommendations"][0]["reason"] == "same energy"
    assert lookups == [
        ("New Song", "New Artist"),
        ("Made Up", "Nobody"),
        ("Another Song", "Other Artist"),
    ]


def test_spotify_lookup_rejects_loose_matches_and_accepts_remaster(monkeypatch):
    class FakeSpotify:
        def search(self, *, q, type, limit):
            assert q == "track:Sample Song artist:Sample Artist"
            assert type == "track" and limit <= 10
            return {"tracks": {"items": [
                {"id": "wrong", "name": "Different Song", "artists": [{"name": "Someone Else"}]},
                {
                    "id": "right", "name": "Sample Song - Remastered 2011",
                    "artists": [{"name": "Sample Artist"}],
                    "external_urls": {"spotify": "https://open.spotify.com/track/right"},
                },
            ]}}

    monkeypatch.setattr(spotify, "_get_spotify", lambda: FakeSpotify())
    track = spotify.find_spotify_track("Sample Song", "Sample Artist")

    assert track["id"] == "right"
    assert track["spotify_url"] == "https://open.spotify.com/track/right"
