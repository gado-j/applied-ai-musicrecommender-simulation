## VibeMatch — System Architecture

![VibeMatch System Architecture Diagram](assets/diagrams/vibematch.png)

---

### Component Summary

| # | Component | Role |
|---|-----------|------|
| ① | **User Input** | Streamlit web app — user enters song titles + artists |
| ② | **Spotify + Claude Estimation** | Spotify verifies each song exists; Claude estimates audio features (energy, acousticness, genre, mood, etc.) |
| ③ | **Knowledge Base** | `songs.csv` — 20-song catalog merged at runtime with user-added songs |
| ④ | **Agentic Loop** | Round 1 scoring → Claude self-assessment → adjusted weights → Round 2 scoring |
| ⑤ | **AI Generator (RAG)** | Claude receives top-K retrieved songs and generates personalized explanations + related song suggestions |
| ⑥ | **Output** | Streamlit displays ranked results with confidence badges, rank movement arrows, AI explanation, and related songs |
| ⑦ | **Reliability & Oversight** | 9 unit tests, adversarial profiles, catalog warnings, model card, reflection |

### Where AI Is Involved

- **Feature Estimation** — Claude estimates audio features for user-entered songs (Spotify's audio features endpoint is deprecated for new apps)
- **Self-Assessment** — Claude compares Round 1 recommendations against input song features and adjusts scoring weights
- **RAG Explanation** — Claude receives already-ranked songs as context and writes personalized rationale (does not choose which songs to recommend)
- **Related Songs** — Claude suggests real songs outside the catalog similar to the top match

### Where Humans Check the Work

- **Testing**: 9 unit tests in `tests/test_recommender.py` verify scoring math, confidence levels, and catalog warnings
- **Adversarial profiles**: stress-test inputs in `main.py` expose failure modes (ghost genre, contradictory preferences, missing keys)
- **Model Card**: `model_card.md` documents bias, AI collaboration tradeoffs, and known limitations
- **Reflection**: `reflection.md` records what was learned and what would change in a production system
