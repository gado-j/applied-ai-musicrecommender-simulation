# Reflection: Profile Comparisons

This file compares pairs of user profiles tested during the simulation and explains what changed between them and why it makes sense.

---

## Pair 1 — Chill Lofi vs High-Energy Hip-Hop

**Chill Lofi** wants quiet, slow, mostly instrumental background music — the kind you put on while studying late at night. The system gave it Midnight Coding at the top with a score of 6.93 out of 7.00, which makes sense because that is the only lofi song in the catalog and it matches on mood, genre, low energy, and high instrumentalness all at once.

**High-Energy Hip-Hop** wants the opposite — loud, fast, rap-heavy music for a workout or hype session. The system gave it Lose Yourself by Eminem at the top, also at 6.93.

What is interesting is that both profiles score their #1 song almost identically, even though the actual music could not be more different. The reason is structural: both profiles have exactly one song in the catalog that matches their genre and mood. Once that song is found, the numeric features just confirm the match rather than decide it. The lofi profile would never surface Lose Yourself and the hip-hop profile would never surface Midnight Coding — the system keeps each user locked inside their own corner of the catalog.

---

## Pair 2 — Deep Intense Rock vs Dreamy Instrumental

**Deep Intense Rock** targets loud, fast, aggressive guitar music. The system gave Storm Runner a perfect score of 7.00 out of 7.00 — every single feature matched exactly. This is the cleanest result in the entire experiment.

**Dreamy Instrumental** targets the quietest, most peaceful type of music: slow classical piano with no vocals. The system gave Clair de Lune a score of 6.95, just barely below perfect because its energy (0.18) was slightly below the target (0.20).

Comparing these two side by side shows what the scoring system does well. These two profiles are complete opposites — one wants pure aggression, the other wants pure calm — and the system correctly sends them to completely different songs without any overlap in the top 5. The energy feature does most of the separating work here: Storm Runner sits at 0.91 energy while Clair de Lune sits at 0.18. A song can be in only one of those neighborhoods, so the two profiles never compete for the same recommendation.

---

## Pair 3 — Late Night Melancholy vs Perfectly Average (Adversarial)

**Late Night Melancholy** has a clear emotional target: indie music with a sad, reflective feeling, moderate energy, and some acoustic texture. The system gave it Supermodels by South Arcade as a near-perfect match at 6.87 out of 7.00. This felt right — the song is exactly the kind of introspective indie track you would expect for that mood.

**Perfectly Average** is an adversarial profile where every numeric feature was set to 0.50, the exact midpoint. The idea was to see what happens when the user has no strong numeric preference at all. The system gave Night Drive Loop a score of 6.00 — not because its numeric features were close to 0.50, but because it matched synthwave for genre and moody for mood, earning 3.5 points from categorical matching alone before numeric scoring even began.

This comparison reveals a meaningful flaw. A user with no strong preferences should theoretically receive diverse or surprising recommendations since nothing in the numeric features is filtering them out. Instead they got a predictable result driven entirely by genre and mood weights. The numeric features at 0.50 were so far from every song in the catalog (which clusters at the extremes) that they contributed almost no information. In a real app, a user who says "I like everything" should get variety — not the same genre-winner they would have gotten anyway.

---

## Pair 4 — Ghost Genre vs Acoustic Rapper (Adversarial)

**Ghost Genre** set the favorite genre to reggae, which does not exist anywhere in the catalog. The system never flagged this — it simply moved on and ranked songs purely by mood and numeric proximity. The top results were songs that happened to be close on energy and acousticness to what a reggae fan might want, but none of them were remotely reggae. A real user would have no idea their genre preference was being ignored.

**Acoustic Rapper** asked for something that does not exist as a combination: folk genre with high acousticness (0.90) and high speechiness (0.35) at the same time. Acoustic folk songs in the catalog have almost no spoken-word content, and the rap songs with high speechiness are entirely electronic. The system tried to find a compromise but ended up with songs that satisfied neither requirement well. Breathe by Novo Amor ranked #1 because it is acoustic folk, but it has almost no speechiness, meaning the profile's most distinctive preference (wanting rap-style delivery) was almost completely ignored.

What these two profiles have in common is that the system never communicates the failure to the user. Ghost Genre gives no warning that reggae was not found. Acoustic Rapper gives no warning that its preferences contradict each other. In a real product, both of these situations would require a message like "we couldn't find a close match for your genre" or "your preferences conflict — here is the best compromise we found."

---

## Pair 5 — Standard Profiles vs Mood Only (Adversarial)

Every standard profile provides all six preferences: genre, mood, energy, acousticness, speechiness, and instrumentalness. The Mood Only profile provides only two: genre (jazz) and mood (intense).

In the standard profiles, numeric features add detail and refinement to the ranking — they help decide which jazz song, or which energetic song, surfaces first. But in the Mood Only profile, all numeric scoring is skipped entirely because those keys are missing from the preferences dictionary. The result was that Coffee Shop Stories — a relaxed jazz track — ranked #1 over Storm Runner, which correctly matched the intense mood.

This is the clearest example of how the scoring logic can be tricked. Imagine explaining this to someone who does not program: the system is like a judge scoring a cooking competition with six criteria. If you only give the judge two criteria to score, they will use only those two — and whoever wins on those two alone wins the whole competition, even if they would have lost badly on the other four. In this case, Coffee Shop Stories won the genre category (jazz) worth 2.0 points, which was enough to beat Storm Runner's mood category win (intense) worth only 1.5 points. The system picked the wrong song not because it was broken, but because genre always outweighs mood when nothing else is being measured.
