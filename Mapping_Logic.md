Mapping Logic for Numerical Feature Scoring
=========================================

Summary
- Chosen scorer: Gaussian kernel (smooth, tunable tolerance).
- Default sigma: 0.1 on normalized 0–1 scale (moderate tolerance).

Why Gaussian
- Produces smooth decay with distance from user preference.
- Tunable via `sigma` to control strictness.
- Works well when combining multiple continuous features.

Implemented helpers (file: src/recommender.py)
- `normalize(x, xmin, xmax)` — scales raw values to [0,1].
- `gaussian_score(x, pref, xmin=0.0, xmax=1.0, sigma=0.1)` — returns closeness in (0,1].
- `demo_tune_sigma(value, pref, xmin, xmax, sigmas=None)` — returns (sigma, score) pairs for quick tuning.

How it's used in `Recommender`
- `recommend()` uses:
  - exact matches for `genre` (+1.0) and `mood` (+0.8)
  - `energy` closeness via `gaussian_score(..., sigma=0.1)` scaled by 2.0
  - a soft acousticness boost (+0.5 * acousticness if `likes_acoustic` else +0.2 * (1-acousticness))
- Songs are scored by summing components and sorted descending.

Tuning guidance
- For normalized features use sigma in [0.05, 0.2]; smaller sigma => stricter matching.
- Use `demo_tune_sigma()` to inspect how different sigma values change scores for representative examples.
- Consider different sigma per feature (e.g., `tempo_bpm` may need larger sigma after normalization or perceptual scaling).

Next steps
- Add user preference for tempo and apply `gaussian_score` with dataset tempo min/max.
- Expose per-feature weights and tune via small validation set or user feedback.

Modified file: src/recommender.py

Date: 2026-07-07
