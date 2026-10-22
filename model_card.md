# Model Card: VibeMatch

---

## 1. Model Name

**VibeMatch 2.0**

An AI-powered music recommendation web app that combines content-based filtering, Spotify song lookup, OpenAI-powered audio feature estimation, a self-calibrating agentic scoring loop, and RAG-based personalized explanations.

---

## 2. Goal / Task

VibeMatch tries to answer one question: given songs a user already loves, which songs from the catalog are the closest match — and why?

The user enters songs they like by title and artist. The system builds a taste profile from those songs' audio features, scores every song in the catalog against that profile using a two-round agentic loop, and returns the top matches with personalized AI-written explanations. A related songs section then suggests real songs outside the catalog similar to the top match.

It does not learn over time. It does not track listening history. It scores each song independently every time, but adjusts its own scoring weights between rounds based on OpenAI's self-assessment.

---

## 3. How the Model Works

Think of it like a judge scoring contestants on six criteria.

Each song gets points for how well it matches what the user wants. Genre and mood are worth the most because they define the broadest shape of what someone is in the mood for. Energy, acousticness, speechiness, and instrumentalness are scored by proximity — the closer the song's value is to the user's target, the more points it earns. No partial credit for mood or genre; those are either a match or they are not.

After every song is scored, they are sorted from highest to lowest. The top five are returned with a plain-language explanation showing exactly how many points each feature contributed.

The maximum possible score is 7.0 points:

- Genre match: up to 2.0 points
- Mood match: up to 1.5 points
- Energy closeness: up to 1.5 points
- Acousticness closeness: up to 1.0 point
- Speechiness closeness: up to 0.5 points
- Instrumentalness closeness: up to 0.5 points

---

## 4. Data

The catalog has 20 songs stored in a CSV file.

Songs were chosen to cover a range of genres and moods. The catalog includes lofi, rock, hip-hop, jazz, classical, folk, R&B, country, electronic, synthwave, metal, indie, and more. Moods include chill, intense, melancholy, dreamy, happy, moody, nostalgic, relaxed, and uplifting.

Each song has 12 fields: id, title, artist, genre, mood, energy, tempo, valence, danceability, acousticness, speechiness, and instrumentalness. The numeric fields (energy, acousticness, speechiness, instrumentalness) are the ones the scoring logic actually uses. Tempo, valence, and danceability are stored but not yet scored.

Limits of the data:
- Only 20 songs total, which is very small for a real recommender
- Most genres have only one song, so there is no variety within a genre
- All songs are Western, English-language music
- The "focused" mood has no songs in the catalog
- "Happy" and "chill" moods each have only one song

---

## 5. Strengths

The system works best when a user's preferences closely match a song that exists in the catalog.

If you want intense rock, you get Storm Runner — and it scores a perfect 7.00 out of 7.00 because every single feature lines up. If you want dreamy classical piano, you get Clair de Lune at 6.95. These results feel right and are easy to explain.

The explanation system is a real strength. Every recommendation comes with a breakdown showing exactly which features contributed and how many points each one added. There is no mystery — a user can see exactly why a song was chosen and what would need to change for a different result. Most real recommenders like Spotify give you no explanation at all.

The system is also honest about tradeoffs. When a song from the wrong genre scores highly on numeric features, you can see in the output exactly how close it came — and why it still lost to a genre match.

---

## 6. Limitations and Bias

The most significant weakness discovered during testing is that the genre weight creates a complete filter bubble for most users. Because the catalog contains only one song per genre in most cases — one lofi track, one rock track, one classical track — any user whose favorite genre appears in the catalog will receive the same song as their top recommendation every single run, with no variation regardless of what mood or energy they prefer that day.

This means the system is not really personalizing within a genre at all. It is simply retrieving a fixed song and dressing up the explanation with numeric scores that have no real influence on the outcome. The +2.0 genre bonus is large enough that a genre match with mediocre numeric scores will always beat a song from a different genre with a perfect energy and mood fit.

Other biases found:

- **Happy and chill users are stuck.** There is only one happy song (Rooftop Lights) and one chill song (Midnight Coding) in the catalog. Those users will never receive anything else at the top of their list.
- **The focused mood is missing entirely.** A user who wants focus music scores zero on mood for every song and gets no feedback about why.
- **Speechiness is nearly useless.** 16 of 20 songs have speechiness between 0.03 and 0.08. The scores are so similar that speechiness almost never changes who ranks first.
- **Tempo, valence, and danceability are ignored.** These features are loaded from the CSV but never used in scoring. A user who cares about danceability has no way to express that.
- **All music is Western.** There is no representation of K-pop, Afrobeats, Latin, or any non-English music.

---

## 7. Evaluation

Ten user profiles were tested: five standard and five adversarial.

Standard profiles — Chill Lofi, High-Energy Hip-Hop, Deep Intense Rock, Late Night Melancholy, Dreamy Instrumental — each represented a realistic listener type. Results for these matched expectations. Every profile's #1 song was obvious in hindsight: the one song in the catalog that matched both genre and mood.

What was surprising: the numeric features barely mattered for the #1 slot. Genre and mood alone decided the winner in every standard case. Energy and acousticness only separated songs at #2 through #5.

Adversarial profiles were designed to break things:

- **Mood Only** (no numeric preferences): Coffee Shop Stories ranked #1 despite being a relaxed jazz song, beating Storm Runner which correctly matched the intense mood. Genre (2.0 pts) outweighed mood (1.5 pts) with nothing else to balance it. This revealed a real logic flaw.
- **Ghost Genre** (reggae, not in catalog): The system gave no warning. It silently ignored the genre and ranked songs purely on other features. A real user would not know their preference was skipped.
- **Acoustic Rapper** (high acousticness + high speechiness): These two preferences fight each other. No song in the catalog is both acoustic and rap-heavy. The system picked a compromise that satisfied neither preference well.
- **Perfectly Average** (all numeric targets at 0.50): The winner was still decided by genre and mood. Setting numeric features to the midpoint did not produce diverse or varied results — just the same genre-driven outcome.
- **Energetic but Sad** (high energy + melancholy mood): No rock song in the catalog is melancholy, so the system could never satisfy both preferences at once.

The experiment that changed my understanding the most was Mood Only. It showed that the scoring logic has a hidden priority order that was not intentional: genre always beats mood when numeric features are absent.

---

## 8. Ideas for Improvement

**1. Add more songs per genre.**
The single biggest improvement would be expanding the catalog so each genre has at least 3 to 5 songs. Right now, finding a genre match means winning automatically. With more songs per genre, the numeric features would actually need to work to pick the best one.

**2. Lower the genre weight and score valence.**
Dropping genre from +2.0 to +1.0 and adding valence as a scored feature (up to +1.0) would make the system more responsive to emotional tone and less locked into fixed genre choices. Valence — how musically happy or sad a song sounds — is one of the most human-readable features in the dataset and is currently completely ignored.

**3. Warn the user when preferences fail.**
If the user's genre does not appear in the catalog, the system should say so. If the user's mood has only one song available, the system should surface that. Transparency about what the system cannot do is just as important as explaining what it recommends.

---

## 9. AI Collaboration

OpenAI (gpt-5.6-sol) is used in four distinct roles in this system:

**1. Audio Feature Estimation**
Spotify deprecated its audio features endpoint for new apps in 2024. Rather than block on that limitation, OpenAI estimates energy, acousticness, speechiness, instrumentalness, valence, danceability, genre, and mood for any song the user enters — based on its knowledge of music. This keeps the pipeline fully functional. The tradeoff is that estimates are approximate, especially for obscure songs.

**2. Agentic Self-Assessment**
After Round 1 scoring, OpenAI receives the user's input songs' features and the top recommendations produced, compares them, and identifies mismatches. For example: "the user's songs average high instrumentalness but recommendations skew vocal-heavy." It then outputs adjusted weights as JSON. The system re-scores the catalog with those weights for Round 2. This is observable multi-step reasoning — the intermediate step (weight adjustment) is visible to the user.

**3. RAG Explanation Generation**
OpenAI receives the top-K retrieved songs as context and writes a personalized paragraph explaining why each one fits the listener's profile. It does not choose which songs to recommend — the scoring algorithm does that. OpenAI only generates the language. This is the Retrieval-Augmented Generation pattern: retrieval is deterministic, generation is AI-powered.

**4. Related Song Suggestions**
After the main recommendations, OpenAI suggests 4 real songs outside the catalog similar to the top match, drawing on its music knowledge directly.

**What worked well with AI collaboration:**
- OpenAI's genre/mood estimates are accurate for well-known songs (Travis Scott, Eminem, Katy Perry all classified correctly)
- The agentic weight adjustment consistently improved confidence scores from Round 1 to Round 2
- OpenAI's RAG explanations are contextually aware — it references the listener's actual mood and energy profile rather than just restating scores
- OpenAI correctly flagged edge cases in its own explanations (e.g. noting when a song "steps outside pure hip-hop")

**What didn't work / limitations:**
- Structured Outputs validates feature estimates and weight adjustments against Pydantic schemas, removing the earlier markdown-wrapped JSON parsing failure
- Feature estimates degrade for obscure or regional songs OpenAI has less knowledge of
- The self-assessment improves weights directionally but has no ground truth to validate against — it can only compare features, not actual listener satisfaction
- OpenAI occasionally generates a "Song Recommendations" header in the related songs output — stripped in the UI

**Bias introduced by AI collaboration:**
OpenAI's music knowledge reflects training data that skews toward Western, English-language, and commercially popular music. Obscure artists, non-English songs, and regional genres will receive less accurate feature estimates. This compounds the existing catalog bias (all 20 songs are Western/English).

---

## 10. Personal Reflection

The biggest learning moment was discovering that a recommender system can appear to work while barely using most of its logic. All five standard profiles produced confident, well-explained results — and yet genre and mood alone were making every decision. The numeric features were passengers, not drivers. That gap between how the output looks and how the logic actually works is something real AI systems deal with too, and it is easy to miss if you only look at the top result and not the score breakdown.

AI tools helped significantly with research — understanding how Spotify and YouTube actually build their recommendation systems, what collaborative filtering and content-based filtering mean in practice, and how to think about feature weighting. But I had to double-check the scoring math myself by tracing through individual examples by hand. The AI could explain the concept but I needed to verify the numbers actually behaved the way the explanation said they would.

What surprised me most was how much a simple scoring formula can feel like real personalization when the output is formatted well. Seeing a result like "#1 Midnight Coding by LoRoom — Score: 6.93 / 7.00 — genre match: lofi (+2.0), mood match: chill (+1.5)" feels convincing. It reads like the system understood you. But underneath it is just subtraction and addition — no understanding, no learning, no awareness of what the music actually sounds like. The explanation format does a lot of the emotional work that the algorithm does not.

If I extended this project I would try two things. First, I would add a second user profile that represents the same person in a different context — the same listener at the gym versus the same listener studying — and see whether the system can surface meaningfully different songs for each context without changing the catalog. Second, I would experiment with collaborative filtering by building a small table of fake listening history and testing whether "users like you also liked" produces more surprising results than the content-based approach alone.
