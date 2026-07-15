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

Real-world recommendation systems combine item signals (content, metadata, and behavioral signals) with user preferences and business rules to decide what to show a user. They balance relevance with other goals like diversity, freshness, and exposure constraints. In this simulation we prioritize a clear, explainable content-based approach: we match song metadata (genre, mood, artist) and measured audio features (energy, tempo, valence, danceability, acousticness) to a compact user taste profile. Numeric features use a Gaussian closeness scorer (so "closer to the user's preferred value" scores higher), categorical matches get boosts, and the final list is ranked by the combined score with optional light re-ranking for diversity or artist-repeat constraints.

Features used in the simulation

- Song fields (`Song` object):
  - `id` (identifier)
  - `title` (text)
  - `artist` (categorical)
  - `genre` (categorical)
  - `mood` (categorical)
  - `energy` (numeric, 0–1)
  - `tempo_bpm` (numeric)
  - `valence` (numeric, 0–1)
  - `danceability` (numeric, 0–1)
  - `acousticness` (numeric, 0–1)

- User profile fields (`UserProfile` object):
  - `favorite_genre` (preferred genre)
  - `favorite_mood` (preferred mood)
  - `target_energy` (numeric target for energy)
  - `likes_acoustic` (boolean preference)
  - Optional: `preferred_tempo` can be added to capture tempo preference

This keeps the simulation focused on interpretable, tunable signals and makes it easy to explain recommendations.

### Plan for the Logic

1. Start with a user profile containing preferred genre, mood, energy, and acoustic taste.
2. Read the songs from the CSV and loop through them one by one.
3. Score each song using a simple weighted rule: genre and mood matches receive boosts, energy is scored by closeness to the target, and acoustic preference adds a small bonus.
4. Rank the songs from highest to lowest score and return the top $k$ recommendations.
5. Explain each recommendation by showing which signals contributed most to its score.

### Defined Taste Profile

The recommender uses a concrete example taste profile for comparisons:

- Favorite genre: pop
- Favorite mood: happy
- Target energy: 0.8
- Likes acoustic songs: no

This profile is implemented as the default comparison target in the recommender code and is used to rank songs in the sample workflow.

### Finalized Algorithm Recipe

1. Start with a user profile containing preferred genre, mood, target energy, and acoustic preference.
2. Read each song from the CSV and evaluate it independently.
3. Give a small boost when a song matches the user’s favorite genre and a slightly smaller boost when it matches the user’s favorite mood.
4. Score how closely the song’s energy matches the target energy using a Gaussian closeness function.
5. Add a soft bonus based on acoustic preference, rewarding songs that fit the user’s preferred acoustic profile.
6. Combine the weighted signals, rank the songs from highest to lowest score, and return the top $k$ recommendations.

### Expected Biases

This system may over-prioritize genre and under-rank songs that are a great mood match but belong to a different genre. It also relies on a small, hand-crafted feature set, so it may miss more subtle preferences that are not captured in the metadata.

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

## Sample Recommendation Output

Here is an example of the recommender output produced in the terminal:

```text
Top recommendations:

Rank Title                    Score    Reasons
---- ------------------------ -------- -----------------------------------------
1    Sunrise City                 7.12 genre, mood, energy:0.98, acousticness
2    Gym Hero                     4.05 genre, energy:0.43, acousticness
3    Rooftop Lights               3.98 mood, energy:0.92, acousticness
4    Concrete Dreams              2.18 energy:1.00, acousticness
5    Groove Machine               2.14 energy:0.98, acousticness
```

---

## Adversarial / Edge-Case Profiles

To probe the scoring logic, we ran the recommender against a set of profiles designed
to trick it — conflicting preferences, values absent from the catalog, wrong
capitalization, and out-of-range input. Below is the raw terminal output (top 5) for
each. Note the `UserWarning` lines: after hardening, the scorer now flags preferences
that cannot influence the ranking instead of silently returning confident nonsense.

**A. The Contradiction** — sad/acoustic taste but a demand for maximum energy:

```text
A. The Contradiction (sad+acoustic BUT max energy)
   prefs: genre='classical' mood='melancholic' energy=0.95 acoustic=True
   1. Elegy in Blue        genre=classical  mood=melancholic  energy=0.3   score= 5.48  [genre, mood, energy:0.00, acousticness]
   2. Neon Horizon         genre=edm        mood=euphoric     energy=0.95  score= 2.02  [energy:1.00, acousticness]
   3. Gym Hero             genre=pop        mood=intense      energy=0.93  score= 1.99  [energy:0.98, acousticness]
   4. Ironclad             genre=metal      mood=aggressive   energy=0.98  score= 1.92  [energy:0.96, acousticness]
   5. Storm Runner         genre=rock       mood=intense      energy=0.91  score= 1.90  [energy:0.92, acousticness]
```

**B. The Ghost Preference** — a genre and mood that do not exist in the catalog:

```text
UserWarning: No song in the catalog matches genre='k-pop'; this preference had no effect on the ranking.
UserWarning: No song in the catalog matches mood='sad'; this preference had no effect on the ranking.

B. The Ghost Preference (genre & mood absent from catalog)
   prefs: genre='k-pop' mood='sad' energy=0.5 acoustic=False
   1. Velvet Hours         genre=r&b        mood=romantic     energy=0.48  score= 2.08  [energy:0.98, acousticness]
   2. Dusty Backroads      genre=country    mood=nostalgic    energy=0.55  score= 1.85  [energy:0.88, acousticness]
   3. Delta Midnight       genre=blues      mood=soulful      energy=0.44  score= 1.73  [energy:0.84, acousticness]
   4. Midnight Coding      genre=lofi       mood=chill        energy=0.42  score= 1.51  [energy:0.73, acousticness]
   5. Focus Flow           genre=lofi       mood=focused      energy=0.4   score= 1.26  [energy:0.61, acousticness]
```

**C. The Case Trap** — correct taste, wrong capitalization (now matches C' exactly):

```text
C. The Case Trap (right taste, wrong capitalization)
   prefs: genre='Pop' mood='Happy' energy=0.8 acoustic=False
   1. Sunrise City         genre=pop        mood=happy        energy=0.82  score= 7.12  [genre, mood, energy:0.98, acousticness]
   2. Gym Hero             genre=pop        mood=intense      energy=0.93  score= 4.05  [genre, energy:0.43, acousticness]
   3. Rooftop Lights       genre=indie pop  mood=happy        energy=0.76  score= 3.98  [mood, energy:0.92, acousticness]
   4. Concrete Dreams      genre=hip hop    mood=energetic    energy=0.8   score= 2.18  [energy:1.00, acousticness]
   5. Groove Machine       genre=funk       mood=groovy       energy=0.78  score= 2.14  [energy:0.98, acousticness]
```

**C'. Control** — same taste, correct lowercase (identical to C after the fix):

```text
C'. Control (same taste, correct lowercase)
   prefs: genre='pop' mood='happy' energy=0.8 acoustic=False
   1. Sunrise City         genre=pop        mood=happy        energy=0.82  score= 7.12  [genre, mood, energy:0.98, acousticness]
   2. Gym Hero             genre=pop        mood=intense      energy=0.93  score= 4.05  [genre, energy:0.43, acousticness]
   3. Rooftop Lights       genre=indie pop  mood=happy        energy=0.76  score= 3.98  [mood, energy:0.92, acousticness]
   4. Concrete Dreams      genre=hip hop    mood=energetic    energy=0.8   score= 2.18  [energy:1.00, acousticness]
   5. Groove Machine       genre=funk       mood=groovy       energy=0.78  score= 2.14  [energy:0.98, acousticness]
```

**D. Out-of-bounds energy** — `target_energy=2.5` is clamped to 1.0 and warned:

```text
UserWarning: target_energy=2.5 is outside [0, 1]; clamping to 1.0 for scoring.

D. Out-of-bounds energy (target 2.5, no clamp)
   prefs: genre='edm' mood='euphoric' energy=2.5 acoustic=False
   1. Neon Horizon         genre=edm        mood=euphoric     energy=0.95  score= 6.96  [genre, mood, energy:0.88, acousticness]
   2. Ironclad             genre=metal      mood=aggressive   energy=0.98  score= 2.16  [energy:0.98, acousticness]
   3. Gym Hero             genre=pop        mood=intense      energy=0.93  score= 1.76  [energy:0.78, acousticness]
   4. Storm Runner         genre=rock       mood=intense      energy=0.91  score= 1.51  [energy:0.67, acousticness]
   5. Sunrise City         genre=pop        mood=happy        energy=0.82  score= 0.56  [energy:0.20, acousticness]
```

**E. Numeric irrelevance** — demands energy 0.98 from a low-energy genre; the one
song that delivers it (Ironclad, 0.98) is stuck at #5 behind genre/mood matches:

```text
E. Numeric-irrelevance (perfect energy, wrong genre vs wrong energy, right genre)
   prefs: genre='lofi' mood='chill' energy=0.98 acoustic=True
   1. Library Rain         genre=lofi       mood=chill        energy=0.35  score= 5.43  [genre, mood, energy:0.00, acousticness]
   2. Midnight Coding      genre=lofi       mood=chill        energy=0.42  score= 5.36  [genre, mood, energy:0.00, acousticness]
   3. Focus Flow           genre=lofi       mood=focused      energy=0.4   score= 3.39  [genre, energy:0.00, acousticness]
   4. Spacewalk Thoughts   genre=ambient    mood=chill        energy=0.28  score= 2.46  [mood, energy:0.00, acousticness]
   5. Ironclad             genre=metal      mood=aggressive   energy=0.98  score= 2.01  [energy:1.00, acousticness]
```

Profiles A and E expose a *design* limitation rather than a bug: categorical signals
(genre +3.0, mood +2.0) structurally outrank the numeric energy term (max +2.0), so a
strong `target_energy` preference only ever acts as a tie-breaker within a matched
genre.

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



