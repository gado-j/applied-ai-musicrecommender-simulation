from src import agent


SONGS = [
    {
        "id": 1,
        "title": "Bright Track",
        "artist": "Example Artist",
        "genre": "synthpop",
        "mood": "uplifting",
        "energy": 0.9,
        "acousticness": 0.1,
        "speechiness": 0.05,
        "instrumentalness": 0.0,
    },
    {
        "id": 2,
        "title": "Quiet Track",
        "artist": "Example Artist",
        "genre": "lofi",
        "mood": "chill",
        "energy": 0.4,
        "acousticness": 0.7,
        "speechiness": 0.04,
        "instrumentalness": 0.8,
    },
]

PROFILE = {
    "genre": "synthpop",
    "mood": "uplifting",
    "energy": 0.85,
    "acousticness": 0.15,
    "speechiness": 0.05,
    "instrumentalness": 0.0,
}


def test_normalize_weights_preserves_seven_point_scale():
    normalized = agent._normalize_weights(
        {
            "genre": 2.5,
            "mood": 1.5,
            "energy": 1.5,
            "acousticness": 1.0,
            "speechiness": 0.5,
            "instrumentalness": 0.5,
        }
    )
    assert round(sum(normalized.values()), 3) == 7.0


def test_agentic_loop_uses_structured_assessment(monkeypatch):
    assessment = agent.WeightAssessment(
        analysis="The first round underweights energy.",
        weights=agent.AdjustedWeights(
            genre=1.5,
            mood=1.5,
            energy=2.0,
            acousticness=1.0,
            speechiness=0.5,
            instrumentalness=0.5,
        ),
    )

    def fake_generate_structured(prompt, schema, *, instructions):
        assert "USER TASTE PROFILE" in prompt
        assert schema is agent.WeightAssessment
        assert instructions
        return assessment

    monkeypatch.setattr(agent, "generate_structured", fake_generate_structured)
    result = agent.run_agentic_loop(PROFILE, SONGS[:1], SONGS, k=2)

    assert result["analysis"] == "The first round underweights energy."
    assert len(result["round1"]) == 2
    assert len(result["round2"]) == 2
    assert round(sum(result["new_weights"].values()), 3) == 7.0
