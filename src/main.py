"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs, build_taste_profile


def main() -> None:
    songs = load_songs("data/songs.csv") 

    # Explicit taste profile used for comparisons
    user_prefs = build_taste_profile()

    recommendations = recommend_songs(user_prefs, songs, k=5)

    print("\nTop recommendations:\n")
    print(f"{'Rank':<4} {'Title':<24} {'Score':<8} {'Reasons':<50}")
    print(f"{'-' * 4} {'-' * 24} {'-' * 8} {'-' * 50}")
    for index, rec in enumerate(recommendations, start=1):
        song, score, explanation = rec
        print(f"{index:<4} {song['title']:<24} {score:>8.2f} {explanation:<50}")


if __name__ == "__main__":
    main()
