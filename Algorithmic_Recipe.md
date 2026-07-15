# Algorithmic Recipe

The recommender uses a simple content-based scoring recipe:

1. Start with a user taste profile
   - Favorite genre
   - Favorite mood
   - Preferred energy level
   - Acoustic preference

2. Score each song against that profile
   - If the song’s genre matches the user’s favorite genre, add a strong boost.
   - If the song’s mood matches the user’s favorite mood, add a smaller boost.
   - Compare the song’s energy to the user’s target energy using a Gaussian closeness score, so songs near the target score higher.
   - If the user prefers less acoustic music, reward songs with lower acousticness; if they prefer acoustic music, reward higher acousticness.

   A simple point-weighting strategy is to make genre slightly more important than mood. For example, start with:
   - Genre match: 3 points
   - Mood match: 2 points
   - Energy closeness: 2 points
   - Acousticness preference: 1 point

   This keeps the system balanced: genre is the stronger signal for broad taste, while mood still matters and energy remains a meaningful secondary signal.

3. Rank the songs
   - Add up the weighted points from all matching signals.
   - Sort the songs from highest score to lowest score.
   - Return the top $k$ songs as recommendations.

4. Explain the result
   - Each recommendation can be explained by showing which signals matched, such as genre, mood, energy closeness, or acousticness.

5. Data flow sketch
   - Input: user preferences such as favorite genre, favorite mood, target energy, and acoustic preference.
   - Process: loop through every song in the CSV and score it using the scoring logic.
   - Output: rank all scored songs and return the top $k$ recommendations.

In short, the system recommends songs that are most similar to the user’s stated preferences across a few clear, interpretable features.
