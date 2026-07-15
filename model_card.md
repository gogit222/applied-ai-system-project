# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

**VibeMatch 1.0**

A small music recommender. It matches songs to a user's taste.

---

## 2. Goal, Intended Use, and Non-Intended Use  

VibeMatch suggests songs that fit a user's taste.

It looks at four things about the user:
- Favorite genre.
- Favorite mood.
- Target energy.
- Whether they like acoustic music.

It scores every song against those preferences. Then it returns the top few.

This is a classroom project. It is built to learn and explore.

**Good uses:**
- Learning how a recommender turns data into a ranking.
- Testing how scoring rules change the results.
- Exploring bias in a small, safe setting.

**Not for:**
- Real music apps or real listeners.
- Large catalogs (it only knows 20 songs).
- Any choice that matters to a real person.

---

## 3. Algorithm Summary (How the Model Works)  

The model gives each song a score. A higher score means a better match.

The rules are simple:
- Same genre as the user: add 3 points.
- Same mood as the user: add 2 points.
- Energy close to the target: add up to 2 points. Closer means more points.
- Acoustic match: add a small bonus (up to about half a point).

It adds up the points for each song. Then it sorts them from high to low. The top songs are the recommendations.

**What I changed from the starter:**
- Genre and mood now ignore capital letters and extra spaces. So "Pop" and "pop" count as the same.
- Energy values outside 0 to 1 get pulled back into range.
- The system now warns you when a genre or mood is not in the catalog.
- Both scoring paths use the same rules now, so they can't disagree.

---

## 4. Data Used  

The catalog has 20 songs.

Each song has:
- Text: title and artist.
- Categories: genre and mood.
- Numbers from 0 to 1: energy, valence, danceability, and acousticness.
- Also tempo and popularity.

Genres include pop, lofi, rock, jazz, metal, edm, and more. Moods include happy, chill, intense, melancholic, and others.

**Limits of the data:**
- 20 songs is very small.
- Most moods appear only once. So mood rarely helps the score.
- Energy is uneven. There are few songs in the middle range.
- The calmest song is 0.28. So very low-energy users are underserved.
- Many real genres are missing, like k-pop. Users who like those get poor results.

---

## 5. Strengths  

The system works well when a user's taste is clear and common.

- It is great for a pop, happy user who wants high energy. All the signals line up.
- It is easy to explain. Each song shows why it was picked.
- It is fast and predictable.
- It handles messy input now. Wrong capitals and out-of-range numbers no longer break it.
- It warns when a preference matches nothing.

---

## 6. Observed Behavior and Bias 

The clearest weakness I found is that the scoring leans too hard on genre. This creates a "genre bubble."

A genre match adds 3 points. A mood match adds 2. But energy can add at most 2. So one genre match beats a perfect energy match.

I tested a user who wanted `lofi` music at a high energy of 0.98. The top results were all low-energy lofi tracks (0.35 to 0.42). The one song that matched their energy (Ironclad, 0.98) was pushed down to fifth place.

In other words, once a user picks a favorite genre, the system rarely shows a good song from a different genre. Their energy and acoustic choices only break ties inside that one genre. This narrows what some users ever see. It also locks them into the style they started with.

---

## 7. Evaluation Process  

I tested the system with tricky user profiles and compared their results.

**Profiles I tested.** I ran six profiles against the full 20-song catalog and read the top-5 output for each:

- **Control (C′):** `pop` / `happy` / energy 0.8 / not acoustic. A normal user whose taste fits the catalog.
- **A. The Contradiction:** `classical` / `melancholic` / energy **0.95** / acoustic. A calm, sad genre with a demand for high energy.
- **B. The Ghost Preference:** `k-pop` / `sad` / energy 0.5. A genre and mood that are not in the catalog.
- **C. The Case Trap:** `Pop` / `Happy` / energy 0.8. Same taste as the control, but wrong capitalization.
- **D. Out-of-Bounds Energy:** `edm` / `euphoric` / energy **2.5** / not acoustic. An impossible energy value.
- **E. Numeric Irrelevance:** `lofi` / `chill` / energy **0.98** / acoustic. A low-energy genre with a demand for high energy.

**What surprised me.** The biggest surprise was how often the energy preference just vanished. In A and E the energy term dropped to 0.00, and genre and mood decided everything. So the user got the opposite energy of what they asked for. I was also surprised that B still gave a confident list, even though nothing matched. That is why I added a warning for unmatched preferences. Finally, D scored higher than A, even though its input was more extreme. That is because D's preferences agreed with each other after clamping, while A's fought each other.

**Pairwise comparisons.**

- **C vs. C′ (case trap vs. control):** The outputs are now identical. Both rank Sunrise City first at 7.12. Before the fix, C's top pick was a hip-hop track at 2.18, because "Pop" did not equal "pop." This makes sense. I made matching ignore capital letters, and capitalization should not change taste.
- **C′ vs. E (energy that fits its genre vs. energy that fights it):** Both get a genre match at #1. But C′ scores 7.12, because its 0.8 target lines up with pop songs near 0.82. E tops out at 5.43 with an energy term of 0.00, because no lofi song is near 0.98. E's energy did nothing. This makes sense, because genre (3 points) dominates. Energy only helps when the genre already has songs at that energy.
- **A vs. E (two conflicts, resolved the same way):** Both ask for high energy from a low-energy genre. Both put the low-energy genre match at #1 (A: Elegy in Blue at 0.30; E: Library Rain at 0.35). The difference is what comes next. A has only one classical song, so #2 to #5 flip to high-energy tracks. E has three lofi songs, so it stays low-energy longer. This makes sense. The size of the genre bubble depends on how many songs share the user's genre.
- **B vs. C′ (no match vs. full match):** C′ earns 7.12 with genre and mood credited. B's best is only 2.08, with just an energy term. Its picks (r&b, country, blues) share none of the user's taste. The gap is the lost genre (3) and mood (2) points. `k-pop` and `sad` are not in the catalog, so those signals score 0, and the ranking falls back to energy near 0.5. It makes sense that a missing preference has no effect. But the list still looks confident, and that is the risk.
- **D vs. A (clamped but consistent vs. valid but contradictory):** Both match a genre and a mood. Yet D scores 6.96 while A scores 5.48. D's energy 2.5 clamps to 1.0, which still fits its high-energy edm pick (Neon Horizon, 0.95). So all three signals point to the same song. A's energy 0.95 fights its calm classical pick (0.30), so its energy term is 0.00. It makes sense that the consistent profile scores higher, even though its raw input was more extreme. The model rewards signals that agree.
- **D vs. C′ (the two best-served users):** These score almost the same (6.96 vs. 7.12). The reason is the same: genre, mood, and energy all reward one song. C′ wins by a hair because its energy match is tighter (0.82 vs. target 0.8). This confirms the system works best when a user's genre, mood, and energy all agree and exist in the catalog.

---

## 8. Ideas for Improvement  

1. **Balance the weights.** Right now genre wins almost every time. I would lower the genre boost or raise the energy weight. Then energy and mood could actually change the ranking.
2. **Group similar moods.** "Happy," "uplifting," and "euphoric" are close in feeling. The model should treat them as related, not as totally different.
3. **Add variety to the top results.** The top list can be all one genre. I would mix in a few different picks so users can discover new music.

---

## 9. Personal Reflection  

**My biggest learning moment.** I learned that small scoring choices have big effects. A few extra points for genre can trap a user in one style. My biggest moment was building the tricky test profiles. I asked for high energy but got a calm song at #1. The energy preference had just vanished, with no error at all. That was the moment I saw a recommender can quietly ignore what a user asks for. It taught me to test the weird cases, not just the normal ones.

**How AI tools helped, and when I checked them.** AI tools helped me move fast. They helped me spot weak spots in the scoring, draft the edge-case profiles, and write clear docs. But I did not trust the output on its own. I ran the code and read the real numbers every time. For example, when a claim said mid-energy users get weaker matches, I ran a quick script on the real catalog to confirm it. A few times the first idea sounded right but the data said otherwise. So my rule was simple: let the AI suggest, but let the actual output decide.

**What surprised me about simple algorithms.** I was surprised that such a simple rule can still feel like a real recommendation. It is just adding up points and sorting. There is no deep learning at all. But the "reasons" it prints (genre, mood, energy) make it feel smart and personal. That taught me that a lot of the "magic" is really just clear rules plus a good explanation.

**What I would try next.** I would balance the weights so energy and mood can actually change the ranking. I would group similar moods, like "happy" and "uplifting," so close feelings still match. I would add variety to the top list so users discover new music. And I would test on a much bigger catalog to see if the genre bubble gets worse.
