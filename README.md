# VibeMatch — Song-Led Music Discovery

The current Streamlit app takes up to five songs you choose, builds an editable vibe profile, and suggests new songs outside your input list. Spotify verifies the input songs and each suggestion. The app no longer ranks a fixed 20-song catalog or shows two scoring rounds.

## Current Web App

1. Explore a **Listening trail** (the default view): choose a starting sound and one of three editorial turns—**Stay close**, **Step sideways**, or **Go further**. Your choice becomes the target direction for the next recommendations. The original 36-style **Sound constellation** remains available as another way to explore.
2. Enter a song title and artist. Spotify verifies it; adding a song does not call OpenAI. The route you chose stays selected.
3. Optionally describe a direction and select **Read my vibe**. OpenAI proposes a short description, microgenres, and subjective energy/electronic coordinates. This step is optional: you can build or edit the profile yourself.
4. OpenAI suggests songs from your entered titles, editable profile, selected trail or constellation mode, and previous feedback. Spotify verifies each suggestion and provides a track link. Unverified suggestions, input songs, passes, and earlier results are excluded.
5. Mark results **Like** or **Pass**, choose another turn, and search again for a fresh batch.

Trail connections and map positions are our hand-curated editorial approximations, not measured audio features, Spotify genre classifications, or data copied from Every Noise. You can explore the trail without API credits, but generating actual songs still requires OpenAI credits. Feedback is stored only in the current Streamlit session. Only listener-entered titles and model-suggested titles—not Spotify catalog metadata—are sent to OpenAI.

Run the app with `streamlit run src/app.py`. Configure `OPENAI_API_KEY`, optional `OPENAI_MODEL`, `SPOTIFY_CLIENT_ID`, and `SPOTIFY_CLIENT_SECRET` in a local `.env` file. OpenAI API credits are needed for **Read my vibe** and **Find my next songs**.

For a Vercel preview, the project root is this directory (the inner `Music recommender` folder). `Dockerfile.vercel` runs the Streamlit server in Vercel's container runtime. Set the API credentials as Preview environment variables in Vercel; never upload `.env`. This is a demo deployment: Streamlit keeps songs and feedback in server memory, so a Vercel function restart or WebSocket reconnect may reset a session.

The catalog scorer, CLI evaluation, and two-round agentic workflow remain in the repository as the earlier simulation; the current web app does not use them. The sections below document that earlier version.

## Earlier Catalog-Based Version

---

## Original Project (Modules 1–3)

**VibeMatch 1.0** was built during Modules 1–3 as a rule-based music recommender simulation. Its goal was to model how content-based filtering works: represent songs as data, score them against a user's taste profile using weighted feature proximity, and return the top matches with a plain-language explanation. The system scored six audio features — genre, mood, energy, acousticness, speechiness, and instrumentalness — against listener preferences, ranking all 20 catalog songs and returning the top 5. It was fully deterministic, required no API calls, and was designed to be transparent: every recommendation could be traced back to an exact point total.

---

## Architecture Overview

The system has eight layers:

| Layer | Component | Role |
|---|---|---|
| ① | **Web UI** | Streamlit app — song input, dropdowns, results display |
| ② | **Spotify Search** | Verifies songs exist; returns track metadata |
| ③ | **OpenAI Feature Estimator** | Estimates energy, acousticness, speechiness, instrumentalness, genre, mood per song |
| ④ | **Knowledge Base** | `data/songs.csv` — 20-song catalog + user-added songs merged at runtime |
| ⑤ | **Retriever** | `score_song_weighted()` scores every catalog song against the user profile |
| ⑥ | **Agentic Loop** | Round 1 → OpenAI self-assessment → adjusted weights → Round 2 |
| ⑦ | **AI Generator (RAG)** | OpenAI receives top-K retrieved songs and writes personalized explanations |
| ⑧ | **Related Songs** | OpenAI suggests real songs outside the catalog similar to the top match |

See [architecture.md](architecture.md) for the full system diagram.

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/gado-j/applied-ai-musicrecommender-simulation.git
cd applied-ai-musicrecommender-simulation
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API keys

Create a `.env` file in the project root:

```
OPENAI_API_KEY=your_openai_key_here
OPENAI_MODEL=gpt-5.6-sol
SPOTIFY_CLIENT_ID=your_spotify_client_id_here
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret_here
```

- Get an OpenAI API key at [platform.openai.com](https://platform.openai.com/api-keys)
- Get Spotify credentials by creating an app at [developer.spotify.com](https://developer.spotify.com) (select Web API, set redirect URI to `http://127.0.0.1:8080`)

### 5. Run the web app

```bash
streamlit run src/app.py
```

Opens at `http://localhost:8501`

### 6. Run tests

```bash
pytest
```

---

## Sample Interactions

Below is a full end-to-end walkthrough of VibeMatch showing song input, the agentic scoring loop, OpenAI's self-assessment, and the final AI-generated recommendations.

---

### Step 1 — Add Songs

![Songs added](assets/screenshots/songs-added.png)

Enter songs you love one at a time (title + artist). VibeMatch verifies each one on Spotify, then calls OpenAI to estimate its audio features (energy, acousticness, speechiness, instrumentalness, genre, mood). Your added songs are also merged into the recommendation catalog so they can be recommended back to you.

---

### Step 2 — Genre & Mood Selection

![Genre and mood select](assets/screenshots/genre-mood-select.png)

Genre and mood are auto-detected from your input songs. You can override them using the dropdowns, which only show genres and moods that actually exist in the catalog — no more typos causing missed matches.

---

### Step 3 — Round 1 Results

![Round 1 results](assets/screenshots/round1-results.png)

The scoring engine rates every song in the catalog against your taste profile using default weights. Scores are shown out of 7.00 with color-coded confidence badges (green = HIGH, orange = MEDIUM, red = LOW).

---

### Step 4 — OpenAI Self-Assessment

![OpenAI self-assessment](assets/screenshots/claude-self-assessment.png)

OpenAI compares your input songs' actual audio features against the Round 1 recommendations and identifies the biggest mismatches. It then suggests adjusted weights — increasing emphasis on underweighted features and reducing noise from irrelevant ones.

---

### Step 5 — Round 2 Results

![Round 2 results](assets/screenshots/round2-results.png)

The catalog is re-scored with OpenAI's adjusted weights. Rank movement arrows (↑ ↓) show which songs improved or dropped after self-assessment. Confidence typically improves across the top results.

---

### Step 6 — AI Recommendation + Related Songs

![ AI recommendation and related songs](assets/screenshots/AI-recommendation%20+%20song%20recommendation.png)

OpenAI writes a personalized explanation for each recommended song referencing your actual taste profile — not just the scores. Below that, a "More like..." section suggests 4 real songs outside the catalog similar to your top match.

---

### Additional Examples

**Example 2 — Round 2 results with rank movement:**

![Result set 2 round 2](assets/screenshots/result2-rounds2.png)

**Example 3 — Round 2 with AI explanation:**

![Round 2 AI and song recommendation](assets/screenshots/round2-ai%20%26song%20recommendation.png)

---

## Design Decisions

### Why content-based filtering?

Content-based filtering is the right starting point for a small, explainable system. It requires no user history, no collaborative data, and produces results that can be traced feature-by-feature. For a classroom-scale catalog of 20 songs, collaborative filtering would have no signal to work with.

### Why weighted point scoring instead of cosine similarity or kNN?

The weighted point system is intentionally interpretable. Each feature has a named weight and the score for every song is a sum of readable line items. This made it easy to discover which features actually drove decisions (genre and mood) versus which ones had almost no effect (speechiness). A cosine similarity approach would have produced the same ranking but hidden that insight.

### Why RAG instead of a fine-tuned model or pure prompting?

A fine-tuned model would require labeled training data we don't have. Pure prompting (asking OpenAI to recommend songs with no retrieval) would produce hallucinated song titles or generic advice. RAG gives us the best of both: the retrieval step is deterministic and auditable, and OpenAI only generates language — it doesn't choose which songs to surface. That separation of concerns is the key architectural tradeoff.

### Why an agentic self-assessment loop?

The default scoring weights were chosen manually and don't adapt to different listeners. The agentic loop lets OpenAI inspect the gap between what the user's input songs actually sound like and what the first-round recommendations produced — then correct the weights before a second pass. This makes the system self-calibrating without requiring explicit user feedback.

### Why OpenAI for feature estimation?

Spotify deprecated the audio features endpoint for new apps in 2024. Rather than block on a third-party limitation, we use OpenAI's knowledge of music to estimate energy, acousticness, speechiness, instrumentalness, genre, and mood for any song. This keeps the pipeline fully functional while adding a transparent AI step.

### Trade-offs accepted

- **Catalog size.** 20 songs is too small for real variety. Genre weighting dominates because most genres have only one song, so the numeric features rarely break ties at rank #1.
- **OpenAI feature estimates are approximate.** OpenAI's knowledge of audio features is good for well-known songs but degrades for obscure tracks. A production system would use a real audio analysis API.
- **Self-assessment without ground truth.** OpenAI adjusts weights based on feature gap analysis, not actual user satisfaction. The improvement is directionally correct but not empirically validated.

---

## Testing Summary

Ten profiles were tested: five standard listener types and five adversarial edge cases designed to expose failure modes.

### What worked

- **Standard profiles** all produced correct, explainable results. Every profile's #1 song was the obvious genre+mood match, with numeric features correctly separating ranks #2–#5.
- **Deep Intense Rock** achieved a perfect 7.00 / 7.00 — every feature aligned exactly.
- **Unit tests** cover scoring math, confidence levels, catalog warnings, weight normalization, and the structured agentic workflow across 11 test cases.
- **Agentic loop** consistently improved average confidence scores from Round 1 to Round 2.

### What didn't work

- **Ghost Genre:** when a genre isn't in the catalog, genre bonus never fires. The system now warns the user explicitly.
- **Acoustic Rapper** (high acousticness + high speechiness): these preferences conflict. No song satisfies both, and the system picks a compromise that satisfies neither.
- **Perfectly Average** (all numeric targets at 0.50): genre and mood alone decided the winner because songs cluster at extremes rather than the middle.

### Key lessons

1. A recommender can *look* like it's working while most of its logic is unused. Genre and mood dominated every decision — numeric features were passengers.
2. Silent failures are the hardest category of bug. The system never crashed — it just returned the wrong song without explaining why.
3. The agentic self-assessment adds real value: adjusted weights consistently pushed confident matches higher and reduced noise in the lower ranks.

---

## Reflection

Building VibeMatch taught me that the gap between how an AI system *appears* to work and how it *actually* works is easy to miss if you only look at the top result. Every standard profile returned a clean, confident recommendation with a detailed explanation — and yet genre and mood alone were making every decision. Adding logging and adversarial test cases was what exposed that. Without them, I would have shipped a system I thought was using six features when it was effectively using two.

The RAG architecture reinforced a principle I'll carry into future projects: separate *retrieval* from *generation*. The scoring algorithm is fast, auditable, and never hallucinates. OpenAI is expressive and context-aware but shouldn't be trusted to select songs from scratch. Giving each layer its own job made both easier to test and easier to improve independently.

The agentic loop was the most interesting addition. Watching OpenAI identify that "recommendations are skewed toward low acousticness despite the user's diverse input" and then correct for it — without any user intervention — showed what self-calibrating systems can do even at small scale.

---

## Project Structure

```
.
├── data/
│   └── songs.csv                  # 20-song catalog, 12 fields per song
├── src/
│   ├── app.py                     # Streamlit web app
│   ├── main.py                    # CLI runner (original profiles)
│   ├── recommender.py             # Core logic: load_songs, score_song, recommend_songs
│   ├── openai_client.py           # Shared OpenAI Responses API integration
│   ├── rag.py                     # OpenAI RAG explanation + related songs
│   ├── agent.py                   # Agentic loop: weighted scoring + self-assessment
│   └── spotify.py                 # Spotify search + OpenAI feature estimation
├── tests/
│   ├── test_recommender.py        # Deterministic recommender tests
│   └── test_openai_workflow.py    # Structured agentic workflow tests
├── assets/
│   └── screenshots/               # App screenshots for README
├── architecture.md                # System diagram + component table
├── model_card.md                  # Bias analysis, evaluation, limitations
├── reflection.md                  # Profile comparison write-ups
└── README.md                      # This file
```

---

## References

- Spotify Web API — track search and metadata
- OpenAI Responses API — `gpt-5.6-sol` is the default for feature estimation, RAG generation, agentic self-assessment, and related song suggestions
- CodePath Applied AI curriculum — Modules 1–3 content-based filtering framework
