Why Both a Scoring Rule and a Ranking Rule Are Needed
===================================================

Overview
- A "Scoring Rule" computes how well a single item (song) matches a user's preferences — a per-item relevance signal.
- A "Ranking Rule" orders a list of candidate items into the final sequence presented to the user, applying policies and system-level goals.

Key reasons to separate them
- Separation of concerns: scoring focuses on item-level relevance; ranking focuses on ordering, constraints, and policies.
- Different objectives: scores measure relevance, while ranking may optimize business goals (diversity, revenue, fairness).
- Calibration: different models or signals may produce scores on different scales; ranking normalizes or rescales for fair comparison.
- Efficiency and multi-stage pipelines: compute cheap scores for many items, then re-rank a small candidate set with expensive logic.
- Constraints & policy enforcement: ranking can enforce rules like "one track per artist" or freshness boosts without changing base scores.
- Training vs evaluation: item-level models use relevance losses, while ranking objectives target ranking metrics (NDCG, MAP); separating allows appropriate optimization.
- Explainability: scores explain item relevance; ranking explains final placement and adjustments.

Short example
- Scoring: compute a Gaussian closeness score for `energy` per song (how close song energy is to user's preferred energy).
- Ranking: sort by combined score, then re-rank the top-N to ensure diversity and enforce "no artist appears twice".

Result
- Using both lets you build modular, efficient, and policy-compliant recommendation pipelines: accurate per-item relevance plus flexible, controlled ordering.

Date: 2026-07-07
