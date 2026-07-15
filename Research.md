# Research: How Major Streaming Platforms Predict What Users Will Love Next

## Overview
Major streaming services (YouTube, Spotify, Netflix) use large-scale recommender systems built around a two-stage pipeline: candidate generation to retrieve a small set from billions of items, followed by a rich ranking model that scores and orders those candidates for the user.

## Core Techniques
- Two-stage architecture: candidate retrieval (fast, scalable) + ranking (heavy, feature-rich).
- Collaborative filtering / implicit feedback: learns user/item latent factors from plays, skips, likes.
- Embeddings & ANN: learn shared vector spaces for users/items and use ANN (FAISS/Annoy) for fast lookup.
- Sequence models: RNNs, Transformers, and session models capture short-term intent and temporal patterns.
- Content features: audio embeddings, metadata, lyrics, and video signals help cold-start and complement CF.
- Candidate retrieval methods: embedding nearest-neighbors, co-occurrence, popularity/recency heuristics, and graph-based approaches.
- Ranking models: deep models combining embeddings with contextual signals, optimized for business metrics (watch time, retention).
- Exploration & diversity: bandit-like exploration, novelty/diversity re-ranking to avoid filter bubbles.
- Scale & serving: offline training + low-latency online pipelines, sharded embedding stores, caching, and ANN indexes.
- Safety & policy: moderation filters, fairness-aware re-ranking, and content-safety constraints.

## Practical Takeaways
- Start with a two-stage pipeline: embedding-based candidate retrieval + supervised ranker.
- Use implicit feedback to train embeddings; add content features for cold-start items/users.
- Optimize ranker objectives toward your real success metrics and validate with A/B tests.
- Add exploration, diversity, and safety constraints to balance discovery and responsible recommendations.

## Reading / Reference List
- YouTube: "Deep Neural Networks for YouTube Recommendations" (Covington et al.) — https://research.google/pubs/pub45530/
- Spotify engineering: "How Spotify Recommends Music" and Discover Weekly posts — https://engineering.atspotify.com/2018/03/22/how-spotify-recommends-music/ and https://engineering.atspotify.com/2015/07/01/introducing-discover-weekly/
- Netflix Tech Blog (recommendation engineering posts) — https://netflixtechblog.com/

---
Concise summary created from industry papers and engineering blog posts; suitable as a reference for your project writeup or README.
