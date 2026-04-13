# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

## How The System Works

Real-world platforms like Spotify and YouTube build recommendations by combining two strategies: collaborative filtering, which surfaces songs that users with similar taste have enjoyed, and content-based filtering, which matches songs based on their own attributes like tempo, energy, and mood. In practice these systems are hybrid, layering audio analysis, listening history, and contextual signals like time of day to generate personalized results at massive scale. This simulation focuses on the content-based layer. Each `Song` is represented by its mood, energy, and acousticness — the three features with the most discriminating power in our catalog. A `UserProfile` stores the user's preferred values for those same features. The `Recommender` scores every song by measuring how close it is to the user's preferences using a weighted proximity formula, then ranks all songs and returns the top matches. The priority here is transparency and interpretability: every recommendation can be traced back to a specific feature comparison, which mirrors how content-based filtering works before scale and deep learning are introduced.

### Algorithm Recipe

Every song in the catalog is scored against the user profile using the following point system (max 7.0 points):

| Feature | Max Points | Rule |
|---|---|---|
| `genre` | +2.0 | Exact match only — full points or zero |
| `mood` | +1.5 | Exact match only — full points or zero |
| `energy` | +1.5 | `(1.0 - \|song - target\|) × 1.5` |
| `acousticness` | +1.0 | `(1.0 - \|song - target\|) × 1.0` |
| `speechiness` | +0.5 | `(1.0 - \|song - target\|) × 0.5` |
| `instrumentalness` | +0.5 | `(1.0 - \|song - target\|) × 0.5` |

Numeric features use **proximity scoring** — a song is rewarded for being *close* to the user's target value, not for being high or low on its own. After every song is scored, results are sorted descending and the top K are returned with a plain-language explanation for each match.

### Sample Output

![Terminal output showing recommendations for a lofi/chill user profile](terminal-output.png)

### Profile Results

**Chill Lofi**
![Chill Lofi profile results](chill-lofi.png)

**High-Energy Hip-Hop**
![High-Energy Hip-Hop profile results](High-energy.png)

**Deep Intense Rock**
![Deep Intense Rock profile results](deep-intense-rock.png)

**Late Night Melancholy**
![Late Night Melancholy profile results](late-night.png)

**Dreamy Instrumental**
![Dreamy Instrumental profile results](dreamy-instrumental.png)

### Potential Biases

- **Genre over-penalizes cross-genre matches.** At 2.0 points, a perfect mood and energy match from the wrong genre still loses to a mediocre same-genre song. A great folk song will never surface for a hip-hop profile even if every numeric feature aligns.
- **Mood is all-or-nothing.** "Melancholy" and "moody" are emotionally adjacent but score identically to opposites like "intense" — there is no partial credit for near-miss moods.
- **Profiles assume a single fixed taste.** Real listeners shift between contexts — studying one hour, working out the next. A single profile cannot capture that range, so the system will always optimize for one listening mode at the expense of others.
- **Small catalog amplifies gaps.** With only 20 songs, entire moods and genres have one or zero representatives. A "dreamy classical" user has two candidates at most; everyone else competes for the same few slots.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this


---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

